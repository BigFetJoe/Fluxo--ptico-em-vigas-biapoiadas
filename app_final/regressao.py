"""
Teste de regressão numérica do pipeline.

Roda o processamento completo num vídeo de referência e compara os resultados numéricos
(frequência, EVR, R², forma modal, estatísticas da matriz de deslocamentos) com valores de
ouro gravados em tests/referencia_regressao.json. Serve para garantir que otimizações e
refatorações NÃO mudam os resultados.

Uso (de dentro de códigos/app_final):
    python -X utf8 regressao.py            # compara com a referência
    python -X utf8 regressao.py --gravar   # (re)grava a referência — só quando uma mudança
                                           # de resultado for INTENCIONAL; registrar o motivo
                                           # no commit

O vídeo fica fora do repositório (raiz do projeto). Se não existir, o teste é pulado.
"""
import os
import sys
import json
import shutil
import tempfile
import argparse
import subprocess
import datetime

import numpy as np

PASTA_APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PASTA_APP)

RAIZ_PROJETO = os.path.abspath(os.path.join(PASTA_APP, "..", ".."))
ARQ_REFERENCIA = os.path.join(PASTA_APP, "tests", "referencia_regressao.json")

# Caso de referência: ensaio real do dia 2 (curto, 1863 frames), câmera a 440 fps,
# ROI padrão da interface. Mudar isto invalida a referência gravada.
CASO_REFERENCIA = {
    'video_relativo': os.path.join("vídeos experimento dia 2", "pos 5 (1).mp4"),
    'taxa_extracao': 1,
    'fps_video': 440.0,
    'roi': {'x1': 0, 'x2': 100, 'y1': 40, 'y2': 70},
    'escala': None,
    'segundos_iniciais': 0.0,
}

# Tolerâncias relativas. Refatorações devem reproduzir os números praticamente bit a bit;
# a folga cobre só diferenças de arredondamento de ponto flutuante (ordem das operações).
RTOL = 1e-6
ATOL_FORMA = 1e-6  # mm (ou px, sem escala)


def _hash_git():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=PASTA_APP,
            stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return None


def caminho_video_referencia():
    return os.path.join(RAIZ_PROJETO, CASO_REFERENCIA['video_relativo'])


def executar_caso(video=None, pasta_saida=None, manter_saida=False):
    """Roda o pipeline no caso de referência e devolve o dicionário de resultados."""
    import tools as tll
    video = video or caminho_video_referencia()
    pasta_saida = pasta_saida or os.path.join(tempfile.gettempdir(), "shm_regressao_saida")
    try:
        return tll.ler_vibracoes(
            video, pasta_saida,
            CASO_REFERENCIA['taxa_extracao'], CASO_REFERENCIA['fps_video'],
            ROI_dict=CASO_REFERENCIA['roi'], escala_dict=CASO_REFERENCIA['escala'],
            segundos_iniciais=CASO_REFERENCIA['segundos_iniciais'],
            status_cb=lambda msg: None)
    finally:
        if not manter_saida and os.path.exists(pasta_saida):
            shutil.rmtree(pasta_saida, ignore_errors=True)


def resumo_numerico(resultado):
    """Extrai do resultado só os números comparáveis (serializáveis em JSON)."""
    Y = resultado['matriz_deslocamentos']
    forma = resultado['forma_modal_mm']
    return {
        'freq_hz': resultado['freq_hz'],
        'evr_pct': resultado['evr_pct'],
        'r2': resultado['r2'],
        'n_frames_processados': resultado['n_frames_processados'],
        'n_colunas': resultado['n_colunas'],
        'matriz_forma': list(Y.shape),
        'matriz_media_abs': float(np.nanmean(np.abs(Y))),
        'matriz_desvio': float(np.nanstd(Y)),
        'matriz_n_nan': int(np.isnan(Y).sum()),
        'forma_modal_mm': [float(v) for v in forma],
    }


def comparar(atual, referencia):
    """Devolve a lista de divergências (vazia = passou)."""
    falhas = []
    for chave in ('n_frames_processados', 'n_colunas', 'matriz_forma', 'matriz_n_nan'):
        if atual[chave] != referencia[chave]:
            falhas.append(f"{chave}: {atual[chave]} != referência {referencia[chave]}")
    for chave in ('freq_hz', 'evr_pct', 'r2', 'matriz_media_abs', 'matriz_desvio'):
        a, r = atual[chave], referencia[chave]
        if a is None or r is None or not np.isclose(a, r, rtol=RTOL, atol=0):
            falhas.append(f"{chave}: {a!r} != referência {r!r} (rtol={RTOL})")
    fa, fr = np.asarray(atual['forma_modal_mm']), np.asarray(referencia['forma_modal_mm'])
    if fa.shape != fr.shape:
        falhas.append(f"forma_modal_mm: tamanho {fa.shape} != referência {fr.shape}")
    elif not np.allclose(fa, fr, rtol=RTOL, atol=ATOL_FORMA):
        falhas.append(f"forma_modal_mm: diferença máxima {np.max(np.abs(fa - fr)):.3e}")
    return falhas


def gravar_referencia(resultado):
    dados = {
        'descricao': "Valores de ouro do pipeline para o caso de referência (ver regressao.py).",
        'gravado_em': datetime.datetime.now().isoformat(timespec='seconds'),
        'commit': _hash_git(),
        'caso': CASO_REFERENCIA,
        'resultados': resumo_numerico(resultado),
        'tempo_total_s': resultado['tempos_s']['total'],
    }
    os.makedirs(os.path.dirname(ARQ_REFERENCIA), exist_ok=True)
    with open(ARQ_REFERENCIA, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    print(f"Referência gravada em {ARQ_REFERENCIA}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gravar", action="store_true", help="(re)grava os valores de ouro")
    args = ap.parse_args()

    video = caminho_video_referencia()
    if not os.path.exists(video):
        print(f"PULADO: vídeo de referência não encontrado: {video}")
        return 0

    resultado = executar_caso(video)
    if resultado['erros']:
        print("FALHA: o pipeline reportou erros:", *resultado['erros'], sep="\n  ")
        return 1

    if args.gravar:
        gravar_referencia(resultado)
        return 0

    if not os.path.exists(ARQ_REFERENCIA):
        print(f"FALHA: referência inexistente ({ARQ_REFERENCIA}); rode com --gravar.")
        return 1
    with open(ARQ_REFERENCIA, encoding="utf-8") as f:
        referencia = json.load(f)
    falhas = comparar(resumo_numerico(resultado), referencia['resultados'])
    print(f"Tempo total: {resultado['tempos_s']['total']:.1f} s "
          f"(referência: {referencia.get('tempo_total_s', float('nan')):.1f} s)")
    if falhas:
        print("FALHA na regressão:", *falhas, sep="\n  ")
        return 1
    print("OK: resultados idênticos à referência (dentro da tolerância).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
