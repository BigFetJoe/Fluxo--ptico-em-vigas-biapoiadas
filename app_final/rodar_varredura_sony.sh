#!/bin/sh
# Varredura de resolução nos clipes Sony de 06/07 (DM-011). Rodar de dentro de app_final/.
# Zoom: viga no centro do vão, sem acelerômetro em cena. O topo da ROI fica rente à viga (50 %): o
# detector pega a 1ª borda de cima para baixo e, em resolução cheia com ganho alto, o ruído do fundo
# acima da viga passa do limiar. A ROI se estende só para baixo (até 85 %) para que, nos fatores
# grandes, ela não fique com poucas linhas (D-079). Aberto: 50–65 %, na borda
# superior, de logo após o apoio esquerdo até antes da haste vertical do pórtico.
PY=../.venv/Scripts/python.exe
V="../../vídeos experimento 2026-07-06 sony"
FZ="1 2 4 5.2 8 16 24 32 48 64 96"
FA="1 2 4 8 16 24 32"
for c in C1322 C1323 C1324 C1319 C1320 C1321; do
  $PY -X utf8 varredura_resolucao.py "$V/$c.MP4" --corte 5 --roi 50 85 0 100 --escala 53 64 40 60 5.6 --vao 840 --fatores $FZ --paralelo 3 > "frames_saida/log_varredura_$c.txt" 2>&1
  echo "$c pronto"
done
for c in C1315 C1316 C1317; do
  $PY -X utf8 varredura_resolucao.py "$V/$c.MP4" --corte 5 --roi 50 65 16 71 --escala 50 56 34 47 5.6 --vao 840 --fatores $FA --paralelo 3 > "frames_saida/log_varredura_$c.txt" 2>&1
  echo "$c pronto"
done
