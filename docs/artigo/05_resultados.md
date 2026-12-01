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

## 5.2 Ensaio de referência (câmera industrial)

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

> **[EM REVISÃO — 2026-11-30]** Os números desta seção vêm da 1ª varredura, cujas métricas de
> forma usavam a forma suavizada por Savitzky-Golay (janela fixa de 51 colunas, que cresce de
> 4,9 mm em *r* = 1 para 155 mm em *r* = 32) e o MAC, pouco sensível a diferenças locais. Com a
> forma não suavizada, a diferença RMS em relação a *r* = 1 ficou abaixo de 5,3 % do pico até
> *r* = 16, mas chegou a 14–33 % em *r* = 32: a faixa válida é menor que a indicada abaixo. A
> varredura está sendo refeita com métricas sem suavização e ROI estendida para baixo (D-079).

### 5.5.1 Desenho

Seis clipes do enquadramento aproximado (zoom óptico, centro do vão no centro da imagem, sem
acelerômetro em cena) foram processados com fatores de redução *r* ∈ {1; 2; 4; 5,2; 8; 16; 24;
32; 48; 64; 96} (Seção 3.8): três com excitação senoidal em 20 Hz (C1322, C1323, C1324: sem luz,
luz média, luz alta) e três com ruído branco (C1319, C1320, C1321, idem). Em todos: 5 s iniciais
descartados (cartão), ROI de 50 a 62 % da altura na largura toda (3840 × 259 px em *r* = 1),
detector Sobel + parábola com passo de 2 px, escala calibrada pela altura de 5,6 mm da viga
(0,0476 mm/px; o campo cobre de *x* ≈ 329 a 511 mm do vão de 840 mm), 1561 a 1861 quadros
(13 a 15,5 s; Δ*f* = 0,064–0,077 Hz). A referência de cada clipe é o próprio clipe em *r* = 1:
erro de frequência relativo, MAC entre as formas nas mesmas posições físicas (MAC_r1) e
variação da amplitude em mm. O fator 5,2 corresponde à razão de escala entre os enquadramentos
aproximado e aberto (Seção 4.3). (Fonte: `app_final/varredura_resolucao.py`,
`app_final/rodar_varredura_sony.sh`; tabelas em `docs/artigo/dados/varredura_resolucao/`.)

### 5.5.2 Faixa em que a medição se mantém

| Clipe | Excitação | Luz | *f* em *r* = 1 (Hz) | EVR em *r* = 1 / 2 (%) | Maior *r* válido¹ | Amplitude nesse *r* (px)² |
|---|---|---|---|---|---|---|
| C1322 | seno 20 Hz | sem | 20,000 | 90,6 / 98,8 | 48 | 0,12 |
| C1323 | seno 20 Hz | média | 20,000 | 96,9 / 99,8 | 32 | 0,30 |
| C1324 | seno 20 Hz | alta | 20,001 | 99,7 / 99,9 | 32 | 0,31 |
| C1319 | ruído branco | sem | 21,744 | 61,9 / 98,9 | 48 | 0,06 |
| C1321 | ruído branco | alta | 21,616 | 98,9 / 98,9 | 32 | 0,19 |
| C1320 | ruído branco | média | — (ver 5.5.4) | 99,9 / 99,9 | — | — |

¹ Maior fator com |Δ*f*| < Δ*f* e MAC_r1 ≥ 0,98 em relação a *r* = 1.
² Amplitude máxima da forma modal em pixels da imagem reduzida; em *r* = 1 ela é de 10,0–10,6 px
(0,48–0,51 mm) nos clipes senoidais e de 5,8 e 7,5 px (0,28 e 0,36 mm) nos de ruído.

Até *r* = 32 — imagem de 120 × 8 px na ROI, 60 colunas, cerca de 1,5 mm por pixel — a
frequência variou no máximo 0,008 Δ*f* (menos de 0,001 Hz) e o MAC_r1 ficou acima de 0,985 em
todos os clipes válidos. A amplitude em mm variou no máximo 5 % até *r* = 24; em *r* = 32, de
−3 a −20 %. Em *r* = 32 a vibração ocupa apenas 0,16 a 0,31 px da imagem analisada, isto é,
algumas vezes a precisão do detector numa borda borrada (0,03–0,08 px, Seção 5.1): a
estimativa sobrevive porque a decomposição em valores singulares combina dezenas de colunas e
milhares de quadros. Nenhuma tendência sistemática da frequência com *r* foi observada.

A partir de *r* = 48 os resultados se degradam de forma abrupta: em C1323, C1324 e C1321 o MAC_r1
cai para 0,11–0,12 e a amplitude cresce artificialmente (de 7 a 12 vezes), sinal de saltos da
borda entre linhas; em *r* = 64 a taxa de detecção cai para 0,56–0,99 e, em *r* = 96, para
0,07–0,60, com a frequência perdida. Nesses fatores a viga, de 117 px de altura em *r* = 1, ocupa
1 a 2,4 px — menos que o núcleo 5 × 5 da suavização — e a própria ROI tem 3 a 5 linhas, de modo
que a degradação mistura a perda de resolução com o efeito de borda da ROI.
[PENDENTE: repetir *r* ≥ 32 com ROI mais alta para separar os dois efeitos.]

### 5.5.3 Iluminação e resolução

Na resolução cheia, o EVR caiu com a falta de luz: 90,6 % (seno) e 61,9 % (ruído) sem luz,
contra 99,7 e 98,9 % com luz alta. Os clipes sem luz foram gravados com ganho de 19–21 dB pela
exposição automática (Seção 4.3), e o ruído do sensor, sem correlação entre pixels, entra como
componente não estrutural na decomposição. Com *r* = 2 o EVR desses clipes subiu para 98,8 e
98,9 %, igualando-se ao dos clipes com luz: a média de 2 × 2 pixels já remove a maior parte do
ruído. A frequência e a forma não foram afetadas pela iluminação em nenhum fator até *r* = 32.
Como a exposição era automática, o efeito atribuído à luz é, na verdade, o do ganho que a câmera
aplicou para compensá-la.

### 5.5.4 Casos anômalos

No clipe C1320 (ruído branco, luz média), o primeiro componente da decomposição não é o modo
de vibração, e sim uma deriva lenta (pico em 0,03 Hz, abaixo do primeiro bin, com amplitude de
0,79 mm e EVR de 99,9 %), em todos os fatores. A falha não depende da resolução e foi excluída
da tabela. [PENDENTE: investigar a origem da deriva (movimento da câmera, ajuste automático de
exposição, deriva do excitador) e avaliar um filtro passa-alta antes da decomposição.]

As frequências obtidas com ruído branco em C1319 e C1321, 21,744 e 21,616 Hz, diferem em
0,128 Hz (0,6 %, cerca de 1,7 Δ*f*) entre tomadas da mesma montagem. [PENDENTE: comparar com a
repetibilidade das três tomadas de C1307–C1309 e com o acelerômetro.]

### 5.5.5 Validação física: enquadramento aberto × aproximado

[PENDENTE: clipes abertos C1315–C1317 (ruído branco, sem acelerômetro em cena, *r* de 1 a 32) em
processamento. Comparação prevista: C1319–C1321 em *r* = 5,2 contra C1315–C1317 em *r* = 1, no
trecho comum do vão. Ressalvas: tomadas diferentes; exposição automática diferente entre os
enquadramentos (sem luz: f/2,8, ISO 1250, +14 dB no aberto; f/4,4, ISO 2500, 19–21 dB no
aproximado).]

[PENDENTE: limiares do detector, tipo de detector e taxa de amostragem.]
