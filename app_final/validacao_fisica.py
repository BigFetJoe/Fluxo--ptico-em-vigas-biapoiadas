"""
Validação física da redução digital (D-084): compara o enquadramento aberto em resolução cheia
com o aproximado reduzido à mesma escala (r = 5,2), na mesma excitação e iluminação.

O 1º componente da SVD de alguns clipes é uma deriva lenta (C1315, C1320), que esconde o modo.
Para comparar os dois enquadramentos pela vibração, e não pela deriva, esta análise aplica aos
dois o MESMO passa-banda Butterworth de ordem 4, fase zero (filtfilt), de 5 a 50 Hz, antes da
SVD. Isso é só desta análise de validação; o pipeline não filtra (ver DM-012).

Saída: docs/artigo/dados/validacao_fisica.csv (sep ';', decimal ',') e
docs/artigo/figuras/fig7_validacao_fisica.png/.pdf

Uso (de dentro de app_final/): ..\\.venv\\Scripts\\python -X utf8 validacao_fisica.py
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.signal import butter, sosfiltfilt, detrend, welch

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, 'frames_saida')
DADOS = os.path.join(AQUI, '..', 'docs', 'artigo', 'dados')
FIGS = os.path.join(AQUI, '..', 'docs', 'artigo', 'figuras')
PARES = [('sem luz', 'C1315', 'C1319'), ('luz média', 'C1316', 'C1320'), ('luz alta', 'C1317', 'C1321')]
BANDA = (5.0, 50.0)


def carregar(c, f):
    """Matriz (tempo × coluna, mm), posições no vão (mm) e taxa de amostragem."""
    pasta = os.path.join(SAIDA, f'varredura_{c}')
    m = pd.read_csv(os.path.join(pasta, f'f{f:g}', 'matriz_deslocamentos.csv'), sep=';', decimal=',', index_col=0)
    d = json.load(open(os.path.join(pasta, f'varredura_{c}.json'), encoding='utf-8'))
    r = [x for x in d['resultados'] if abs(x['fator_reducao'] - f) < 1e-9][0]
    x_mm = d['geometria']['x0_mm'] + m.columns.astype(float).to_numpy() * r['fator_escala_mm_px']
    t = m.index.to_numpy(float)
    return m.to_numpy(float), x_mm, 1.0 / np.median(np.diff(t))


def analisar(Y, fs):
    Y = detrend(Y, axis=0)
    sos = butter(4, BANDA, btype='bandpass', fs=fs, output='sos')
    Yf = sosfiltfilt(sos, Y, axis=0)
    U, S, Vt = np.linalg.svd(Yf, full_matrices=False)
    evr = 100 * S[0] ** 2 / np.sum(S ** 2)
    fr, P = welch(U[:, 0], fs=fs, nperseg=min(1024, len(U)))
    banda = (fr >= BANDA[0]) & (fr <= BANDA[1])
    i = np.argmax(np.where(banda, P, 0))
    snr = 10 * np.log10(P[i] / np.median(P[banda]))
    phi = Vt[0] * S[0] / np.sqrt(len(U))  # RMS por coluna do 1º componente (mm)
    if phi[np.argmax(np.abs(phi))] < 0:
        phi = -phi
    resid = Yf - S[0] * np.outer(U[:, 0], Vt[0])
    n = len(Yf) // 2

    def forma(Z):
        u, s, vt = np.linalg.svd(Z, full_matrices=False)
        return vt[0] * s[0] / np.sqrt(len(u))
    pa, pb = forma(Yf[:n]), forma(Yf[n:2 * n])
    if np.dot(pa, pb) < 0:
        pb = -pb
    return {'f_hz': fr[i], 'snr_pico_db': snr, 'evr_pct': evr, 'phi': phi,
            'ruido_forma_mm': np.std(pa - pb) / np.sqrt(2),
            'residuo_coluna_mm': float(np.median(np.sqrt(np.mean(resid ** 2, axis=0))))}


def main():
    linhas, curvas = [], []
    for luz, ca, cz in PARES:
        try:
            Ya, xa, fsa = carregar(ca, 1)
            Yz1, xz1, fsz = carregar(cz, 1)
            Yz, xz, _ = carregar(cz, 5.2)
        except (FileNotFoundError, IndexError) as e:
            print(f'{luz}: dados ausentes ({e}); pulado')
            continue
        A, Z1, Z = analisar(Ya, fsa), analisar(Yz1, fsz), analisar(Yz, fsz)
        # trecho comum do vão
        lo, hi = max(xa.min(), xz.min()), min(xa.max(), xz.max())
        ma = (xa >= lo) & (xa <= hi)
        a_com = A['phi'][ma]
        z_com = np.interp(xa[ma], xz, Z['phi'])
        mac = float(np.dot(a_com, z_com) ** 2 / (np.dot(a_com, a_com) * np.dot(z_com, z_com)))
        for nome, c, R, x in (('aberto r=1', ca, A, xa), ('aproximado r=1', cz, Z1, xz1), ('aproximado r=5,2', cz, Z, xz)):
            m = (x >= lo) & (x <= hi)
            linhas.append({'iluminacao': luz, 'caso': nome, 'clipe': c, 'f_hz': R['f_hz'],
                           'snr_pico_db': R['snr_pico_db'], 'evr_pct_filtrado': R['evr_pct'],
                           'amplitude_rms_trecho_comum_mm': float(np.sqrt(np.mean(R['phi'][m] ** 2))),
                           'ruido_forma_mm': R['ruido_forma_mm'], 'residuo_coluna_mm': R['residuo_coluna_mm'],
                           'ruido_forma_rel': R['ruido_forma_mm'] / float(np.sqrt(np.mean(R['phi'][m] ** 2))),
                           'mac_aberto_vs_aprox52_trecho_comum': mac})
        curvas.append((luz, xa, A['phi'], xz, Z['phi'], lo, hi))
        print(f'{luz}: ok')
    if not linhas:
        return
    os.makedirs(DADOS, exist_ok=True)
    t = pd.DataFrame(linhas)
    t.to_csv(os.path.join(DADOS, 'validacao_fisica.csv'), sep=';', decimal=',', index=False)
    with pd.option_context('display.width', 250, 'display.max_columns', 20):
        print(t.round(4).to_string(index=False))

    # formas filtradas guardadas para refazer a figura sem reprocessar as matrizes
    json.dump([{'luz': c[0], 'x_aberto': np.round(c[1], 3).tolist(), 'phi_aberto': np.round(c[2], 7).tolist(),
                'x_aprox': np.round(c[3], 3).tolist(), 'phi_aprox': np.round(c[4], 7).tolist(),
                'lo': float(c[5]), 'hi': float(c[6])} for c in curvas],
              open(os.path.join(DADOS, 'validacao_fisica_formas.json'), 'w', encoding='utf-8'))
    figura()


def figura(en=False):
    """Fig. 7 (PT) ou Fig. 6 da versão de entrega (EN), a partir de validacao_fisica_formas.json."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    curvas = json.load(open(os.path.join(DADOS, 'validacao_fisica_formas.json'), encoding='utf-8'))
    luz_en = {'sem luz': 'no added light', 'luz média': 'medium light', 'luz alta': 'high light'}
    plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': 0.3})
    fig, axs = plt.subplots(1, len(curvas), figsize=(3.4 * len(curvas), 2.8), squeeze=False)
    for a, c in zip(axs[0], curvas):
        a.plot(c['x_aberto'], c['phi_aberto'], color='0.45', lw=0.8, label='full span, r = 1' if en else 'aberto, r = 1')
        a.plot(c['x_aprox'], c['phi_aprox'], color='#c8102e', lw=1, label='zoomed, r = 5.2' if en else 'aproximado, r = 5,2')
        a.axvspan(c['lo'], c['hi'], color='0.9', zorder=0)
        a.set(xlabel='position along the span (mm)' if en else 'posição no vão (mm)',
              title=f"{luz_en[c['luz']] if en else c['luz']} (5–50 Hz)")
        a.legend(fontsize=6)
    axs[0][0].set_ylabel('1st component, RMS (mm)' if en else '1º componente, RMS (mm)')
    pasta = os.path.join(AQUI, '..', 'docs', 'artigo', 'entrega', 'figuras') if en else FIGS
    nome = 'Fig5_physical_validation' if en else 'fig7_validacao_fisica'
    os.makedirs(pasta, exist_ok=True)
    for ext in ('png', 'pdf') + (('svg',) if en else ()):
        fig.savefig(os.path.join(pasta, f'{nome}.{ext}'), dpi=300, bbox_inches='tight')


if __name__ == '__main__':
    import sys
    if '--so-figura' in sys.argv:
        figura(en='--en' in sys.argv)
    else:
        main()
        figura(en=True)
