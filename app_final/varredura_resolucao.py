"""
Varredura de resolução (DM-011): roda ler_vibracoes num vídeo para vários fatores de redução
digital e grava uma tabela com as grandezas modais por fator.

Uso (de dentro de app_final/):
    ..\\.venv\\Scripts\\python -X utf8 varredura_resolucao.py VIDEO --corte 5 \\
        --roi 50 62 0 100 --escala 52 62 40 60 5.6 --fatores 1 2 4 8 16 --paralelo 3

    --roi     y1 y2 x1 x2 (% da imagem) — região da viga
    --escala  y1 y2 x1 x2 h_mm — caixa com a altura conhecida da viga (calibração mm/px,
              feita sempre na resolução original)
    --vao     vão L (mm); com escala, calcula o MAC contra sin(πx/L) supondo, como em todos os
              clipes do ensaio de 06/07, o centro do vão no centro horizontal da imagem

Saída: frames_saida/varredura_<video>/f<fator>/ (resultados de cada execução) e
frames_saida/varredura_<video>/varredura_<video>.csv (sep ';', decimal ',').
Colunas da tabela: ver `_linha`. As comparações com o primeiro fator da lista usam a forma SEM
Savitzky-Golay (mac_bruto_vs_f1, dif_rms_rel_f1, dif_max_rel_f1), nas mesmas posições físicas;
mac_sg_vs_f1 (com SG) fica só para comparação (D-079).
"""
import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd


def _rodar(args):
    """Executa um fator (em processo separado). Devolve o dicionário de resultados, sem a matriz."""
    video, pasta, fator, kw = args
    import tools
    t0 = time.perf_counter()
    r = tools.ler_vibracoes(video, pasta, 1, kw['fps'], kw['roi'], kw['escala'], kw['corte'],
                            status_cb=lambda m: None, geometria=kw['geometria'],
                            intervalo_visualizacao=0, detector=kw['detector'], fator_reducao=fator)
    Y = r.pop('matriz_deslocamentos', None)
    if Y is not None and Y.shape[0] > 10 and Y.shape[1] > 3:
        r.update(_metricas_brutas(Y, r))
    r['tempo_execucao_s'] = time.perf_counter() - t0
    return r


def _forma_bruta(Y):
    """1º modo pela SVD, como no pipeline (DM-004/005/006), mas SEM Savitzky-Golay."""
    import structural_modal_analysis as sma
    Yc = sma.remover_tendencia(Y, linear=True)
    U, S, Vt = np.linalg.svd(Yc, full_matrices=False)
    phi = S[0] * sma.amplitude_temporal(U[:, 0]) * Vt[0]
    if phi[np.argmax(np.abs(phi))] < 0:
        phi = -phi
    return phi, Yc - S[0] * np.outer(U[:, 0], Vt[0])


def _metricas_brutas(Y, r):
    """
    Métricas sem nenhuma suavização espacial além da do próprio detector (D-079):
    - forma_bruta_svd_mm: forma do 1º componente, por coluna;
    - ruido_forma_mm: desvio por coluna entre as formas das duas metades do registro, / √2
      (incerteza de uma forma de meio registro; não depende de referência);
    - residuo_coluna_mm: mediana, entre colunas, do RMS temporal do resíduo após o 1º
      componente (ruído + tudo que não é o modo, por "sensor virtual");
    - ruido_curvatura_rel: desvio da 2ª diferença da forma entre as metades, relativo à
      curvatura teórica de pico A·(π/L)² (só com geometria).
    """
    phi, R = _forma_bruta(Y)
    n = Y.shape[0] // 2
    pa, _ = _forma_bruta(Y[:n])
    pb, _ = _forma_bruta(Y[n:2 * n])
    if np.dot(pa, pb) < 0:
        pb = -pb
    out = {'forma_bruta_svd_mm': phi,
           'ruido_forma_mm': float(np.std(pa - pb) / np.sqrt(2)),
           'residuo_coluna_mm': float(np.median(np.sqrt(np.mean(R ** 2, axis=0)))),
           'ruido_curvatura_rel': None}
    geo, k, x = r.get('geometria'), r.get('fator_escala_mm_px'), r.get('matriz_posicao_x_px')
    if geo and k and x is not None and len(x) == Y.shape[1] and len(x) > 4:
        h = float(np.median(np.diff(x))) * k                     # espaçamento das colunas (mm)
        ka, kb = np.diff(pa, 2) / h ** 2, np.diff(pb, 2) / h ** 2
        A = max(float(np.max(np.abs(phi))), 1e-12)
        out['ruido_curvatura_rel'] = float(np.std(ka - kb) / np.sqrt(2) / (A * (np.pi / geo['L_mm']) ** 2))
    return out


def _mac(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.dot(a, b) ** 2 / (np.dot(a, a) * np.dot(b, b)))


def _linha(r, ref):
    fx, fy = r['fator_reducao_efetivo']
    k = r['fator_escala_mm_px']
    linha = {
        'fator': r['fator_reducao'], 'fx': fx, 'fy': fy,
        'roi_largura_px': (r['roi_px_reduzida'] or [None, None])[0],
        'roi_altura_px': (r['roi_px_reduzida'] or [None, None])[1],
        'escala_mm_px_efetiva': k * fy,
        'n_frames': r['n_frames_processados'], 'n_colunas': r['n_colunas'],
        'taxa_deteccao': r['taxa_deteccao'],
        'freq_hz': r['freq_hz'], 'delta_f_hz': r['delta_f_hz'],
        'erro_freq_rel_pct': None, 'evr_pct': r['evr_pct'], 'r2_livre': r['r2'],
        'mac_teorico': r['mac'], 'mac_sg_vs_f1': None,
        # métricas sem Savitzky-Golay (D-079)
        'amplitude_px_reduzida': r['amplitude_px_reduzida'],
        'amplitude_mm': (r['amplitude_px_reduzida'] or 0) * k * fy if r['amplitude_px_reduzida'] else None,
        'mac_bruto_vs_f1': None, 'dif_rms_rel_f1': None, 'dif_max_rel_f1': None,
        'ruido_forma_rel': None, 'residuo_coluna_mm': r.get('residuo_coluna_mm'),
        'ruido_curvatura_rel': r.get('ruido_curvatura_rel'),
        'tempo_s': r['tempo_execucao_s'],
        'erros': ' | '.join(r['erros']), 'avisos': ' | '.join(r['avisos']),
    }
    phi = r.get('forma_bruta_svd_mm')
    if phi is not None and len(phi):
        linha['ruido_forma_rel'] = r['ruido_forma_mm'] / max(float(np.max(np.abs(phi))), 1e-12)
    if ref is not None:
        if ref['freq_hz'] and r['freq_hz']:
            linha['erro_freq_rel_pct'] = 100 * (r['freq_hz'] - ref['freq_hz']) / ref['freq_hz']
        xa, fa = ref.get('forma_posicao_x_px'), ref.get('forma_modal_mm')
        xb, fb = r.get('forma_posicao_x_px'), r.get('forma_modal_mm')
        if xa is not None and xb is not None and len(xa) > 3 and len(xb) > 3:
            lo, hi = max(np.min(xa), np.min(xb)), min(np.max(xa), np.max(xb))
            xs = np.asarray(xb)[(np.asarray(xb) >= lo) & (np.asarray(xb) <= hi)]
            if len(xs) > 3:
                linha['mac_sg_vs_f1'] = _mac(np.interp(xs, xa, fa), np.interp(xs, xb, fb))
        # forma bruta (sem SG) contra a do 1º fator, nas mesmas posições físicas
        xa, fa = ref.get('matriz_posicao_x_px'), ref.get('forma_bruta_svd_mm')
        xb, fb = r.get('matriz_posicao_x_px'), phi
        if xa is not None and fb is not None and fa is not None and len(xa) > 3 and len(xb) > 3:
            xa, fa, xb, fb = map(np.asarray, (xa, fa, xb, fb))
            m = (xb >= xa.min()) & (xb <= xa.max())
            if m.sum() > 3:
                ra = np.interp(xb[m], xa, fa)
                A_ref = max(float(np.max(np.abs(fa))), 1e-12)
                d = fb[m] - ra
                linha['mac_bruto_vs_f1'] = _mac(ra, fb[m])
                linha['dif_rms_rel_f1'] = float(np.sqrt(np.mean(d ** 2)) / A_ref)
                linha['dif_max_rel_f1'] = float(np.max(np.abs(d)) / A_ref)
    return linha


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video')
    ap.add_argument('--fps', type=float, default=0.0, help='0 = do contêiner')
    ap.add_argument('--corte', type=float, default=0.0, help='segundos iniciais descartados')
    ap.add_argument('--roi', type=float, nargs=4, metavar=('Y1', 'Y2', 'X1', 'X2'), required=True)
    ap.add_argument('--escala', type=float, nargs=5, metavar=('Y1', 'Y2', 'X1', 'X2', 'H_MM'))
    ap.add_argument('--vao', type=float, default=None, help='vão L em mm (MAC teórico)')
    ap.add_argument('--fatores', type=float, nargs='+', default=[1, 2, 4, 8, 16])
    ap.add_argument('--metodo', default='sobel', choices=['sobel', 'canny_parabola', 'canny'])
    ap.add_argument('--paralelo', type=int, default=1)
    ap.add_argument('--saida', default=None)
    a = ap.parse_args()

    import cv2
    import tools
    nome = os.path.splitext(os.path.basename(a.video))[0]
    base = a.saida or os.path.join('frames_saida', f'varredura_{nome}')
    os.makedirs(base, exist_ok=True)

    roi = dict(zip(('y1', 'y2', 'x1', 'x2'), a.roi))
    escala = None
    geometria = None
    if a.escala:
        escala = dict(zip(('y1', 'y2', 'x1', 'x2', 'h_mm'), a.escala))
        if a.vao:
            cap = cv2.VideoCapture(a.video)
            largura = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            fps = a.fps or cap.get(cv2.CAP_PROP_FPS)
            cap.release()
            k = tools.calcular_escala(a.video, escala, None, frame_idx=int(round(a.corte * fps)))
            x1_px = tools._get_roi_coords((1, int(largura)), roi)[0]
            # centro do vão (L/2) no centro horizontal da imagem; x da forma é relativo à ROI
            geometria = {'L_mm': a.vao, 'x0_mm': a.vao / 2 - (largura / 2 - x1_px) * k}
    kw = dict(fps=a.fps, roi=roi, escala=escala, corte=a.corte, geometria=geometria,
              detector={'metodo': a.metodo})

    tarefas = [(a.video, os.path.join(base, f'f{f:g}'), f, kw) for f in a.fatores]
    if a.paralelo > 1:
        with ProcessPoolExecutor(max_workers=a.paralelo) as ex:
            resultados = list(ex.map(_rodar, tarefas))
    else:
        resultados = [_rodar(t) for t in tarefas]

    ref = resultados[0]
    tabela = pd.DataFrame([_linha(r, ref) for r in resultados])
    caminho = os.path.join(base, f'varredura_{nome}.csv')
    tabela.to_csv(caminho, sep=';', decimal=',', index=False)
    meta = {'video': a.video, 'argumentos': vars(a), 'geometria': geometria,
            'resultados': [{k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in r.items()}
                           for r in resultados]}
    with open(os.path.join(base, f'varredura_{nome}.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1, default=str)
    with pd.option_context('display.width', 200, 'display.max_columns', 30):
        print(tabela[['fator', 'roi_altura_px', 'n_colunas', 'taxa_deteccao', 'freq_hz', 'erro_freq_rel_pct',
                      'evr_pct', 'mac_bruto_vs_f1', 'dif_rms_rel_f1', 'dif_max_rel_f1', 'ruido_forma_rel',
                      'residuo_coluna_mm', 'ruido_curvatura_rel', 'amplitude_px_reduzida', 'tempo_s']].round(4))
    print(f'\nTabela: {caminho}')


if __name__ == '__main__':
    main()
