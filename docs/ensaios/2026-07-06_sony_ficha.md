# Ensaio de 2026-07-06 — Sony PXW-Z200

Pasta dos vídeos (fora do repo): `vídeos experimento 2026-07-06 sony/` (antes `videos gva pro`).
Inventário completo dos 57 arquivos: [2026-07-06_sony_inventario.csv](2026-07-06_sony_inventario.csv)
(gerado por `app_final/inventario_videos.py`).

Fontes: metadados XML da câmera (`C####M01.XML`) e cartões escritos à mão no início dos clipes
(lidos em 2026-11-28). Lacunas: formulário enviado ao parceiro de pesquisa
(https://claude.ai/artifact/DDFXTE4rPyGZn5CF2C3UAd). **Pendente: respostas.**

## Câmera (dos metadados)

| Campo | Valor |
|---|---|
| Câmera | Sony PXW-Z200, série 5000072 |
| Clipes da viga (C1293–C1330) | 3840 × 2160, **119,88 fps** (captura = formato), AVC H.264 High @L6, 8 bits, rec709 |
| Clipes C1274–C1292 | 1920 × 1080, 59,94 fps, AVC100 4:2:2 10 bits; **vasos de planta, não a viga** (outro experimento?) |
| Relógio da câmera | marcado como UTC−5, mas os horários coincidem com a data de modificação dos arquivos em horário de Brasília: **a hora está certa, só o rótulo de fuso está errado** |
| FPS do contêiner | igual ao fps real (diferente da Basler do dia 2) |
| Obturador, ISO/ganho, íris | lidos **por frame** da trilha "rtmd" do MP4 com ExifTool 13.64 (`inventario_videos.py --exiftool`); ver tabela abaixo |
| Zoom, foco, estabilização | **não constam** nos metadados — formulário |
| Leitura com OpenCV | 22,7 ms/frame (4K) — ~4 min por clipe de 90 s só para decodificar |

## Exposição (metadados por frame, ExifTool)

**A exposição estava em automático.** O fator "iluminação" do ensaio arrastou junto abertura,
ganho e, no zoom com luz alta, o obturador:

| Plano | Luz | Abertura | ISO / ganho | Obturador |
|---|---|---|---|---|
| Aberto | sem | f/2.8 | 1250 / +14 dB | 1/120 fixo |
| Aberto | meia/média | f/4.4–4.8 | 250 / 0 dB | 1/120 fixo |
| Aberto | alta/completa | f/6.8–7.3 | 250 / 0 dB | 1/120 fixo |
| Zoom | sem | f/4.4 | 2000–3200 / **17–21 dB, variando dentro do clipe** | 1/120 |
| Zoom | média | f/6.8 | 250 / 0 dB | **1/120–1/143, variando** |
| Zoom | alta | f/8.0 | 250 / 0 dB | **1/205–1/356, variando** |

Implicações:
- **Fator iluminação confundido** com ruído (ganho), profundidade de campo (abertura) e borrão
  (obturador). Como os valores de cada quadro são conhecidos, podem entrar na análise como
  covariáveis (ex.: modelar o erro em função de ganho e tempo de exposição, não só do "nível
  de luz").
- **Obturador 1/120 s a 119,88 fps (ângulo de 360°):** a exposição ocupa o quadro inteiro. A
  posição medida é a média ao longo da exposição: filtro de média móvel no tempo, com ganho
  |sinc(f·T_exp)| e atraso T_exp/2. A 20 Hz e 1/120 s: amplitude × 0,955 (−4,5 %); a 1/330 s:
  × 0,994. Corrigível no processamento, se o T_exp de cada quadro for usado.
- **Ganho/obturador variando dentro do clipe** tornam o ruído e o borrão não estacionários.

## Cena

Viga de aço biapoiada, vão de 840 mm, seção retangular 24 × 5,6 mm (fonte: qualificação de
mestrado de J. G. C. Monteiro, 2026; **mesma viga**, confirmado pelo usuário em 2026-11-30), sobre dois apoios; shaker Brüel & Kjær
Vibration Exciter Type 4809 sob a viga, ligado por haste; acelerômetro sobre a viga junto ao
shaker; refletor LED à frente; a partir do C1298, um segundo sensor pendurado acima da viga.

## Clipes da viga (dos cartões)

Planejamento fatorial aparente: **excitação** (seno 20 Hz no 1º modo · ruído branco · "pontual")
× **iluminação** (sem · meia/média · alta/completa) × **enquadramento** (aberto · zoom) ×
**posição** ("Pos 8" · "Pos 17" · não indicada).

| Clipe | Plano | Duração | Cartão |
|---|---|---|---|
| C1293–C1299 | aberto | 11–90 s | sem cartão (C1293 sem refletor; C1294–C1297, C1299 com refletor; C1298 aparece o 2º sensor) |
| C1300 | aberto | 91 s | cartão ilegível |
| C1301 / C1302 / C1303 | aberto | ~90 s | 1º modo – seno 20 Hz · sem luz / meia luz / luz completa |
| C1304 / C1305 / C1306 | aberto | ~90 s | Pontual · primeiro modo · sem luz / meia luz / luz alta |
| C1307 / C1308 / C1309 | aberto | 72 / 34 / 69 s | Pos 8 · ruído branco · sem luz · takes 1 / 2 / 3 |
| C1310 / C1311 | aberto | ~70 s | Pos 8 · ruído branco · meia luz / luz alta |
| C1312 / C1313 / C1314 | aberto | ~70 s | Pos 8 · 1º modo – seno "20,?? Hz" · sem luz / média / alta |
| C1315 / C1316 / C1317 | aberto | ~69 s | ruído branco · sem luz / média / alta |
| C1318 | zoom | 3 s | ruído branco · sem luz (interrompido?) |
| C1319 / C1320 / C1321 | zoom | ~19 s | ruído branco · sem luz / média / alta |
| C1322 / C1323 / C1324 | zoom | ~20 s | 1º modo – seno 20 Hz · sem luz / média / alta |
| C1325 / C1326 / C1327 | zoom | ~70 s | Pos 17 · 1º modo – seno 20 Hz · luz 0 / média / alta |
| C1328 / C1329 / C1330 | zoom | ~77 s | Pos 17 · ruído branco · sem luz / média / alta |

## Verificação de frequência (2026-11-28)

C1322 (zoom, seno 20 Hz, sem luz), ROI y 45–65 %, 5 s iniciais descartados (cartão),
fps 119,88 do contêiner: **f = 20,000 Hz** (Δf = 0,064 Hz), EVR 69 %, R² livre 0,94,
amplitude ~13 px. 74 s de processamento, dos quais 37 s decodificando o 4K.

**Comparação com o dia 2 (mesma viga, segundo o usuário):** o caso de referência do dia 2 deu
44,77 Hz supondo 440 fps. Um pico de cintilação no brilho do fundo de `posição 1 (1)` em
0,2754 ciclo/frame só se explica como 120 Hz amostrados a **≈ 435,7 fps** (a 200 fps seriam
55 Hz, sem relação com a rede). Logo: (a) o dia 2 foi de fato em alta velocidade, mas
provavelmente a ~435,7 fps e não 440 (erro sistemático de ~1 % nas frequências); (b) a viga
vibrava a ~44 Hz no dia 2 contra 20 Hz aqui — a excitação foi diferente. **A confirmar com o
parceiro:** frequência do shaker no dia 2 e fps efetivo da Basler.

## Implicações para o processamento (a confirmar com o formulário)

- **Aliasing:** com f₁ ≈ 20 Hz e fs = 119,88 Hz (Nyquist 59,94 Hz), o 1º modo tem 6 amostras
  por ciclo. Numa viga biapoiada, f₂ ≈ 4 f₁ ≈ 80 Hz e f₃ ≈ 9 f₁ ≈ 180 Hz ficam acima do
  Nyquist e aparecem dobrados em ≈ 40 Hz e ≈ 60 Hz. Com **ruído branco** (excita todos os
  modos), esses alias aparecem no espectro; o 1º modo não é afetado, mas picos espúrios
  precisam ser explicados.
- **Obturador de cortina (rolling shutter):** sensores CMOS desta câmera leem as linhas em
  sequência; cada linha da imagem é de um instante ligeiramente diferente. Para uma viga
  horizontal o efeito é pequeno (a borda ocupa poucas linhas), mas deve ser citado.
- **Estabilização eletrônica**, se ligada, inutiliza a medição de deslocamento.
- **Custo:** decodificar 4K domina o tempo de processamento (ver ROADMAP).

## Complementos de 2026-11-30 (usuário e verificação)

- **Centro do vão no centro da imagem** em todos os clipes (aberto e zoom), segundo o usuário:
  x0 = 420 mm − (largura_px / 2) · k, com k (mm/px) de cada enquadramento.
- **"Pos 8" / "Pos 17"**: posição (em cm, segundo o usuário) do **segundo acelerômetro, magnético**, a
  partir da extremidade esquerda no vídeo. Acrescenta massa e altera a frequência; não tem relação
  com o zoom. **Medido na imagem (D-075):** eixos dos apoios em x ≈ 345 e 3480 px no enquadramento
  aberto (k ≈ 0,268 mm/px para 840 mm); acelerômetro de Pos 8 a ~202 mm do apoio **direito** do
  vídeo; o de Pos 17 a ~4 mm à esquerda do meio do vão. Os números batem com **polegadas a partir do
  apoio direito do vídeo** (8 in = 203 mm; 17 in = 432 mm), não com centímetros — **confirmado
  pelo usuário** (2026-11-30). A qualificação, de outra sessão, dá Pos 8 em x = 700 mm.
- **Zoom óptico** (teste de correlação espacial do ruído, D-074): grão do ruído igual nos dois
  enquadramentos (correlação 0,42–0,44 em 1 px, ~0 a partir de 2 px). Razão de escala zoom/aberto
  ≈ 5,1–5,3× pela altura aparente da viga (21,4–21,7 px no aberto; 110–114 px no zoom).
- **Ressalvas da comparação aberto × zoom** (D-072): tomadas diferentes; exposição automática
  diferente (sem luz: aberto f/2.8, ISO 1250, +14 dB; zoom f/4.4, ISO 2500, 19–21 dB; obturador
  1/120 s nos dois); só o trecho comum do vão é comparável.

## Viga com defeito e registros de aquisição (2026-12-01)

- Os clipes desta sessão são da **viga com defeito** (confirmado pelo usuário e pelas datas dos
  arquivos UFF do PULSE: "viga com defeito/4k_120fps" = 06/07; "Viga sem defeito/4k_120fps" = 07/07
  e 09/07). Defeito: entalhe transversal de 2 mm de profundidade, atravessando a largura, na
  **face superior**, perto do apoio direito da imagem: x ≈ 2970 px no quadro aberto (C1315) → ≈ 703 mm do
  apoio esquerdo, 137 mm do direito (foto do usuário + medição no quadro, 2026-12-01). Fora dos campos
  analisados (zoom: 329–511 mm; faixa do aberto: até ~626 mm).
- Registros de força/aceleração e FRFs (UFF) em `dados FRF acelerômetro (drive 2026-12-01)/` na raiz
  do projeto; pareamento registro × clipe em [frf_inventario.csv](frf_inventario.csv)
  (`app_final/inventario_uff.py`). O relógio do PULSE fica ~18 s defasado em relação ao da câmera.
- "Pontual" nos cartões = só a cabeça de impedância no ponto de excitação (sem o acelerômetro
  magnético). Clipes da viga sem registro de aquisição: C1293–C1297, C1307, C1308 e C1318–C1324.
- f₁ pela FRF no ponto de excitação (ruído branco, só cabeça de impedância): 21,94–21,97 Hz
  (C1315–C1317). Viga sem defeito na mesma configuração: 21,48–21,52 Hz (07/07 e 09/07) — 2 % abaixo,
  o contrário do esperado de um dano: algo mudou entre as sessões.

