"""
Inventário dos arquivos UFF do sistema de aquisição (PULSE): tipo de registro (sinal no tempo,
FRF H1 etc.), data/hora, número de pontos e passo, e o clipe de vídeo mais próximo no tempo
(pelo inventário dos vídeos Sony). Saída: CSV (sep ';', decimal ',').

Uso (de dentro de app_final/):
    ..\\.venv\\Scripts\\python -X utf8 inventario_uff.py PASTA_UFF INVENTARIO_VIDEOS.csv SAIDA.csv
"""
import os
import re
import sys
from datetime import datetime

import pandas as pd


def cabecalhos_58(caminho):
    """Lê os cabeçalhos de todos os registros do tipo 58 (função) de um arquivo UFF ASCII."""
    linhas = open(caminho, encoding='latin-1', errors='replace').read().splitlines()
    out = []
    i = 0
    while i < len(linhas) - 1:
        if linhas[i].strip() == '-1' and linhas[i + 1].strip() == '58':
            h = linhas[i + 2:i + 13]
            data = None
            m = re.search(r'(\d{2}-[A-Z]{3}-\d{2} \d{2}:\d{2}:\d{2})', h[2])
            if m:
                data = datetime.strptime(m.group(1).title(), '%d-%b-%y %H:%M:%S')
            tipo_fn = int(h[5].split()[0])  # 1 = tempo, 4 = FRF, 3 = coerência... (registro 6)
            r7 = h[6].split()
            out.append({'descricao': h[0].strip(), 'origem': h[1].strip(), 'data_hora': data,
                        'tipo_funcao': tipo_fn, 'n_pontos': int(r7[1]),
                        'x0': float(r7[3].replace('D', 'E')), 'dx': float(r7[4].replace('D', 'E')),
                        'resposta_no': h[5].split()[5] if len(h[5].split()) > 5 else ''})
            i += 13
        else:
            i += 1
    return out


def main(pasta, inv_videos, saida):
    vid = pd.read_csv(inv_videos, sep=';', decimal=',')
    vid['inicio'] = pd.to_datetime(vid['xml_data_gravacao'].str.slice(0, 19), errors='coerce')
    vid['fim'] = vid['inicio'] + pd.to_timedelta(vid['xml_duracao_s'], unit='s')
    regs = []
    for raiz, _, arqs in os.walk(pasta):
        for a in arqs:
            if not a.lower().endswith(('.uff', '.u', '.8')):
                continue
            p = os.path.join(raiz, a)
            rel = os.path.relpath(p, pasta)
            for j, h in enumerate(cabecalhos_58(p)):
                h.update(arquivo=rel, registro=j)
                regs.append(h)
    t = pd.DataFrame(regs)
    # clipe de vídeo que estava gravando na hora do registro (ou o mais próximo)
    def clipe(dt):
        if pd.isna(dt) or vid['inicio'].isna().all():
            return '', None
        dentro = vid[(vid['inicio'] <= dt) & (vid['fim'] >= dt)]
        if len(dentro):
            return dentro.iloc[0]['arquivo'], 0.0
        d = (vid['inicio'] - dt).abs()
        k = d.idxmin()
        seg = float(d[k].total_seconds())
        # relógios da câmera e do PULSE diferem ~18 s; além de 2 min, não há vídeo correspondente
        return (vid.loc[k, 'arquivo'], seg) if seg <= 120 else ('', None)
    t[['clipe', 'distancia_s']] = t['data_hora'].apply(lambda d: pd.Series(clipe(d)))
    t.to_csv(saida, sep=';', decimal=',', index=False)
    print(t.groupby([t['data_hora'].dt.date, 'tipo_funcao', 'descricao']).size().to_string())


if __name__ == '__main__':
    main(*sys.argv[1:4])
