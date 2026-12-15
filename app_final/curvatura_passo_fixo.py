"""
Curvatura modal com passo fixo em milímetros (teste pedido em 2026-12-02, D-116).

No artigo (§3.2) o ruído de curvatura é a 2ª diferença das formas das duas metades do registro
no passo NATIVO das colunas (h = 2 px da imagem reduzida, 0,095 mm no zoom a r = 1). Como o ruído
de uma 2ª diferença cresce com 1/h², parte do "não mensurável" pode vir do passo, não da câmera.
Aqui a forma de cada metade é promediada em faixas de largura h (mm) ao longo do vão e a
curvatura é a 2ª diferença dessas médias, para h fixo em mm em todas as resoluções. Também se
ajusta uma parábola a cada forma inteira (curvatura global = 2a).

Grandezas (todas relativas à curvatura teórica de pico A·(π/L)², A = pico da forma):
- ruido_rel: RMS de (κ_a − κ_b)/√2 — ruído de uma estimativa de meio registro;
- kappa_media_rel: média da curvatura do registro inteiro (esperado ≈ −sin(πx/L) ≈ −0,97 a −1);
- passo 'nativo' reproduz o ruido_curvatura_rel de varredura_resolucao.py (conferência).

Uso (de dentro de app_final/):
    ..\\.venv\\Scripts\\python -X utf8 curvatura_passo_fixo.py --clipes C1322 C1323 C1324 C1319 C1321 \\
        --fatores 1 4 16 32 --passos 5 10 20 40 --paralelo 3
Saída: ../docs/artigo/dados/curvatura_passo_fixo/curvatura_passo_fixo.csv (sep ';', decimal ',').
"""
import argparse
import os
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

VIDEOS = os.path.join('..', '..', 'vídeos experimento 2026-07-06 sony')
# mesmos argumentos de rodar_varredura_sony.sh (enquadramento aproximado)
ROI = {'y1': 50, 'y2': 85, 'x1': 0, 'x2': 100}
ESCALA = {'y1': 53, 'y2': 64, 'x1': 40, 'x2': 60, 'h_mm': 5.6}
CORTE_S, VAO_MM = 5.0, 760.0  # vão corrigido de 840 para 760 mm (D-125)


def _geometria(video):
    import cv2
    import tools
    cap = cv2.VideoCapture(video)
    largura, fps = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    k = tools.calcular_escala(video, ESCALA, None, frame_idx=int(round(CORTE_S * fps)))
    x1_px = tools._get_roi_coords((1, int(largura)), ROI)[0]
    return {'L_mm': VAO_MM, 'x0_mm': VAO_MM / 2 - (largura / 2 - x1_px) * k}


def _curv_faixas(x, phi, h):
    """Média de phi em faixas de largura h (mm) e 2ª diferença das médias / h²."""
    bordas = np.arange(x.min(), x.max() + 1e-9, h)
    idx = np.digitize(x, bordas) - 1
    n = len(bordas) - 1
    if n < 3:
        return None
    m = np.array([phi[idx == i].mean() if np.any(idx == i) else np.nan for i in range(n)])
    return np.diff(m, 2) / h ** 2


def _rodar(args):
    clipe, fator, passos = args
    import tools
    from varredura_resolucao import _forma_bruta, _metricas_brutas
    video = os.path.join(VIDEOS, f'{clipe}.MP4')
    geo = _geometria(video)
    t0 = time.perf_counter()
    r = tools.ler_vibracoes(video, os.path.join('frames_saida', f'curv_{clipe}_f{fator:g}'), 1, 0.0,
                            ROI, ESCALA, CORTE_S, status_cb=lambda m: None, geometria=geo,
                            intervalo_visualizacao=0, detector={'metodo': 'sobel'},
                            fator_reducao=fator)
    Y = r['matriz_deslocamentos']
    Y = Y.to_numpy() if hasattr(Y, 'to_numpy') else np.asarray(Y)
    k = r['fator_escala_mm_px']
    x = geo['x0_mm'] + np.asarray(r['matriz_posicao_x_px'], float) * k
    phi, _ = _forma_bruta(Y)
    n = Y.shape[0] // 2
    pa, _ = _forma_bruta(Y[:n])
    pb, _ = _forma_bruta(Y[n:2 * n])
    if np.dot(pa, pb) < 0:
        pb = -pb
    A = float(np.max(np.abs(phi)))
    ref = A * (np.pi / VAO_MM) ** 2
    linhas = []
    nativo = _metricas_brutas(Y, r)['ruido_curvatura_rel']
    h_nat = float(np.median(np.diff(x)))
    linhas.append({'passo': 'nativo', 'h_mm': h_nat, 'n_curv': len(x) - 2, 'ruido_rel': nativo,
                   'kappa_media_rel': float(np.mean(np.diff(phi, 2) / h_nat ** 2)) / ref})
    for h in passos:
        ka, kb, kf = (_curv_faixas(x, p, h) for p in (pa, pb, phi))
        if ka is None:
            continue
        d = (ka - kb) / np.sqrt(2)
        linhas.append({'passo': f'{h:g} mm', 'h_mm': h, 'n_curv': int(np.sum(np.isfinite(d))),
                       'ruido_rel': float(np.sqrt(np.nanmean(d ** 2))) / ref,
                       'kappa_media_rel': float(np.nanmean(kf)) / ref})
    # parábola no trecho inteiro: curvatura global = 2a
    xc = x - x.mean()
    ca, cb, cf = (2 * np.polyfit(xc, p, 2)[0] for p in (pa, pb, phi))
    linhas.append({'passo': 'parábola global', 'h_mm': float(x.max() - x.min()), 'n_curv': 1,
                   'ruido_rel': abs(ca - cb) / np.sqrt(2) / ref, 'kappa_media_rel': cf / ref})
    for l in linhas:
        l.update({'clipe': clipe, 'fator': fator, 'A_mm': A, 'kappa_teorico_pico_mm-1': ref,
                  'x_min_mm': float(x.min()), 'x_max_mm': float(x.max()), 'n_colunas': len(x),
                  'n_frames': Y.shape[0], 'tempo_s': time.perf_counter() - t0})
    return linhas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--clipes', nargs='+', default=['C1322', 'C1323', 'C1324', 'C1319', 'C1321'])
    ap.add_argument('--fatores', type=float, nargs='+', default=[1, 4, 16, 32])
    ap.add_argument('--passos', type=float, nargs='+', default=[5, 10, 20, 40])
    ap.add_argument('--paralelo', type=int, default=3)
    ap.add_argument('--saida', default=os.path.join('..', 'docs', 'artigo', 'dados', 'curvatura_passo_fixo'))
    a = ap.parse_args()
    tarefas = [(c, f, a.passos) for c in a.clipes for f in a.fatores]
    with ProcessPoolExecutor(max_workers=a.paralelo) as ex:
        res = [l for ls in ex.map(_rodar, tarefas) for l in ls]
    os.makedirs(a.saida, exist_ok=True)
    tab = pd.DataFrame(res)
    caminho = os.path.join(a.saida, 'curvatura_passo_fixo.csv')
    tab.to_csv(caminho, sep=';', decimal=',', index=False)
    with pd.option_context('display.width', 200, 'display.max_rows', 500):
        print(tab[['clipe', 'fator', 'passo', 'n_curv', 'ruido_rel', 'kappa_media_rel']].round(3))
    print(f'\nTabela: {caminho}')


if __name__ == '__main__':
    main()
