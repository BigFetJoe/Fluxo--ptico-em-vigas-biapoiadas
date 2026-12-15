# 5. Resultados

## 5.1 Verificação com dados sintéticos

**Detector de borda.** Imagens de uma borda horizontal ideal (sem ruído nem borrão), com a
transição em posição sub-pixel conhecida *y_b* ∈ [25,0; 26,0] px em passos de 0,1 px e
contraste de 150 níveis de cinza, foram processadas com o detector da Seção 3.2. O erro
máximo foi inferior a **0,003 px** (passos de 0,05 px; o resíduo vem da quantização da imagem
em 8 bits), e a posição estimada cresceu monotonicamente com a posição real. Com ruído
gaussiano de desvio 5 níveis, o erro médio foi de 0,019 px. (Fonte: `tests/test_detector.py`.)

**Borda borrada e quantização.** Com borrão óptico gaussiano de desvio *σ* = 1, 2 e 3 px
(simulado em resolução 8 vezes maior e reduzido por média de área), o erro máximo do detector
foi de 0,027, 0,028 e 0,077 px. Na versão anterior do detector, que suavizava a imagem em 8 bits
(o filtro devolvia valores arredondados), os erros eram de 0,040, 0,100 e 0,250 px: o
arredondamento cria patamares no perfil de |*G_y*| que crescem com a largura da borda em
pixels. Como essa largura muda com a resolução, o artefato contaminaria a análise de
sensibilidade à resolução; a suavização passou a ser feita em ponto flutuante (DM-010).
[PENDENTE: incluir figura do perfil de |*G_y*| com e sem arredondamento.]

**Estimação de frequência.** Para senoides com frequência entre dois bins (fração de 0 a 0,9
de Δ*f*, *f_s* = 440 Hz, *T* = 1863), a estimativa pelo pico do bin errou até 0,5 Δ*f*; a
interpolação parabólica sem janela, até 0,17 Δ*f*; e o método adotado (Hann + parábola no log
da magnitude), no máximo **0,016 Δ*f***. A remoção de tendência linear manteve a estimativa
dentro de 0,05 Δ*f* com uma deriva de 5 mm/s sobreposta a uma vibração de 0,2 mm de amplitude.
(Fonte: `tests/test_rigor_fase1.py`.)

**Amplitude da forma modal.** Num sinal com 45,45 ciclos (número não inteiro), o método
anterior (máximo de uma amostra) superestimou a amplitude em 0,6 %; o método adotado (Seção 3.5)
errou menos de 0,5 %. Num registro sintético em que só 40 % do tempo tinha vibração, o erro foi
inferior a 3 %. No ensaio de referência (Seção 5.2), o valor eficaz do registro inteiro daria
55 % da amplitude do trecho forçado, por causa dos trechos em repouso.

**Detector de Canny.** Na mesma borda sintética, o modo "Canny + parábola" (limiares 50/150)
errou no máximo 0,003 px, como o Sobel; o "Canny puro", até 0,5 px, como esperado de uma
posição inteira. (Fonte: `tests/test_canny.py`.)

## 5.2 Ensaio de referência (câmera industrial) — material de apoio, fora do artigo do congresso

| Grandeza | Valor |
|---|---|
| Quadros processados × colunas | 1863 × 336 |
| Frequência (método adotado) | 44,768 Hz (supondo *f_q* = 440 Hz) |
| Frequência (pico do bin, método anterior) | 44,874 Hz |
| Resolução espectral Δ*f* | 0,236 Hz |
| EVR do 1º componente | 99,96 % |
| *R²* do ajuste livre | 0,9999 |
| Amplitude máxima da forma | 7,49 px |
| Cintilação a 120 Hz | não detectada (SNR 0 dB) |

A diferença entre os dois métodos de frequência (0,106 Hz = 0,45 Δ*f*) é consistente com uma
frequência real entre dois bins. [PENDENTE: com taxa efetiva de 435,7 quadros/s, todas as
frequências deste ensaio seriam 1 % menores; confirmar.] [PENDENTE: comparação com o
acelerômetro; escala em mm.]

**Comparação de detectores no ensaio de referência** (passo 2 px; Canny com limiares 50/150):

| Detector | *f* (Hz) | EVR (%) | *R²* livre | Amplitude máx. (px) |
|---|---|---|---|---|
| Sobel + parábola | 44,7680 | 99,96 | 0,99988 | 7,494 |
| Canny + parábola | 44,7678 | 99,52 | 0,99987 | 7,494 |
| Canny puro | 44,7676 | 98,24 | 0,99955 | 7,463 |

A frequência é insensível ao detector (diferença inferior a 0,001 Hz), enquanto o EVR cai
sem refinamento sub-pixel: a quantização em pixels inteiros age como ruído não correlacionado
entre colunas, que a SVD separa do primeiro componente. [PENDENTE: varredura dos limiares.]

## 5.3 Primeiro clipe da câmera 4K

Clipe C1322 (enquadramento aproximado, excitação senoidal em 20 Hz, sem iluminação adicional;
5 s iniciais descartados): **f = 20,000 Hz** (Δ*f* = 0,064 Hz), coincidente com a da excitação.
Com a ROI de 50 a 62 % da altura e o detector em ponto flutuante (DM-010), o EVR foi de 90,6 % e
a amplitude máxima da forma de 10,0 px (0,48 mm); na primeira análise (ROI de 45 a 65 %,
suavização em 8 bits), o EVR havia sido de 69 %. O EVR menor que no ensaio de referência vem
do ruído do sensor (ganho de 19–21 dB): ver Seção 5.5.3.

Pela integração temporal (Seção 2.6), a amplitude medida com exposição de 1/120 s a 20 Hz é
atenuada pelo fator sinc(20/120) = 0,955 (−4,5 %); com 1/330 s, 0,994.

## 5.4 Custo computacional

No ensaio de referência (1863 quadros de 672×512 px, processador [PENDENTE: registrar CPU]),
o tempo total caiu de 15,2 s para **2,8 s** após a vetorização da detecção e a reorganização
da série temporal, com resultados idênticos (teste de equivalência e regressão). Para os
clipes 4K, a decodificação do vídeo domina: 22,7 ms por quadro, isto é, cerca de 37 s dos 74 s
do clipe C1322. (Fonte: `benchmarks/historico.csv`.)

## 5.5 Sensibilidade à resolução espacial

### 5.5.1 Desenho

Seis clipes do enquadramento aproximado (zoom óptico; centro do vão no centro da imagem; sem
acelerômetro em cena) foram processados com fatores de redução *r* ∈ {1; 2; 4; 5,2; 8; 16; 24;
32; 48; 64; 96} (Seção 3.8; exemplo na Fig. 1): C1322, C1323 e C1324 com excitação senoidal em
20 Hz e C1319, C1320 e C1321 com ruído branco, cada trio sem luz, com luz média e com luz alta.
Os três clipes do enquadramento aberto com ruído branco (C1315, C1316, C1317) foram processados
com *r* de 1 a 32 e servem à validação física (5.5.5). Em todos: 5 s iniciais descartados
(cartão), detector Sobel + parábola com passo de 2 px, escala calibrada pela altura de 5,6 mm
da viga (0,0476 mm/px no aproximado, 0,256 mm/px no aberto), 1561 a 1861 quadros no aproximado
(13,0 a 15,5 s; Δ*f* = 0,064–0,077 Hz). A ROI começa rente à borda superior da viga (50 % da
altura da imagem) e se estende só para baixo (até 85 % no aproximado e 65 % no aberto), para que
nos fatores grandes ela não fique com poucas linhas sem incluir mais fundo acima da viga
(ver 5.5.4).

A referência de cada clipe é o próprio clipe em *r* = 1. As métricas de forma usam a forma
**não suavizada** — o primeiro componente da decomposição, sem Savitzky-Golay —, comparada nas
mesmas posições físicas: diferença RMS e diferença máxima em relação a *r* = 1, divididas pelo
pico da forma em *r* = 1; ruído da forma, estimado pela diferença entre as formas das duas
metades do registro; resíduo por coluna (RMS temporal do que sobra após o primeiro componente);
e ruído de curvatura (segunda diferença da forma, entre metades do registro), relativo à
curvatura de pico do primeiro modo, *A*(π/*L*)². (Fonte: `app_final/varredura_resolucao.py`,
`app_final/rodar_varredura_sony.sh`; tabelas e formas em
`docs/artigo/dados/varredura_resolucao/`; figuras por `app_final/figuras_artigo.py`.)

### 5.5.2 Frequência e forma

| Clipe | Excitação | Luz | *f* em *r* = 1 (Hz) | Maior *r* com diferença da forma ≤ 5 % (amplitude na imagem) | ≤ 10 % | Diferença em *r* = 32 / 48 |
|---|---|---|---|---|---|---|
| C1322 | seno 20 Hz | sem | 20,000 | 24 (0,42 px) | 24 | 11 % / 44 % |
| C1323 | seno 20 Hz | média | 20,000 | 16 (0,63 px) | 24 | 20 % / 51 % |
| C1324 | seno 20 Hz | alta | 20,001 | 24 (0,46 px) | 24 | 17 % / 49 % |
| C1319 | ruído branco | sem | 21,744 | 16 (0,35 px) | 24 | 12 % / 40 % |
| C1321 | ruído branco | alta | 21,616 | 16 (0,46 px) | 24 | 24 % / 55 % |

Critério: diferença RMS da forma em relação a *r* = 1, em % do pico, e |Δ*f*| < Δ*f*, válidos em
todos os fatores até o indicado. Em *r* = 1 a amplitude da forma é de 10,0–10,6 px (0,48–0,51 mm)
nos clipes senoidais e de 5,8 e 7,5 px (0,28 e 0,36 mm) nos de ruído.

A frequência praticamente não mudou com a resolução: até *r* = 48 (80 × 16 px na ROI), a
diferença em relação a *r* = 1 foi de no máximo 0,008 Δ*f* (menos de 0,001 Hz), e até *r* = 96
(40 × 8 px), de no máximo 0,074 Δ*f* (Fig. 2a). A forma se manteve
dentro de 5 % do pico até *r* = 16 em todos os clipes — quando a vibração ocupa 0,35 a 0,63 px
da imagem analisada — e dentro de 10 % até *r* = 24 (0,24 a 0,46 px); a partir daí a diferença
cresce rapidamente: 11 a 24 % em *r* = 32 e 40 a 55 % em *r* = 48 (Figs. 2b e 3). A diferença em
*r* = 2 a 16 (0,4 a 5 %) inclui o ruído da própria referência: em *r* = 1 o ruído da forma entre
metades do registro foi de 0,2 a 2,8 % do pico. Como o passo entre colunas é fixo em pixels, o
número de colunas também cai com *r* (1920 em *r* = 1, 60 em *r* = 32): parte da piora pode vir de
haver menos colunas, e não da precisão da borda; os dois efeitos não foram separados aqui.

**O MAC não detecta essas diferenças.** Nos mesmos dados, o MAC em relação a *r* = 1 foi de 0,984
a 0,996 em *r* = 32, com diferenças RMS de 11 a 24 % do pico, e de 0,92 a 0,98 em *r* = 48, com
diferenças de 40 a 55 % (Fig. 4): pelo critério usual (MAC > 0,9), todas essas formas seriam
consideradas concordantes. Na primeira análise deste estudo, que
usava o MAC e a forma suavizada por Savitzky-Golay (janela fixa de 51 colunas, que equivale a
4,9 mm em *r* = 1 e a 155 mm em *r* = 32), a faixa válida parecia ir até *r* = 32; com métricas sem
suavização, ela vai até *r* = 16–24.

**A curvatura não é mensurável neste trecho.** O ruído de curvatura foi maior que a curvatura de
pico do modo em todos os fatores e clipes — de 9 mil a 480 mil vezes em *r* = 1 a 1,3–32 vezes em
*r* = 96 (Fig. 6). Ele diminui com *r* porque o espaçamento entre colunas cresce, e a segunda
diferença amplifica menos o ruído; mas a curvatura do primeiro modo nos 183 mm centrais é
pequena (≈ 7 × 10⁻⁶ mm⁻¹ para 0,5 mm de amplitude). Com estes dados, portanto, não se pode
afirmar nada sobre a detecção de dano pela curvatura.

### 5.5.3 Iluminação

Na resolução cheia, a falta de luz reduziu o EVR para 90,6 % (seno) e 61,9 % (ruído), contra
99,7 e 98,9 % com luz alta, e aumentou o resíduo por coluna de 0,010–0,020 mm para
0,062–0,087 mm (Fig. 5). Os clipes sem luz foram gravados com ganho de 19 a 21 dB pela exposição
automática (Seção 4.3), o que amplifica o ruído do sensor cerca de 9 a 11 vezes; esse ruído faz a
borda detectada tremer de forma independente em cada coluna e quadro, e isso não entra no
primeiro componente. Com *r* = 2, o EVR desses clipes subiu para 98,8 e 98,9 % e o resíduo
caiu para 0,011–0,023 mm: a média de 2 × 2 pixels remove a maior parte do ruído do sensor. A
frequência e a forma não dependeram da iluminação dentro da faixa válida. Como a exposição era
automática, o efeito atribuído à luz é o do ganho que a câmera aplicou para compensá-la.

### 5.5.4 Casos anômalos e cuidados

**Deriva lenta.** No clipe C1320 (ruído, luz média), em todos os fatores, e no clipe aberto C1315
(ruído, sem luz), em resolução cheia, o primeiro componente da decomposição é uma deriva lenta
(pico em 0,03–0,05 Hz, abaixo do primeiro bin), e não o modo: o pipeline remove só a tendência
linear. C1320 foi excluído das tabelas; na validação física (5.5.5) os dois enquadramentos são
filtrados igualmente. [PENDENTE: origem da deriva — movimento da câmera, ajuste automático de
exposição ou do excitador.]

**Falsas bordas com ganho alto.** O detector toma, em cada coluna, o primeiro máximo do gradiente
acima do limiar, de cima para baixo. Em resolução cheia, com ganho de 19–21 dB, o ruído do fundo
passa desse limiar: estendendo a ROI 15 pontos percentuais para cima da viga, o EVR de C1322 em
*r* = 1 caiu de 90,6 % para 18 %. Por isso a ROI começa rente à viga. Parte da diferença entre
*r* = 1 e *r* = 2 nos clipes sem luz pode vir de detecções espúrias na própria referência.

**Repetibilidade.** As frequências com ruído branco em C1319 e C1321, 21,744 e 21,616 Hz,
diferem em 0,6 % (cerca de 1,7 Δ*f*) entre tomadas da mesma montagem; a frequência é estável
dentro de cada tomada, mas não é idêntica entre tomadas.

### 5.5.5 Validação física: redução digital × enquadramento aberto

O enquadramento aproximado reduzido por *r* = 5,2 tem a mesma escala do aberto (0,248 contra
0,256 mm/px). Para comparar os dois pela vibração, e não pela deriva, ambos foram filtrados por um
passa-banda de 5 a 50 Hz (Butterworth de ordem 4, fase zero) antes da decomposição; os demais
passos são os do pipeline (`app_final/validacao_fisica.py`; tabela em
`docs/artigo/dados/validacao_fisica.csv`).

| Iluminação | Caso | *f* (Hz) | SNR do pico (dB) | EVR filtrado (%) | Resíduo por coluna (mm) |
|---|---|---|---|---|---|
| sem luz | aberto, *r* = 1 (C1315) | 21,66 | 27,0 | 14,7 | 0,029 |
| sem luz | aproximado, *r* = 5,2 (C1319) | 21,78 | 36,9 | 98,9 | 0,0078 |
| luz média | aberto, *r* = 1 (C1316) | 7,73 (modo não identificado) | 8,5 | 2,8 | 0,025 |
| luz média | aproximado, *r* = 5,2 (C1320) | 21,54 | 34,4 | 99,4 | 0,0027 |
| luz alta | aberto, *r* = 1 (C1317) | 8,08 (modo não identificado) | 10,5 | 5,1 | 0,075 |
| luz alta | aproximado, *r* = 5,2 (C1321) | 21,54 | 35,5 | 99,0 | 0,0085 |

SNR do pico: razão entre a densidade espectral do 1º componente no pico e a sua mediana na banda
de 5 a 50 Hz. Os valores do aproximado em *r* = 1 são praticamente iguais aos de *r* = 5,2 após a
filtragem (frequência idêntica; SNR 34,6–37,1 dB).

Na mesma escala, a redução digital previu uma medição limpa — o modo identificado nos três
clipes aproximados reduzidos, com SNR de 34 a 37 dB e EVR de 99 % — que o enquadramento aberto
real não reproduziu: sem luz, o aberto identificou o mesmo modo (21,66 contra 21,78 Hz, diferença
compatível com a variação entre tomadas), mas com SNR 10 dB menor; com luz média e alta, não o
identificou (pico em 7,7 e 8,1 Hz, SNR de 8 a 10 dB). O resíduo por coluna do aberto foi de 3,8 a
9,4 vezes maior que o do aproximado reduzido. Sem o filtro, o pipeline também não identificou o
modo em nenhum dos três clipes abertos em resolução cheia (EVR de 6 a 34 %, primeiro componente
em 0,05–0,17 Hz). Reduzindo mais o próprio clipe aberto, o modo apareceu em C1317 a partir de
*r* = 8 (21,62 Hz, EVR de 57 a 94 %), mas não em C1315 nem em C1316: em vídeo real ruidoso, a média
de pixels pode ajudar, ao custo de resolução espacial. A redução por média de área remove ruído que uma câmera de fato com menos pixels por milímetro
não remove, e é, portanto, otimista: os fatores válidos de 5.5.2 superestimam a redução tolerável
para uma câmera real. As ressalvas são as de uma comparação entre tomadas: a amplitude de vibração
pode ter diferido entre elas (sem luz, 0,023 mm RMS no aberto contra 0,106 mm no aproximado, no
trecho comum) e a exposição automática também (Seção 4.3); por isso a comparação principal é a do
resíduo por coluna em mm, que não depende da amplitude do modo. O MAC entre as formas dos dois
enquadramentos no trecho comum (Fig. 7) foi de 0,997 sem luz, 0,49 com luz média e 0,98 com luz
alta — neste último caso, mesmo sem o modo ter sido identificado no aberto. Nos clipes abertos com
luz média e alta, o primeiro componente filtrado concentra-se perto do apoio esquerdo
(*x* ≈ 110–160 mm; Fig. 7), o que indica detecções espúrias junto ao apoio, e não vibração da
viga; sem luz, a forma do aberto cresce do apoio para o meio do vão como o primeiro modo
(mediana de 0,0085 mm entre *x* = 85 e 115 mm contra 0,0236 mm entre 400 e 440 mm: razão 0,36).
[PENDENTE: comparação teórica a refazer com o vão de 760 mm (D-125). As posições *x* acima vêm de
x0 calculado com o centro do vão em 420 mm (vão antigo de 840 mm); com 760 mm elas mudam ~40 mm e a
razão teórica deixa de ser sen(π·100/840) = 0,37.]

[Limiares do detector, tipo de detector e taxa de amostragem: fora deste artigo.]

### 5.5.6 Frequência do vídeo × FRF

Nas tomadas abertas com ruído branco (C1315–C1317), a FRF no ponto de excitação deu
*f₁* = 21,944, 21,972 e 21,952 Hz (pico interpolado; linhas de 0,125 Hz). Os clipes aproximados
com a mesma configuração, gravados 10 a 20 minutos depois e sem registro de aquisição, deram pelo
vídeo 21,744 Hz (C1319) e 21,616 Hz (C1321), e o aberto C1315, filtrado, 21,658 Hz na mesma
tomada da FRF: o vídeo ficou de 0,9 a 1,6 % abaixo da FRF, enquanto a resolução espectral do vídeo
é de 0,3 a 0,4 % (0,074 Hz) e a da FRF, de 0,6 %. O clipe senoidal C1322 deu 20,000 Hz para um
sinal de excitação de 20 Hz, o que confirma a base de tempo do vídeo; a diferença em relação à FRF
é, portanto, do estimador ou da tomada, não da taxa de quadros. Uma causa plausível, não
verificada, é a queda da força de excitação perto da ressonância, que desloca o pico da resposta
(vídeo) em relação ao da FRF. (Fonte: `docs/ensaios/frf_inventario.csv`; FRFs em
`dados FRF acelerômetro (drive 2026-12-01)/`, fora do repositório.)

A excitação senoidal "no primeiro modo" (20 Hz) ficou cerca de 2 Hz abaixo da ressonância da
montagem; nesses clipes, o pico do vídeo é a frequência de excitação, não a natural.

