"""
Benchmark do pipeline: tempo por etapa no caso de referência (o mesmo de regressao.py).

Uso (de dentro de códigos/app_final):
    python -X utf8 benchmark.py                 # 1 execução, imprime a tabela
    python -X utf8 benchmark.py -n 3            # 3 execuções, reporta a mediana
    python -X utf8 benchmark.py -n 3 --registrar  # e acrescenta ao histórico
                                                  # (benchmarks/historico.csv)

O histórico guarda commit, data, máquina e tempos, para documentar o ganho de cada
otimização (e, no artigo, o custo computacional).
"""
import os
import sys
import csv
import argparse
import platform
import datetime
import statistics

PASTA_APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PASTA_APP)

import regressao as rg

ARQ_HISTORICO = os.path.join(PASTA_APP, "..", "benchmarks", "historico.csv")

ETAPAS = ['leitura_video', 'deteccao_borda', 'acumulo_serie', 'jpg_visualizacao',
          'csv_longo', 'csv_matriz', 'serie_dataframe', 'frame_maior_deflexao',
          'grafico_integridade', 'fft', 'forma_modal', 'calibracao_escala']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-n", type=int, default=1, help="número de execuções (usa a mediana)")
    ap.add_argument("--registrar", action="store_true", help="acrescenta ao histórico CSV")
    ap.add_argument("--nota", default="", help="comentário para o histórico (ex.: 'detector vetorizado')")
    args = ap.parse_args()

    video = rg.caminho_video_referencia()
    if not os.path.exists(video):
        print(f"Vídeo de referência não encontrado: {video}")
        return 1

    execucoes = []
    for i in range(args.n):
        print(f"Execução {i + 1}/{args.n}...", flush=True)
        r = rg.executar_caso(video)
        if r['erros']:
            print("O pipeline reportou erros:", *r['erros'], sep="\n  ")
            return 1
        execucoes.append(r['tempos_s'])

    mediana = {k: statistics.median(t.get(k, 0.0) for t in execucoes) for k in ETAPAS + ['total']}
    soma_etapas = sum(mediana[k] for k in ETAPAS)
    outros = max(mediana['total'] - soma_etapas, 0.0)

    print(f"\nCaso: {rg.CASO_REFERENCIA['video_relativo']}  |  execuções: {args.n} (mediana)")
    print(f"{'Etapa':24s} {'Tempo (s)':>10s} {'%':>6s}")
    for k in sorted(ETAPAS, key=lambda k: -mediana[k]):
        print(f"{k:24s} {mediana[k]:10.2f} {100 * mediana[k] / mediana['total']:6.1f}")
    print(f"{'(outros)':24s} {outros:10.2f} {100 * outros / mediana['total']:6.1f}")
    print(f"{'TOTAL':24s} {mediana['total']:10.2f}")

    if args.registrar:
        os.makedirs(os.path.dirname(ARQ_HISTORICO), exist_ok=True)
        novo = not os.path.exists(ARQ_HISTORICO)
        with open(ARQ_HISTORICO, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=';')
            if novo:
                w.writerow(['data', 'commit', 'maquina', 'python', 'n_execucoes', 'total_s'] + ETAPAS + ['nota'])
            w.writerow([datetime.datetime.now().isoformat(timespec='seconds'), rg._hash_git(),
                        platform.node(), platform.python_version(), args.n,
                        f"{mediana['total']:.3f}".replace('.', ',')]
                       + [f"{mediana[k]:.3f}".replace('.', ',') for k in ETAPAS] + [args.nota])
        print(f"\nRegistrado em {os.path.abspath(ARQ_HISTORICO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
