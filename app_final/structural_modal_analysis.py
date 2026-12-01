import numpy as np
import pandas as pd
from scipy.fft import fft, fftfreq
from scipy.linalg import svd
from scipy.signal import savgol_filter, detrend, hilbert
from scipy.signal.windows import hann
from scipy.optimize import curve_fit
from sklearn.metrics import r2_score

# Este módulo é focado no processamento e análise do comportamento estrutural e dinâmico da viga.
# Funções principais: frequência fundamental (SVD + FFT com janela de Hann e interpolação do
# pico), forma modal (SVD, amplitude por RMS), comparação com o 1º modo teórico de uma viga
# biapoiada (R² e MAC) e diagnóstico de cintilação da iluminação.
#
# As escolhas metodológicas estão documentadas em docs/decisoes_metodologicas.md (DM-NNN).


from typing import Tuple

def _taxa_amostragem(matriz_df: pd.DataFrame, fps: float) -> float:
    """
    Taxa de amostragem efetiva (Hz) a partir dos instantes da matriz.

    Com taxa_extracao = N, as amostras estão espaçadas de N/fps, não de 1/fps; usar o fps
    do vídeo direto na FFT escalaria o eixo de frequência por N (bug B-11). Usa a mediana
    dos intervalos para tolerar eventuais buracos na grade temporal. (DM-002)
    """
    t = matriz_df.index.values.astype(float)
    if len(t) > 1:
        dt = float(np.median(np.diff(t)))
        if dt > 0:
            return 1.0 / dt
    return float(fps)


def construir_matriz(df: pd.DataFrame) -> pd.DataFrame:
    """
    Matriz espaço-tempo densa (linhas = tempo, colunas = posição x em px) a partir do
    DataFrame longo, com lacunas preenchidas (linear no tempo, depois bfill/ffill; colunas
    inteiramente vazias viram zero).
    """
    matriz_df = df.pivot(index='time_sec', columns='posicao_x_pixels', values='displacement_mm')
    return matriz_df.interpolate(method='linear', axis=0).bfill(axis=0).ffill(axis=0).fillna(0.0)


def remover_tendencia(Y: np.ndarray, linear: bool = True) -> np.ndarray:
    """
    Remove de cada coluna (posição x) a tendência temporal: reta de mínimos quadrados
    (padrão) ou só a média. A tendência linear absorve deriva lenta da câmera/iluminação,
    que de outra forma vaza energia para as baixas frequências do espectro. (DM-004)
    """
    if Y.shape[0] < 2:
        return Y - np.mean(Y, axis=0)
    return detrend(Y, axis=0, type='linear' if linear else 'constant')


from collections import OrderedDict

_cache_svd = OrderedDict()  # últimas SVDs (chave -> resultado), no máximo _CACHE_SVD_MAX
_CACHE_SVD_MAX = 3


def decompor_svd(Y: np.ndarray):
    """
    SVD econômica de Y (tempo × espaço). Devolve (U, S, Vt, evr_pct do 1º componente).

    Guarda os últimos resultados: frequência, forma modal e o valor do método antigo
    decompõem as mesmas matrizes, e a SVD é a etapa mais cara da análise. A chave é o
    conteúdo exato de Y (hash dos bytes).
    """
    Y = np.ascontiguousarray(Y, dtype=np.float64)
    chave = (Y.shape, hash(Y.tobytes()))
    if chave in _cache_svd:
        _cache_svd.move_to_end(chave)
        return _cache_svd[chave]
    U, S, Vt = svd(Y, full_matrices=False)
    energia_total = np.sum(S ** 2)
    evr = float(S[0] ** 2 / energia_total * 100) if energia_total > 0 else 0.0
    _cache_svd[chave] = (U, S, Vt, evr)
    while len(_cache_svd) > _CACHE_SVD_MAX:
        _cache_svd.popitem(last=False)
    return U, S, Vt, evr


def interpolar_pico(magnitude: np.ndarray, k: int) -> float:
    """
    Posição fracionária (em bins) do pico de magnitude no bin k, por interpolação
    parabólica sobre o log da magnitude (3 pontos). Com janela de Hann, o erro máximo é de
    ~0,016 bin (medido; ver tests/test_analise_modal.py), contra até 0,5 bin sem
    interpolação. (DM-003)
    """
    if k <= 0 or k >= len(magnitude) - 1:
        return float(k)
    a, b, c = np.log(np.maximum(magnitude[k - 1:k + 2], 1e-300))
    denominador = a - 2 * b + c
    if denominador == 0:
        return float(k)
    return float(k + 0.5 * (a - c) / denominador)


def calcular_frequencia_natural(df: pd.DataFrame, fps: float, video_name: str = "", info: dict = None,
                                janela: bool = True, interpolar: bool = True,
                                tendencia_linear: bool = True) -> Tuple[float, np.ndarray, np.ndarray]:
    """
    Frequência fundamental (Hz) pela FFT do 1º componente temporal da SVD da matriz
    espaço-tempo.

    Método padrão (DM-003, DM-004): tendência linear removida de cada coluna → SVD →
    sinal U[:,0]·S[0] → janela de Hann → |FFT| → maior pico fora do bin DC → interpolação
    parabólica do log da magnitude. Os parâmetros janela/interpolar/tendencia_linear
    permitem reproduzir o método antigo (retangular, pico no bin, só média) para comparação.

    Retorna (frequencia_fundamental_hz, frequencias_hz, espectro_magnitude). O espectro é o
    da janela usada.

    info: se fornecido, recebe 'evr_pct', 'fs_efetiva_hz', 'delta_f_hz', 'n_amostras',
    'freq_bin_hz' (centro do bin do pico) e 'freq_hz_metodo_antigo' (retangular, sem
    interpolação, só média removida — o valor que o app reportava até 2026-11-26).
    """
    if df.empty or 'displacement_mm' not in df.columns or 'time_sec' not in df.columns:
        return 0.0, np.array([]), np.array([])

    matriz_df = construir_matriz(df)
    Y = matriz_df.values
    N = Y.shape[0]
    if N < 4:
        return 0.0, np.array([]), np.array([])

    fs = _taxa_amostragem(matriz_df, fps)
    frequencias_hz = fftfreq(N, 1.0 / fs)[:N // 2]

    def sinal_principal(Yc):
        if min(Yc.shape) < 2:
            return (Yc[:, 0] if Yc.shape[1] > 0 else np.zeros(N)), None
        U, S, Vt, evr = decompor_svd(Yc)
        return U[:, 0] * S[0], evr

    sinal, evr = sinal_principal(remover_tendencia(Y, linear=tendencia_linear))
    if evr is not None:
        rotulo = f"[{video_name}] " if video_name else ""
        print(f"{rotulo}Energia do 1º componente (SVD): {evr:.2f}%")

    w = hann(N, sym=False) if janela else np.ones(N)
    espectro_magnitude = np.abs(fft(sinal * w)[:N // 2])

    # Maior pico fora do bin DC (a tendência já foi removida; o bin 0 só tem resíduo)
    k = int(np.argmax(espectro_magnitude[1:]) + 1) if len(espectro_magnitude) > 1 else 0
    k_frac = interpolar_pico(espectro_magnitude, k) if interpolar else float(k)
    freq_fundamental_hz = k_frac * fs / N

    if info is not None:
        info['evr_pct'] = evr
        info['fs_efetiva_hz'] = fs
        info['delta_f_hz'] = fs / N
        info['n_amostras'] = int(N)
        info['freq_bin_hz'] = float(frequencias_hz[k]) if len(frequencias_hz) else 0.0
        # Método anterior a 2026-11-26, para comparação e para o histórico do artigo
        sinal_antigo, _ = sinal_principal(Y - np.mean(Y, axis=0))
        mag_antiga = np.abs(fft(sinal_antigo)[:N // 2])
        info['freq_hz_metodo_antigo'] = float(frequencias_hz[int(np.argmax(mag_antiga))])

    # implementar aqui deteção de modos superiores usando encontrar picos locais no espectro ('scipy.signal.find_peaks' por exemplo)

    return float(freq_fundamental_hz), frequencias_hz, espectro_magnitude


def amplitude_temporal(sinal: np.ndarray, limiar_relativo: float = 0.5) -> float:
    """
    Amplitude típica de um sinal oscilatório possivelmente não estacionário (DM-005):
    mediana da envoltória de Hilbert nas amostras "ativas" (envoltória ≥ limiar_relativo ×
    percentil 99 da envoltória). O P99 como referência ignora picos de 1 amostra.
    """
    e = np.abs(hilbert(np.asarray(sinal, dtype=float)))
    if len(e) == 0:
        return 0.0
    ref = float(np.percentile(e, 99))
    ativo = e >= limiar_relativo * ref
    return float(np.median(e[ativo])) if np.any(ativo) else ref


def extrair_forma_modal(df: pd.DataFrame, video_name: str = "", tendencia_linear: bool = True) -> pd.DataFrame:
    """
    Forma modal: 1º vetor singular espacial (Vt[0,:]) da matriz espaço-tempo, em mm (ou px).

    Amplitude (DM-005): a forma é escalada pela amplitude do trecho de vibração forte,
    medida pela envoltória de Hilbert do 1º componente temporal, e(t) = |hilbert(U[:,0])|:
        trecho ativo = amostras com e(t) ≥ 0,5 · P99(e)
        amplitude(x) = S[0] · Vt[0,x] · mediana(e no trecho ativo)
    Para uma oscilação senoidal estacionária, é a amplitude de pico. Os ensaios reais NÃO
    são estacionários (repouso → vibração forçada → decaimento livre → repouso): o RMS do
    registro inteiro dilui a amplitude com os trechos parados (~55 % do valor no caso de
    referência) e o máximo de uma única amostra (método anterior) é sensível a ruído e a
    picos isolados. A mediana da envoltória no trecho ativo evita os dois problemas e não
    sofre com as oscilações da transformada de Hilbert nas bordas do registro (o P95 da
    envoltória superestimava ~3 % num seno puro). Ver amplitude_temporal().

    Sinal (DM-006): a SVD devolve a forma com sinal arbitrário. Convenção: o ponto de maior
    |amplitude| fica positivo.
    """
    if df.empty or 'displacement_mm' not in df.columns or 'time_sec' not in df.columns:
        return pd.DataFrame()

    matriz_df = construir_matriz(df)
    Yc = remover_tendencia(matriz_df.values, linear=tendencia_linear)
    N = Yc.shape[0]

    if min(Yc.shape) < 2:
        forma_bruta = Yc[0, :] if N > 0 else np.zeros(Yc.shape[1])
    else:
        U, S, Vt, evr = decompor_svd(Yc)
        rotulo = f"[{video_name}] " if video_name else ""
        print(f"{rotulo}Energia do 1º componente (SVD): {evr:.2f}%")
        forma_bruta = S[0] * amplitude_temporal(U[:, 0]) * Vt[0, :]

    if len(forma_bruta) > 0 and forma_bruta[np.argmax(np.abs(forma_bruta))] < 0:
        forma_bruta = -forma_bruta

    coords_x = matriz_df.columns.values
    df_forma = pd.DataFrame({
        'posicao_x_pixels': coords_x,
        'displacement_mm': forma_bruta,
        'time_sec': [df['time_sec'].iloc[0]] * len(coords_x)  # mantido por compatibilidade
    })
    # Amplitude modal = deslocamento em relação à linha estática; sem forçar mínimo em zero,
    # para refletir o segmento realmente visto pela câmera.
    df_forma['modal_amplitude_mm'] = df_forma['displacement_mm']
    return df_forma


def suavizar_forma_modal(shape_df: pd.DataFrame, window_length: int = 51, polyorder: int = 3) -> pd.DataFrame:
    """
    Suaviza a forma modal calculada utilizando o filtro Savitzky-Golay, retendo apenas a linha azul de amplitude.
    """
    if shape_df.empty or len(shape_df) < 3:
        # Se não houver pontos suficientes, não há como suavizar
        return shape_df

    # Garantir janela ímpar e menor/igual ao tamanho dos dados
    n_pontos = len(shape_df)
    if window_length > n_pontos:
        window_length = n_pontos if n_pontos % 2 != 0 else n_pontos - 1
    elif window_length % 2 == 0:
        window_length += 1

    # Extrair os arrays
    y = shape_df['modal_amplitude_mm'].values
    
    # Suavização inicial da forma modal para o gráfico (Savitzky-Golay)
    # y_alisado será a nossa "linha azul" principal
    y_alisado = savgol_filter(y, window_length=window_length, polyorder=polyorder)
    shape_df['modal_amplitude_mm'] = y_alisado # Atualiza a forma modal para plotagem mais orgânica
    
    return shape_df

from typing import Tuple

def _funcao_teorica_viga_biapoiada(x, A, L, phi, C):
    """
    Função teórica para o 1º modo de vibração de uma viga biapoiada (Simply Supported).
    y(x) = A * sin(pi * x / L + phi) + C
    L = comprimento total da onda
    A = Amplitude Máxima
    phi = Phase shift
    C = Offset Vertical
    """
    return A * np.sin(np.pi * x / L + phi) + C

def ajustar_curva_teorica(shape_df: pd.DataFrame) -> Tuple[pd.DataFrame, float]:
    """
    Ajusta a forma modal suavizada experimental a uma onda senoidal teórica (Viga Biapoiada, 1º Modo).
    Retorna o DataFrame modificado com a coluna 'modal_teorica_mm' e o coeficiente R² do ajuste.
    """
    if shape_df.empty or len(shape_df) < 3 or 'modal_amplitude_mm' not in shape_df.columns:
        shape_df['modal_teorica_mm'] = shape_df.get('modal_amplitude_mm', 0.0)
        return shape_df, 0.0
        
    x_data = shape_df['posicao_x_pixels'].values
    y_data = shape_df['modal_amplitude_mm'].values
    
    # Estimativas iniciais (Chutes) para o curve_fit convergir bem
    x_min, x_max = x_data.min(), x_data.max()
    L_guess = x_max - x_min if x_max > x_min else 1.0 # Aproximadamente a tela toda
    
    # Prepara o X transladado para o fit numérico ficar mais estável
    x_norm = x_data - x_min
    
    A_guess = np.max(np.abs(y_data)) # Amplitude máxima
    # Ajuste de sinal inicial baseado se a "barriga" é para cima ou para baixo
    meio_real = np.mean(y_data)
    if meio_real < 0:
        A_guess = -A_guess
        
    C_guess = y_data[0] # Começa no offset do começo da viga
    phi_guess = 0.0
    
    p0 = [A_guess, L_guess, phi_guess, C_guess]
    
    bounds = (
        [-np.inf, L_guess * 0.5, -np.pi, -np.inf],
        [np.inf, L_guess * 3.0, np.pi, np.inf]
    )
    
    try:
        popt, pcov = curve_fit(_funcao_teorica_viga_biapoiada, x_norm, y_data, p0=p0, bounds=bounds, maxfev=10000)
        y_teorico = _funcao_teorica_viga_biapoiada(x_norm, *popt)
        
        # Calcular R2 score
        r2 = r2_score(y_data, y_teorico)
        
        shape_df['modal_teorica_mm'] = y_teorico
        return shape_df, r2
    except Exception as e:
        print(f"Erro ao ajustar curva teórica: {e}")
        # Retorna R2 zero e usa a própria curva como fallback
        shape_df['modal_teorica_mm'] = np.nan
        return shape_df, 0.0


# ---------------------------------------------------------------------------
# Comparação com a forma teórica usando a geometria real da viga (MAC)
# ---------------------------------------------------------------------------

def calcular_mac(forma_a: np.ndarray, forma_b: np.ndarray) -> float:
    """
    Modal Assurance Criterion entre duas formas modais (mesmos pontos):
        MAC = |aᵀb|² / ((aᵀa)(bᵀb))
    Vai de 0 (sem relação) a 1 (formas proporcionais). Não depende da escala nem do sinal.
    """
    a = np.asarray(forma_a, dtype=float)
    b = np.asarray(forma_b, dtype=float)
    den = float(np.dot(a, a) * np.dot(b, b))
    return float(np.dot(a, b) ** 2 / den) if den > 0 else 0.0


def forma_teorica_biapoiada(posicao_mm: np.ndarray, L_mm: float, modo: int = 1) -> np.ndarray:
    """Forma do modo n de uma viga biapoiada (Euler-Bernoulli): sin(nπs/L), s medido do apoio."""
    return np.sin(modo * np.pi * np.asarray(posicao_mm, dtype=float) / L_mm)


def avaliar_forma_com_geometria(forma_df: pd.DataFrame, fator_escala_mm_px: float, geometria: dict,
                                coluna: str = 'displacement_mm') -> dict:
    """
    Compara a forma modal medida com o 1º modo teórico usando a geometria REAL da viga, sem
    parâmetros geométricos livres (DM-007). Diferente de ajustar_curva_teorica, em que L e
    a fase são livres e o R² sai otimista.

    geometria: {'L_mm': vão entre apoios, 'x0_mm': posição no vão (a partir do apoio
    esquerdo) da coluna x = 0 da ROI, 'modo': 1}. A posição de cada coluna é
    s = x0_mm + x_px · fator_escala. Exige a calibração de escala (mm/px).

    Usa por padrão a forma NÃO suavizada (coluna 'displacement_mm'): o Savitzky-Golay
    aproxima a curva de uma senoide suave e inflaria a concordância (DM-007).

    Retorna {'mac', 'r2_geometria_fixa', 'amplitude_ajustada', 'posicao_mm', 'forma_teorica'}.
    O R² aqui ajusta só a amplitude (mínimos quadrados de y ≈ A·φ_teórica).
    """
    L_mm = float(geometria['L_mm'])
    x0_mm = float(geometria.get('x0_mm', 0.0))
    modo = int(geometria.get('modo', 1))
    x_px = forma_df['posicao_x_pixels'].to_numpy(dtype=float)
    y = forma_df[coluna].to_numpy(dtype=float)
    s_mm = x0_mm + x_px * fator_escala_mm_px
    phi = forma_teorica_biapoiada(s_mm, L_mm, modo)
    A = float(np.dot(phi, y) / np.dot(phi, phi)) if np.dot(phi, phi) > 0 else 0.0
    residuo = y - A * phi
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(residuo ** 2)) / ss_tot if ss_tot > 0 else 0.0
    return {
        'mac': calcular_mac(y, phi),
        'r2_geometria_fixa': r2,
        'amplitude_ajustada': A,
        'posicao_mm': s_mm,
        'forma_teorica': A * phi,
    }


# ---------------------------------------------------------------------------
# Diagnóstico de cintilação da iluminação
# ---------------------------------------------------------------------------

def frequencia_aparente(f_hz: float, fs_hz: float) -> float:
    """Frequência em que um sinal de f_hz aparece após amostragem a fs_hz (com aliasing)."""
    return float(abs(((f_hz + fs_hz / 2.0) % fs_hz) - fs_hz / 2.0))


def diagnosticar_cintilacao(brilho_medio: np.ndarray, fs_hz: float, freq_rede_hz: float = 60.0) -> dict:
    """
    Procura no brilho médio do quadro, ao longo do tempo, a cintilação de lâmpadas ligadas
    à rede elétrica, que oscila a 2 × freq_rede (120 Hz no Brasil) e, com amostragem
    insuficiente, aparece dobrada (alias) em outra frequência (DM-008).

    Uma cintilação forte desloca a borda detectada e pode criar um pico espúrio no espectro
    da vibração — exatamente na frequência aparente reportada aqui.

    Retorna {'freq_esperada_hz', 'freq_aparente_hz', 'amplitude_niveis_cinza',
    'amplitude_pct', 'snr_db', 'suspeita', 'testavel'}. 'suspeita' = SNR > 10 dB.
    'testavel' = False quando o alias cai abaixo de max(1 Hz, 5·Δf): aí a cintilação não se
    distingue de deriva lenta de brilho (caso da Sony a 119,88 fps: alias em 0,12 Hz).
    """
    b = np.asarray(brilho_medio, dtype=float)
    f_esperada = 2.0 * freq_rede_hz
    f_aparente = frequencia_aparente(f_esperada, fs_hz)
    vazio = {'freq_esperada_hz': f_esperada, 'freq_aparente_hz': f_aparente,
             'amplitude_niveis_cinza': None, 'amplitude_pct': None, 'snr_db': None, 'suspeita': False,
             'testavel': True}
    N = len(b)
    if N < 16 or fs_hz <= 0:
        vazio['testavel'] = False
        return vazio
    # Se o alias cai muito perto de 0 Hz (fps ≈ múltiplo de 2×rede, ex.: 119,88 fps e 120 Hz),
    # a cintilação vira uma variação lenta de brilho indistinguível de deriva (ganho automático,
    # nuvens): o teste não se aplica.
    if f_aparente < max(1.0, 5.0 * fs_hz / N):
        vazio['testavel'] = False
        return vazio
    w = hann(N, sym=False)
    mag = np.abs(np.fft.rfft(detrend(b) * w))
    freqs = np.fft.rfftfreq(N, 1.0 / fs_hz)
    # Bin mais próximo da frequência aparente, tolerando ±1 bin (vazamento / fps impreciso)
    k = int(np.argmin(np.abs(freqs - f_aparente)))
    lo, hi = max(k - 1, 1), min(k + 2, len(mag))
    if lo >= hi:
        return vazio
    k_pico = lo + int(np.argmax(mag[lo:hi]))
    # Altura do pico pela parábola no log da magnitude: corrige a perda de "scalloping" da
    # janela de Hann quando a frequência cai entre bins (até −1,4 dB, ou −15 % na amplitude)
    mag_pico = mag[k_pico]
    if 0 < k_pico < len(mag) - 1:
        a, b_, c = np.log(np.maximum(mag[k_pico - 1:k_pico + 2], 1e-300))
        den = a - 2 * b_ + c
        if den < 0:
            d = 0.5 * (a - c) / den
            mag_pico = float(np.exp(b_ - 0.25 * (a - c) * d))
    amplitude = 2.0 * mag_pico / np.sum(w)  # amplitude senoidal equivalente (níveis de cinza)
    nivel_ruido = float(np.median(mag[1:])) if len(mag) > 1 else 0.0
    snr_db = 20.0 * np.log10(mag[k_pico] / nivel_ruido) if nivel_ruido > 0 else float('inf')
    media = float(np.mean(b))
    return {
        'freq_esperada_hz': f_esperada,
        'freq_aparente_hz': f_aparente,
        'amplitude_niveis_cinza': float(amplitude),
        'amplitude_pct': float(100.0 * amplitude / media) if media > 0 else None,
        'snr_db': float(snr_db),
        'suspeita': bool(snr_db > 10.0),
        'testavel': True,
    }


def prever_aliasing(f1_hz: float, fs_hz: float, modos=(2, 3)) -> dict:
    """
    Onde os modos superiores de uma viga biapoiada (f_n = n²·f₁) apareceriam no espectro
    amostrado a fs_hz, supondo que f1_hz seja o 1º modo. Com excitação senoidal só o modo
    excitado responde; com ruído branco ou impacto, os modos acima do Nyquist aparecem dobrados
    e podem ser confundidos com picos reais.

    Retorna {'nyquist_hz', 'f1_perto_do_nyquist', 'modos': [{n, f_hz, aparente_hz, dobrado}],
    'aviso'} — 'aviso' é None quando nada dobra.
    """
    nyq = fs_hz / 2.0
    lista = []
    for n in modos:
        fn = n * n * f1_hz
        lista.append({'n': n, 'f_hz': fn, 'aparente_hz': frequencia_aparente(fn, fs_hz),
                      'dobrado': fn > nyq})
    dobrados = [m for m in lista if m['dobrado']]
    perto = f1_hz > 0.8 * nyq
    partes = []
    if perto:
        partes.append(f"a frequência medida ({f1_hz:.2f} Hz) está perto do Nyquist ({nyq:.2f} Hz)")
    if dobrados:
        partes.append("se a viga for biapoiada, " + "; ".join(
            f"o modo {m['n']} (~{m['f_hz']:.0f} Hz) apareceria em ~{m['aparente_hz']:.1f} Hz"
            for m in dobrados) + " (picos falsos sob ruído branco ou impacto)")
    return {'nyquist_hz': nyq, 'f1_perto_do_nyquist': perto, 'modos': lista,
            'aviso': ("Aliasing: " + "; ".join(partes) + ".") if partes else None}
