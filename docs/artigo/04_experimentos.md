# 4. Ensaios

## 4.1 Viga e excitação

Viga de aço biapoiada **com defeito** — entalhe transversal de 2 mm de profundidade na face
superior, atravessando a largura, em *x* ≈ 703 mm (137 mm do apoio direito), fora dos campos analisados —, com vão
de 840 mm entre os eixos dos apoios e seção retangular de 24 mm × 5,6 mm (5,6 mm na vertical, a altura vista pela câmera), excitada por um excitador
eletrodinâmico (Brüel & Kjær Type 4809) ligado à viga por uma haste, com sinal senoidal em
20 Hz ou ruído branco. Em parte dos clipes, um acelerômetro magnético foi fixado sob a viga a
8 ou 17 polegadas do apoio direito da imagem ("Pos 8", "Pos 17"); ele acrescenta massa e altera
a frequência, por isso as condições com e sem esse acelerômetro não são tratadas como
repetições. Os clipes analisados neste trabalho não têm acelerômetro em cena.
Força e aceleração foram adquiridas por um sistema Brüel & Kjær PULSE (cabeça de impedância no
ponto de excitação; acelerômetro magnético nas posições 8 e 17), simultaneamente ao vídeo, a
2048 amostras/s (registros de 8 s) e com FRF H1 de 0 a 800 Hz em linhas de 0,125 Hz, exportados em
formato UFF. Cada registro foi associado ao clipe de vídeo pelo horário: o relógio do sistema de
aquisição está cerca de 18 s defasado em relação ao da câmera, de forma constante
(`app_final/inventario_uff.py`; `docs/ensaios/frf_inventario.csv`). Os clipes aproximados
analisados aqui (C1319–C1324) não têm registro de aquisição correspondente; os abertos C1315–C1317
têm FRF no ponto de excitação na mesma tomada.

## 4.2 Ensaio com câmera industrial (dia 2) — material de apoio, fora do artigo do congresso

Câmera Basler acA640-750uc, resolução 672×512 px, taxa nominal de 440 quadros/s, exposição de
1876 µs. Seis posições de câmera: três distâncias à viga (155, 215 e 290 cm) × dois
enquadramentos (região do excitador e centro do vão), duas tomadas cada. Os arquivos MP4
declaram 200 quadros/s, diferente da taxa de captura. Um pico de cintilação a 0,2754 ciclo por
quadro no brilho do fundo de um dos vídeos só é compatível com 120 Hz amostrados a cerca de
435,7 quadros/s, o que sugere taxa efetiva ligeiramente inferior à nominal.
[PENDENTE: confirmar a taxa efetiva e a frequência de excitação deste ensaio.]

O registro de referência (`pos 5 (1)`, 1863 quadros) contém quatro trechos: repouso
(0–1,4 s), vibração forçada (1,4–2,8 s), vibração livre (2,8–3,5 s) e repouso (3,5–4,2 s).

## 4.3 Ensaio com câmera de vídeo 4K (06/07/2026)

Câmera Sony PXW-Z200, 3840×2160 px a 119,88 quadros/s, H.264 (AVC, 8 bits, 200 Mbit/s), em
tripé. Os clipes seguem um planejamento fatorial, registrado em cartões filmados no início de
cada clipe:

| Fator | Níveis |
|---|---|
| Excitação | senoidal em 20 Hz; ruído branco; "pontual" (não usada aqui) |
| Iluminação (refletor LED) | sem; média; alta |
| Enquadramento | aberto (vão inteiro); aproximado (zoom) |
| Acelerômetro magnético | "Pos 8" e "Pos 17" (polegadas a partir do apoio direito da imagem); ausente |

Foram registrados 38 clipes de 3 a 93 s (lista em `docs/ensaios/2026-07-06_sony_ficha.md`).

**Exposição automática.** Os metadados por quadro (lidos com ExifTool) mostram que abertura,
ganho e, em parte dos clipes, o tempo de exposição foram ajustados automaticamente pela
câmera conforme a iluminação: no enquadramento aberto, f/2,8 com ganho de 14 dB sem luz e
f/4,4–7,3 com ganho nulo com luz; no aproximado, ganho variando entre 17 e 21 dB durante os
clipes sem luz e exposição variando entre 1/205 e 1/356 s durante os clipes com luz alta; nos
demais, exposição de 1/120 s, igual ao período de quadro. [PENDENTE: estabilização de imagem,
foco e distância focal — formulário enviado ao responsável pela filmagem.]

**Enquadramentos.** O enquadramento aberto mostra quase o vão inteiro (escala de 0,256 mm/px
pela altura da viga); o aproximado, obtido por zoom óptico com a câmera no mesmo lugar, mostra
cerca de 183 mm em torno do meio do vão (0,0476 mm/px), isto é, cerca de 5,4 vezes mais pixels por
milímetro pelas escalas calibradas (5,1 a 5,3 vezes pela altura aparente da viga). Que o zoom é óptico, e não digital, foi verificado pela correlação espacial do ruído
temporal num fundo estático: 0,42–0,44 a 1 px e nula a partir de 2 px nos dois enquadramentos,
enquanto uma ampliação digital de 5 vezes estenderia a correlação a cerca de 5 px (D-074). Em
todos os clipes, o meio do vão está no centro horizontal da imagem.

**Clipes analisados.** Aproximado: C1322, C1323 e C1324 (seno 20 Hz) e C1319, C1320 e C1321
(ruído branco), sem luz, com luz média e com luz alta. Aberto: C1315, C1316 e C1317 (ruído
branco, mesmas três iluminações), que formam com C1319–C1321 os pares da validação física.
Clipes com acelerômetro e cabo sobre a viga no meio do vão (C1301–C1303) foram excluídos.

