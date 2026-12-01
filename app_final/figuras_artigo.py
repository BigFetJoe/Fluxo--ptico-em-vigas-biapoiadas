"""
Script único das figuras e tabelas da análise de resolução (Fase 4/5; D-083).

1. Exporta, de frames_saida/varredura_<clipe>/ (saída de varredura_resolucao.py, fora do git),
   os dados que o artigo usa para docs/artigo/dados/varredura_resolucao/ (versionado):
   a tabela CSV de cada clipe e formas_<clipe>.json (posição no vão em mm e forma não
   suavizada por fator).
2. Gera as figuras em docs/artigo/figuras/ (PNG 300 dpi + PDF) só a partir desses dados.
3. Opcional (--quadros): figura de exemplo da redução, lida do vídeo.

Uso (de dentro de app_final/):
    ..\\.venv\\Scripts\\python -X utf8 figuras_artigo.py [--sem-exportar] [--quadros]
"""
import argparse
import glob
import json
import os
import shutil

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, '..', 'docs', 'artigo', 'dados', 'varredura_resolucao')
FIGS = os.path.join(AQUI, '..', 'docs', 'artigo', 'figuras')
VIDEOS = os.path.join(AQUI, '..', '..', 'vídeos experimento 2026-07-06 sony')

# Clipes e condições (ficha do ensaio de 06/07)
CLIPES = {
    'C1322': ('aproximado', 'seno 20 Hz', 'sem luz'),
    'C1323': ('aproximado', 'seno 20 Hz', 'luz média'),
    'C1324': ('aproximado', 'seno 20 Hz', 'luz alta'),
    'C1319': ('aproximado', 'ruído branco', 'sem luz'),
    'C1320': ('aproximado', 'ruído branco', 'luz média'),
    'C1321': ('aproximado', 'ruído branco', 'luz alta'),
    'C1315': ('aberto', 'ruído branco', 'sem luz'),
    'C1316': ('aberto', 'ruído branco', 'luz média'),
    'C1317': ('aberto', 'ruído branco', 'luz alta'),
}
EXCLUIDOS = {'C1320'}  # 1º componente = deriva lenta em todos os fatores (Seção 5.5.4)
COR_LUZ = {'sem luz': '#1f3b73', 'luz média': '#c77c02', 'luz alta': '#c8102e'}
MARCA = {'seno 20 Hz': 'o', 'ruído branco': 's'}

# Versão em inglês para a entrega (--en): rótulos traduzidos, saída em docs/artigo/entrega/figuras
# e numeração da versão de entrega (nomes em NOMES_EN; None = figura não usada na entrega).
EN = False
TRAD = {'seno 20 Hz': '20 Hz sine', 'ruído branco': 'white noise', 'sem luz': 'no added light',
        'luz média': 'medium light', 'luz alta': 'high light'}
NOMES_EN = {'fig1_exemplo_reducao': 'Fig1_reduction_example', 'fig2_frequencia_forma_vs_fator': 'Fig2_frequency_shape_vs_r',
            'fig3_forma_vs_amplitude_px': None, 'fig4_mac_vs_diferenca': 'Fig3_MAC_vs_difference',
            'fig6_curvatura': 'Fig4_curvature_noise', 'fig5_evr_iluminacao': None}


def T(pt, en):
    return en if EN else pt


def exportar():
    os.makedirs(DADOS, exist_ok=True)
    base = os.path.join(AQUI, 'frames_saida')
    for c in CLIPES:
        pasta = os.path.join(base, f'varredura_{c}')
        csv, js = os.path.join(pasta, f'varredura_{c}.csv'), os.path.join(pasta, f'varredura_{c}.json')
        if not (os.path.exists(csv) and os.path.exists(js)):
            print(f'{c}: sem resultados em {pasta} (pulado)')
            continue
        shutil.copy(csv, DADOS)
        d = json.load(open(js, encoding='utf-8'))
        geo = d.get('geometria') or {}
        formas = {}
        for r in d['resultados']:
            x = np.asarray(r.get('matriz_posicao_x_px') or [], float)
            phi = np.asarray(r.get('forma_bruta_svd_mm') or [], float)
            k = r['fator_escala_mm_px']
            formas[f"{r['fator_reducao']:g}"] = {
                'x_mm': (geo.get('x0_mm', 0.0) + x * k).round(3).tolist(),
                'forma_mm': phi.round(6).tolist()}
        json.dump({'clipe': c, 'condicao': CLIPES[c], 'geometria': geo, 'formas': formas},
                  open(os.path.join(DADOS, f'formas_{c}.json'), 'w', encoding='utf-8'))
        print(f'{c}: exportado')


def tabela(c):
    p = os.path.join(DADOS, f'varredura_{c}.csv')
    return pd.read_csv(p, sep=';', decimal=',') if os.path.exists(p) else None


def salvar(fig, nome):
    if EN:
        nome = NOMES_EN.get(nome, nome)
        if nome is None:
            return
    os.makedirs(FIGS, exist_ok=True)
    for ext in ('png', 'pdf') + (('svg',) if EN else ()):  # SVG: vetorial, inserível no Word
        fig.savefig(os.path.join(FIGS, f'{nome}.{ext}'), dpi=300, bbox_inches='tight')
    print('figura:', nome)


def figuras():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': 0.3, 'figure.dpi': 100})

    zoom = [c for c in CLIPES if CLIPES[c][0] == 'aproximado' and c not in EXCLUIDOS and tabela(c) is not None]
    # Os clipes abertos ficam fora das Figs. 2–6: em r = 1 o 1º componente deles é a deriva, não o
    # modo, e as métricas contra r = 1 perdem o sentido. Eles entram na validação física (Fig. 8,
    # validacao_fisica.py).
    aberto = []

    def estilo(c):
        _, exc, luz = CLIPES[c]
        return dict(color=COR_LUZ[luz], marker=MARCA[exc], ms=4, lw=1.2,
                    ls='-' if CLIPES[c][0] == 'aproximado' else '--', label=f'{c} ({TRAD[exc] if EN else exc}, {TRAD[luz] if EN else luz})')

    # Fig. 2 — frequência e forma × fator de redução
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={'wspace': 0.35})
    for c in zoom + aberto:
        d = tabela(c)
        ok = d['freq_hz'] > 1  # perda total da frequência vira 0,03 Hz (deriva)
        if d['freq_hz'][0] > 1:  # clipes cuja referência é o modo (não a deriva)
            ax[0].plot(d['fator'][ok], np.abs(d['freq_hz'][ok] - d['freq_hz'][0]) / d['delta_f_hz'][0], **estilo(c))
        ax[1].plot(d['fator'][1:], 100 * d['dif_rms_rel_f1'][1:], **estilo(c))
    ax[0].set(xscale='log', xlabel=T('fator de redução r', 'reduction factor r'), ylabel='|f(r) − f(1)| / Δf', title=T('(a) frequência', '(a) frequency'))
    ax[0].yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%.2f'))
    ax[1].axhline(5, color='gray', lw=0.8, ls=':')
    ax[1].set(xscale='log', yscale='log', xlabel=T('fator de redução r', 'reduction factor r'),
              ylabel=T('diferença RMS da forma (% do pico)', 'RMS shape difference (% of peak)'),
              title=T('(b) forma não suavizada', '(b) unsmoothed mode shape'))
    for a in ax:
        a.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%g'))
    ax[1].legend(fontsize=6, loc='upper left')
    salvar(fig, 'fig2_frequencia_forma_vs_fator')
    plt.close(fig)

    # Fig. 3 — diferença da forma × amplitude em pixels da imagem analisada
    fig, ax = plt.subplots(figsize=(3.6, 3.0))
    for c in zoom + aberto:
        d = tabela(c)
        ax.plot(d['amplitude_px_reduzida'][1:], 100 * d['dif_rms_rel_f1'][1:], **estilo(c))
    ax.axhline(5, color='gray', lw=0.8, ls=':')
    ax.set(xscale='log', yscale='log', xlabel='amplitude da forma na imagem analisada (px)',
           ylabel='diferença RMS da forma (% do pico)')
    ax.invert_xaxis()
    salvar(fig, 'fig3_forma_vs_amplitude_px')
    plt.close(fig)

    # Fig. 4 — MAC não discrimina: MAC × diferença RMS
    fig, ax = plt.subplots(figsize=(3.6, 3.0))
    for c in zoom + aberto:
        d = tabela(c).iloc[1:]
        ax.plot(100 * d['dif_rms_rel_f1'], d['mac_bruto_vs_f1'], ls='none', **{k: v for k, v in estilo(c).items() if k != 'ls'})
    ax.set(xscale='log', xlabel=T('diferença RMS da forma (% do pico)', 'RMS shape difference (% of peak)'), ylabel=T('MAC em relação a r = 1', 'MAC with respect to r = 1'))
    ax.axhline(0.9, color='gray', lw=0.8, ls=':')
    salvar(fig, 'fig4_mac_vs_diferenca')
    plt.close(fig)

    # Fig. 5 — EVR × fator por iluminação
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
    for c in zoom + aberto:
        d = tabela(c)
        i = 0 if CLIPES[c][1] == 'seno 20 Hz' else 1
        ax[i].plot(d['fator'], d['evr_pct'], **estilo(c))
    ax[0].set(title=T('(a) seno 20 Hz', '(a) 20 Hz sine'), ylabel=T('EVR do 1º componente (%)', 'EVR of 1st component (%)'))
    ax[1].set(title=T('(b) ruído branco', '(b) white noise'))
    for a in ax:
        a.set(xscale='log', xlabel=T('fator de redução r', 'reduction factor r'))
        a.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%g'))
        a.legend(fontsize=6, loc='lower left')
    salvar(fig, 'fig5_evr_iluminacao')
    plt.close(fig)

    # Fig. 6 — ruído de curvatura relativo à curvatura do modo
    fig, ax = plt.subplots(figsize=(3.6, 3.0))
    for c in zoom + aberto:
        d = tabela(c)
        ax.plot(d['fator'], d['ruido_curvatura_rel'], **estilo(c))
    ax.axhline(1, color='k', lw=0.8, ls=':')
    ax.set(xscale='log', yscale='log', xlabel=T('fator de redução r', 'reduction factor r'),
           ylabel=T('ruído de curvatura / curvatura do modo', 'curvature noise / modal curvature'))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%g'))
    salvar(fig, 'fig6_curvatura')
    plt.close(fig)



def quadros():
    """Fig. 1 — o mesmo recorte da viga (C1322, 10 s) em r = 1, 8, 32 e 64."""
    import cv2
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import tools
    cap = cv2.VideoCapture(os.path.join(VIDEOS, 'C1322.MP4'))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(10 * 119.88))
    ok, f = cap.read()
    cap.release()
    if not ok:
        print('vídeo indisponível: fig1 pulada')
        return
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    roi = g[1080:1404, 1440:2400]  # trecho de 960 × 324 px em torno da viga
    fig, ax = plt.subplots(1, 4, figsize=(7.2, 1.3))
    for a, r in zip(ax, (1, 8, 32, 64)):
        red, _, _ = tools.reduzir_resolucao(roi, r)
        a.imshow(cv2.resize(red, roi.shape[::-1], interpolation=cv2.INTER_NEAREST), cmap='gray', vmin=0, vmax=255)
        a.set(title=f'r = {r}  ({red.shape[1]} × {red.shape[0]} px)', xticks=[], yticks=[])
        a.title.set_fontsize(7)
    salvar(fig, 'fig1_exemplo_reducao')
    plt.close(fig)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sem-exportar', action='store_true', help='usar só os dados já versionados')
    ap.add_argument('--quadros', action='store_true', help='gerar também a fig. 1 (lê o vídeo)')
    ap.add_argument('--en', action='store_true', help='rótulos em inglês, em docs/artigo/entrega/figuras')
    a = ap.parse_args()
    if a.en:
        EN = True
        FIGS = os.path.join(AQUI, '..', 'docs', 'artigo', 'entrega', 'figuras')
    if not a.sem_exportar:
        exportar()
    figuras()
    if a.quadros:
        quadros()
