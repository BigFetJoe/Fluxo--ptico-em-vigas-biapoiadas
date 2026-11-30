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
5 s iniciais descartados; ROI de 45 a 65 % da altura): **f = 20,000 Hz** (Δ*f* = 0,064 Hz),
EVR de 69 %, *R²* do ajuste livre de 0,94, amplitude de cerca de 13 px. A frequência coincide
com a da excitação. O EVR menor que no ensaio de referência indica maior participação de
ruído ou de outros padrões [PENDENTE: investigar — ganho de 19–21 dB, borrão de 1/120 s,
compressão].

Pela integração temporal (Seção 2.6), a amplitude medida com exposição de 1/120 s a 20 Hz é
atenuada pelo fator sinc(20/120) = 0,955 (−4,5 %); com 1/330 s, 0,994.

## 5.4 Custo computacional

No ensaio de referência (1863 quadros de 672×512 px, processador [PENDENTE: registrar CPU]),
o tempo total caiu de 15,2 s para **2,8 s** após a vetorização da detecção e a reorganização
da série temporal, com resultados idênticos (teste de equivalência e regressão). Para os
clipes 4K, a decodificação do vídeo domina: 22,7 ms por quadro, isto é, cerca de 37 s dos 74 s
do clipe C1322. (Fonte: `benchmarks/historico.csv`.)

[PENDENTE: análise de sensibilidade — resolução, limiares do detector, tipo de detector,
iluminação, taxa de amostragem.]
