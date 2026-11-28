"""
Testes dos itens de rigor metodológico da Fase 1 (DM-003 a DM-008):
janela de Hann + interpolação do pico, remoção de tendência, amplitude por RMS, convenção de
sinal da forma modal, MAC com geometria real e diagnóstico de cintilação.
"""
import numpy as np
import pandas as pd
import pytest

import structural_modal_analysis as sma


# --- Frequência: janela de Hann + interpolação parabólica do log (DM-003) ---------------

@pytest.mark.parametrize("fracao_bin", np.round(np.arange(0.0, 1.0, 0.1), 1))
def test_interpolacao_do_pico_erro_menor_que_2pct_do_bin(df_modal_sintetico, fracao_bin):
    """
    Frequência real entre dois bins da FFT: o método novo erra < 0,02 bin
    (medido: máx. 0,016 bin); o antigo (bin, sem janela) erra até 0,5 bin.
    """
    fps, n_frames = 440.0, 1863
    delta_f = fps / n_frames
    f_real = (100 + fracao_bin) * delta_f
    info = {}
    f_est, _, _ = sma.calcular_frequencia_natural(df_modal_sintetico(f_real, fps, n_frames=n_frames), fps, info=info)
    assert abs(f_est - f_real) < 0.02 * delta_f
    assert abs(info['freq_hz_metodo_antigo'] - f_real) <= 0.5 * delta_f + 1e-9


def test_metodo_antigo_reproduzivel(df_modal_sintetico):
    """Com janela, interpolação e tendência desligadas, volta ao método anterior (pico no bin)."""
    fps = 440.0
    df = df_modal_sintetico(12.3, fps, n_frames=1863)
    info = {}
    f_novo, _, _ = sma.calcular_frequencia_natural(df, fps, info=info)
    f_antigo, _, _ = sma.calcular_frequencia_natural(df, fps, janela=False, interpolar=False, tendencia_linear=False)
    assert f_antigo == pytest.approx(info['freq_hz_metodo_antigo'])
    assert f_novo != pytest.approx(f_antigo, abs=1e-6)


def test_deriva_linear_nao_desloca_a_frequencia(df_modal_sintetico):
    """Uma deriva lenta (câmera/iluminação) somada à vibração é removida pela tendência linear."""
    fps, f_real = 440.0, 15.0
    df = df_modal_sintetico(f_real, fps, n_frames=2000, amplitude=0.2)
    df['displacement_mm'] += 5.0 * df['time_sec']  # deriva de 5 mm/s, grande frente a 0,2 mm
    info = {}
    f_est, _, _ = sma.calcular_frequencia_natural(df, fps, info=info)
    assert f_est == pytest.approx(f_real, abs=0.05 * info['delta_f_hz'])


# --- Forma modal: amplitude pela envoltória (DM-005) e sinal (DM-006) ---------------------

def test_amplitude_pouco_sensivel_a_ciclos_incompletos(df_modal_sintetico):
    """
    2000 frames a 440 fps e 10 Hz = 45,45 ciclos (incompletos). O método antigo (máximo de
    uma amostra) errava ~0,6 % aqui; o novo deve errar menos de 0,5 %.
    """
    A = 3.0
    forma = sma.extrair_forma_modal(df_modal_sintetico(10.0, 440.0, amplitude=A, n_frames=2000))
    x = forma['posicao_x_pixels'].to_numpy(float)
    esperado = A * np.sin(np.pi * (x + 1) / (x.max() + 2))
    medido = forma['displacement_mm'].to_numpy(float)
    assert np.max(np.abs(medido - esperado)) / A < 0.005


def test_amplitude_robusta_a_um_pico_isolado(df_modal_sintetico):
    """Um único frame espúrio (ex.: falha de detecção) não deve inflar a amplitude."""
    A = 2.0
    df = df_modal_sintetico(10.0, 440.0, amplitude=A, n_frames=4400)
    t0 = df['time_sec'].unique()[1000]
    df.loc[df['time_sec'] == t0, 'displacement_mm'] *= 4.0  # frame com o dobro do dobro
    forma = sma.extrair_forma_modal(df)
    assert forma['displacement_mm'].max() / A < 1.02


def test_amplitude_de_registro_nao_estacionario(df_modal_sintetico):
    """
    Como nos ensaios reais: repouso, vibração de amplitude A, repouso. A amplitude da forma
    deve ser a do trecho em vibração (não diluída pelo repouso, como seria com RMS global).
    """
    A = 2.0
    df = df_modal_sintetico(20.0, 440.0, amplitude=A, n_frames=4400)
    t = df['time_sec']
    ativo = (t > 3.0) & (t < 7.0)  # 40 % do registro vibrando
    df.loc[~ativo, 'displacement_mm'] = 0.0
    forma = sma.extrair_forma_modal(df)
    assert forma['displacement_mm'].max() / A == pytest.approx(1.0, abs=0.03)


def test_sinal_da_forma_independe_do_sinal_dos_dados(df_modal_sintetico):
    df = df_modal_sintetico(10.0, 440.0, n_frames=2000)
    df_neg = df.copy()
    df_neg['displacement_mm'] *= -1
    a = sma.extrair_forma_modal(df)['displacement_mm'].to_numpy()
    b = sma.extrair_forma_modal(df_neg)['displacement_mm'].to_numpy()
    assert np.allclose(a, b)
    assert a[np.argmax(np.abs(a))] > 0


# --- MAC e geometria real (DM-007) --------------------------------------------------------

def test_mac_propriedades():
    x = np.linspace(0, 1000, 101)
    m1 = sma.forma_teorica_biapoiada(x, 1000.0, 1)
    m2 = sma.forma_teorica_biapoiada(x, 1000.0, 2)
    assert sma.calcular_mac(m1, m1) == pytest.approx(1.0)
    assert sma.calcular_mac(m1, -3.7 * m1) == pytest.approx(1.0)   # escala e sinal
    assert sma.calcular_mac(m1, m2) == pytest.approx(0.0, abs=1e-12)  # modos ortogonais no vão


def test_geometria_fixa_recupera_amplitude_e_mac():
    """Segmento de 300 mm visto pela câmera, começando a 200 mm do apoio, vão de 1000 mm."""
    escala = 0.5  # mm/px
    x_px = np.arange(0, 600, 2.0)
    s = 200.0 + x_px * escala
    forma_df = pd.DataFrame({'posicao_x_pixels': x_px,
                             'displacement_mm': 1.7 * np.sin(np.pi * s / 1000.0)})
    r = sma.avaliar_forma_com_geometria(forma_df, escala, {'L_mm': 1000.0, 'x0_mm': 200.0})
    assert r['mac'] == pytest.approx(1.0, abs=1e-12)
    assert r['amplitude_ajustada'] == pytest.approx(1.7)
    # Geometria errada (x0 deslocado 150 mm) derruba o R² com geometria fixa
    errada = sma.avaliar_forma_com_geometria(forma_df, escala, {'L_mm': 1000.0, 'x0_mm': 350.0})
    assert errada['r2_geometria_fixa'] < r['r2_geometria_fixa']


# --- Cintilação (DM-008) ------------------------------------------------------------------

def test_cintilacao_detectada_a_120hz():
    fs = 440.0
    t = np.arange(2000) / fs
    rng = np.random.default_rng(0)
    brilho = 150 + 1.5 * np.sin(2 * np.pi * 120 * t) + rng.normal(0, 0.3, t.size)
    d = sma.diagnosticar_cintilacao(brilho, fs, 60.0)
    assert d['freq_aparente_hz'] == pytest.approx(120.0)
    assert d['suspeita']
    assert d['amplitude_niveis_cinza'] == pytest.approx(1.5, rel=0.05)


def test_cintilacao_com_alias():
    """A 200 fps (Nyquist 100 Hz), os 120 Hz aparecem em 80 Hz."""
    fs = 200.0
    assert sma.frequencia_aparente(120.0, fs) == pytest.approx(80.0)
    t = np.arange(2000) / fs
    brilho = 150 + 1.0 * np.sin(2 * np.pi * 120 * t)
    d = sma.diagnosticar_cintilacao(brilho, fs, 60.0)
    assert d['freq_aparente_hz'] == pytest.approx(80.0)
    assert d['suspeita']


def test_sem_cintilacao_nao_acusa():
    fs = 440.0
    brilho = 150 + np.random.default_rng(1).normal(0, 0.3, 2000)
    assert not sma.diagnosticar_cintilacao(brilho, fs, 60.0)['suspeita']


def test_cintilacao_nao_testavel_quando_alias_perto_de_zero():
    """Sony a 119,88 fps: 120 Hz aparecem em 0,12 Hz, indistinguível de deriva — não testável."""
    fs = 119.88
    t = np.arange(2400) / fs
    brilho = 150 + 0.5 * t  # deriva lenta (ex.: ganho automático)
    d = sma.diagnosticar_cintilacao(brilho, fs, 60.0)
    assert d['freq_aparente_hz'] == pytest.approx(0.12, abs=0.001)
    assert d['testavel'] is False
    assert d['suspeita'] is False
