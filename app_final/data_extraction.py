import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import List, Tuple, Optional
import cv2

# Núcleo de medição: detecção da borda superior da viga (sub-pixel) e acumulação da série
# temporal de cada coluna. Versão otimizada (Fase 2, 2026-11-28): mesmo algoritmo e mesmos
# resultados da versão original (guardada em tests/implementacao_referencia.py e conferida
# por tests/test_equivalencia_fase2.py), com o laço por coluna vetorizado em NumPy e a
# série guardada como matriz densa.


@dataclass
class FrameData:
    """
    Data structure representing the extraction result from a single frame.
    """
    frame_index: int
    timestamp: float
    # List of (x, y) points found on the top edge
    # Using float because sub-pixel detection might return non-integers
    edge_points: List[Tuple[float, float]] = field(default_factory=list)


METODOS_DETECCAO = ('sobel', 'canny_parabola', 'canny')


def sobel_y_float(image: np.ndarray) -> np.ndarray:
    """
    Blur gaussiano 5×5 + Sobel-Y (ksize 3), ambos em float32 (DM-010).

    O blur em uint8 devolvia uint8, isto é, arredondava a imagem suavizada para inteiros. Numa
    borda larga (vários px de transição) isso cria degraus e patamares no perfil de |Gy|, e o
    vértice da parábola subpixel passa a depender do arredondamento: erro máximo de 0,05 a
    0,34 px para borrão óptico σ = 1 a 3 px, contra 0,03 a 0,06 px em float. Como a largura da
    borda em px muda com a resolução, o artefato contaminaria a análise de resolução.
    """
    blur = cv2.GaussianBlur(image.astype(np.float32, copy=False), (5, 5), 0)
    return cv2.Sobel(blur, cv2.CV_32F, 0, 1, ksize=3)


class EdgeDetector:
    """
    Borda superior da viga, por coluna (a cada `step` px). Três métodos (ADR-003):

    - 'sobel' (padrão): Gaussian blur 5×5 → Sobel-Y (ksize 3), ambos em float32 (DM-010) → |grad| > grad_threshold →
      primeiro máximo local de cima para baixo → interpolação parabólica de 3 pontos.
      Desempates (idênticos à versão original): se nenhuma amostra acima do limiar for máximo
      local, usa a primeira acima do limiar; na primeira ou última linha, posição inteira.
    - 'canny_parabola': Gaussian blur 5×5 → Canny (limiares canny_baixo/canny_alto, histerese,
      magnitude L2) → primeiro pixel de borda de cima para baixo → mesma parábola sobre |Sobel-Y|
      em torno dele (só se o perfil for côncavo ali e o ajuste ficar a menos de 1 px).
    - 'canny': como 'canny_parabola', sem o refinamento (precisão de 1 px).

    Os limiares do Canny são na escala da magnitude do gradiente de Sobel 3×3 (L2) e NÃO são
    comparáveis ao grad_threshold do método 'sobel' (que usa só a derivada vertical).
    """
    def __init__(self, step: int = 2, grad_threshold: float = 30.0, metodo: str = 'sobel',
                 canny_baixo: float = 50.0, canny_alto: float = 150.0):
        if metodo not in METODOS_DETECCAO:
            raise ValueError(f"método de detecção desconhecido: {metodo!r} (use {METODOS_DETECCAO})")
        if canny_baixo > canny_alto:
            raise ValueError("canny_baixo deve ser <= canny_alto")
        self.step = step
        self.grad_threshold = grad_threshold
        self.metodo = metodo
        self.canny_baixo = canny_baixo
        self.canny_alto = canny_alto

    def parametros(self) -> dict:
        """Parâmetros efetivos (para registro nos resultados)."""
        p = {'metodo': self.metodo, 'step': self.step}
        if self.metodo == 'sobel':
            p['grad_threshold'] = self.grad_threshold
        else:
            p.update(canny_baixo=self.canny_baixo, canny_alto=self.canny_alto)
        return p

    def detect_arrays(self, image_roi: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Versão vetorizada: devolve (xs, ys) como arrays float64, em ordem crescente de x."""
        if self.metodo != 'sobel':
            return self._detect_canny(image_roi, refinar=(self.metodo == 'canny_parabola'))
        grad = sobel_y_float(image_roi)
        h, w = image_roi.shape
        colunas = np.arange(0, w, self.step)
        G = np.abs(grad[:, ::self.step]).astype(np.float64)   # h × n_colunas
        acima = G > self.grad_threshold

        tem_borda = acima.any(axis=0)
        # Máximo local (>= aos dois vizinhos), só nas linhas internas
        pico = np.zeros_like(acima)
        if h >= 3:
            pico[1:-1] = (G[1:-1] >= G[:-2]) & (G[1:-1] >= G[2:])
        candidato = acima & pico
        tem_pico = candidato.any(axis=0)
        # Primeira ocorrência por coluna (argmax de booleanos devolve o primeiro True)
        y_pico = np.where(tem_pico, candidato.argmax(axis=0), acima.argmax(axis=0))

        sel = np.nonzero(tem_borda)[0]
        xs = colunas[sel].astype(np.float64)
        yp = y_pico[sel]
        ys = yp.astype(np.float64)

        interno = (yp > 0) & (yp < h - 1)
        idx = np.nonzero(interno)[0]
        if idx.size:
            c = sel[idx]
            y0 = yp[idx]
            g1 = G[y0 - 1, c]
            g2 = G[y0, c]
            g3 = G[y0 + 1, c]
            den = g1 - 2 * g2 + g3
            ok = den != 0
            offset = np.zeros(idx.size)
            offset[ok] = 0.5 * (g1[ok] - g3[ok]) / den[ok]
            ys[idx] = y0 + offset
        return xs, ys

    def _detect_canny(self, image_roi: np.ndarray, refinar: bool) -> Tuple[np.ndarray, np.ndarray]:
        # cv2.Canny exige imagem de 8 bits: a escolha do pixel inteiro usa o blur em uint8;
        # o refinamento subpixel (abaixo) usa o blur em ponto flutuante (DM-010).
        blur = cv2.GaussianBlur(image_roi, (5, 5), 0)
        bordas = cv2.Canny(blur, self.canny_baixo, self.canny_alto, apertureSize=3, L2gradient=True)
        h, w = image_roi.shape
        colunas = np.arange(0, w, self.step)
        E = bordas[:, ::self.step] > 0
        tem = E.any(axis=0)
        sel = np.nonzero(tem)[0]
        y0 = E.argmax(axis=0)[sel]
        xs = colunas[sel].astype(np.float64)
        ys = y0.astype(np.float64)
        if refinar and sel.size:
            G = np.abs(sobel_y_float(image_roi)[:, ::self.step]).astype(np.float64)
            interno = (y0 > 0) & (y0 < h - 1)
            idx = np.nonzero(interno)[0]
            if idx.size:
                c, yy = sel[idx], y0[idx]
                g1, g2, g3 = G[yy - 1, c], G[yy, c], G[yy + 1, c]
                den = g1 - 2 * g2 + g3
                ok = den < 0
                offset = np.zeros(idx.size)
                offset[ok] = 0.5 * (g1[ok] - g3[ok]) / den[ok]
                offset[np.abs(offset) > 1] = 0.0
                ys[idx] = yy + offset
        return xs, ys

    @staticmethod
    def visualizar(image_roi: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
        """Imagem BGR com os pontos detectados em vermelho (arredondados só para desenhar)."""
        img_vis = cv2.cvtColor(image_roi, cv2.COLOR_GRAY2BGR)
        for x, y in zip(xs, ys):
            cv2.circle(img_vis, (int(x), int(round(y))), 1, (0, 0, 255), -1)
        return img_vis

    def detect(self, image_roi: np.ndarray, gerar_visualizacao: bool = True):
        """
        Interface original: devolve (lista de (x, y), imagem de visualização ou None).
        """
        xs, ys = self.detect_arrays(image_roi)
        pontos = list(zip(xs.tolist(), ys.tolist()))
        img_vis = self.visualizar(image_roi, xs, ys) if gerar_visualizacao else None
        return pontos, img_vis


class VibrationTimeSeries:
    """
    Acumula as bordas detectadas frame a frame e converte em deslocamentos físicos.

    Guarda, por frame, os arrays (xs, ys); a matriz densa tempo × coluna é montada uma vez
    em to_dataframe() (resultado em cache até o próximo add_frame).

    Regras (idênticas à versão original):
    - colunas identificadas por int(x), na ordem em que aparecem pela primeira vez;
    - um frame conta como inválido para uma coluna só depois que ela apareceu;
      confiabilidade = válidas / (válidas + inválidas) × 100;
    - lacunas: spline cúbica (pandas, sobre o índice) se houver > 3 leituras, senão linear;
      depois bfill/ffill;
    - deslocamento = y − média temporal da coluna; em mm = × scale_factor.
    """
    def __init__(self, fps: float = 30.0, scale_factor: float = 1.0):
        """
        :param fps: Frames per second of the video.
        :param scale_factor: Conversion factor (e.g., mm per pixel). 1.0 means data is in pixels.
        """
        self.fps = fps
        self.scale_factor = scale_factor
        self._frames: List[int] = []
        self._xs: List[np.ndarray] = []
        self._ys: List[np.ndarray] = []
        self._cache_df: Optional[pd.DataFrame] = None
        self._cache_resumo: Optional[pd.DataFrame] = None

    def add_frame(self, frame_idx: int, points):
        """Registra os pontos de um frame: lista de (x, y) ou tupla de arrays (xs, ys)."""
        if isinstance(points, tuple) and len(points) == 2 and isinstance(points[0], np.ndarray):
            xs, ys = points
        else:
            arr = np.asarray(points, dtype=np.float64).reshape(-1, 2)
            xs, ys = arr[:, 0], arr[:, 1]
        self._frames.append(int(frame_idx))
        self._xs.append(np.asarray(xs, dtype=np.float64).astype(np.int64))
        self._ys.append(np.asarray(ys, dtype=np.float64))
        self._cache_df = None
        self._cache_resumo = None

    def _montar(self):
        """Monta a matriz densa, preenche lacunas e calcula o DataFrame longo e o resumo."""
        if not self._frames:
            self._cache_df = pd.DataFrame()
            self._cache_resumo = pd.DataFrame()
            return

        # Instantes únicos e ordenados (como o conjunto global da versão original)
        tempos_frames = np.array(self._frames, dtype=np.float64) / self.fps
        tempos = np.unique(tempos_frames)
        linha_do_frame = np.searchsorted(tempos, tempos_frames)

        # Colunas na ordem da primeira aparição
        ordem, primeira_linha_frame = [], {}
        for k, xs in enumerate(self._xs):
            for x in xs.tolist():
                if x not in primeira_linha_frame:
                    primeira_linha_frame[x] = k
                    ordem.append(x)
        if not ordem:
            self._cache_df = pd.DataFrame()
            self._cache_resumo = pd.DataFrame()
            return
        col_de_x = {x: j for j, x in enumerate(ordem)}
        T, X = len(tempos), len(ordem)

        Y = np.full((T, X), np.nan)
        validas = np.zeros(X, dtype=np.int64)
        presente = np.zeros((len(self._frames), X), dtype=bool)
        for k, (xs, ys) in enumerate(zip(self._xs, self._ys)):
            if xs.size == 0:
                continue
            j = np.fromiter((col_de_x[x] for x in xs.tolist()), dtype=np.int64, count=xs.size)
            Y[linha_do_frame[k], j] = ys
            presente[k, j] = True
        validas = presente.sum(axis=0)

        # Frames inválidos: frames (na ordem de chegada) após a 1ª aparição em que a coluna faltou
        frames_arr = np.array(self._frames)
        invalidos_por_col = []
        for j, x in enumerate(ordem):
            k0 = primeira_linha_frame[x]
            faltou = ~presente[k0 + 1:, j]
            invalidos_por_col.append(frames_arr[k0 + 1:][faltou].tolist())
        n_invalidos = np.array([len(v) for v in invalidos_por_col])
        confiabilidade = np.where(validas + n_invalidos > 0,
                                  validas / np.maximum(validas + n_invalidos, 1) * 100, 0.0)

        # Preenchimento de lacunas, só nas colunas que têm alguma
        for j in np.nonzero(np.isnan(Y).any(axis=0))[0]:
            s = pd.Series(Y[:, j])
            if s.notna().sum() > 3:
                s = s.interpolate(method='spline', order=3)
            else:
                s = s.interpolate(method='linear')
            Y[:, j] = s.bfill().ffill().to_numpy()

        media = Y.mean(axis=0)
        desloc_px = Y - media
        desloc_mm = desloc_px * self.scale_factor

        # DataFrame longo: um bloco de T linhas por coluna, na ordem das colunas
        self._cache_df = pd.DataFrame({
            'time_sec': np.tile(tempos, X),
            'y_px': Y.T.ravel(),
            'displacement_px': desloc_px.T.ravel(),
            'displacement_mm': desloc_mm.T.ravel(),
            'posicao_x_pixels': np.repeat(np.array(ordem, dtype=np.int64), T),
            'confiabilidade': np.repeat(confiabilidade, T),
            'leituras_validas': np.repeat(validas, T),
        })
        self._cache_resumo = pd.DataFrame({
            'posicao_x_pixels': ordem,
            'confiabilidade': confiabilidade,
            'leituras_validas': validas,
            'n_frames_invalidos': n_invalidos,
            'frames_invalidos': [str(v) for v in invalidos_por_col],
        })

    def to_dataframe(self) -> pd.DataFrame:
        """
        DataFrame longo (uma linha por instante × coluna) com y_px, deslocamento (px e mm),
        confiabilidade e leituras válidas. A lista de frames inválidos de cada coluna fica em
        resumo_colunas() (antes era repetida como texto em todas as linhas).
        """
        if self._cache_df is None:
            self._montar()
        return self._cache_df

    def resumo_colunas(self) -> pd.DataFrame:
        """Uma linha por coluna: confiabilidade, leituras válidas e lista de frames inválidos."""
        if self._cache_resumo is None:
            self._montar()
        return self._cache_resumo

    def matriz(self) -> pd.DataFrame:
        """Matriz espaço-tempo de deslocamentos (linhas = tempo, colunas = x em px), em mm."""
        df = self.to_dataframe()
        if df.empty:
            return pd.DataFrame()
        return df.pivot(index='time_sec', columns='posicao_x_pixels', values='displacement_mm')

    def save_csv(self, filepath: str):
        """CSV longo (formato brasileiro: ';' e ',')."""
        df = self.to_dataframe()
        if not df.empty:
            df.to_csv(filepath, index=False, sep=';', decimal=',')
            print(f"Data successfully saved to {filepath}")
        else:
            print("No data to save.")

    def save_resumo_csv(self, filepath: str):
        """CSV com uma linha por coluna (confiabilidade e frames inválidos)."""
        resumo = self.resumo_colunas()
        if not resumo.empty:
            resumo.to_csv(filepath, index=False, sep=';', decimal=',')

    def save_matrix_csv(self, filepath: str):
        """
        Exports the matrix of points along x by displacement in a CSV,
        where columns are the points and rows are the displacements.
        """
        matriz_df = self.matriz()
        if not matriz_df.empty:
            # Equivale a to_csv(sep=';', decimal=','), que é ~1,5× mais lento: a matriz só tem
            # números (cabeçalho e índice incluídos), então o único '.' é o separador decimal.
            texto = matriz_df.to_csv(sep=';').replace('.', ',')
            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                f.write(texto)
            print(f"Matrix data successfully saved to {filepath}")
        else:
            print("No data to save as matrix.")
