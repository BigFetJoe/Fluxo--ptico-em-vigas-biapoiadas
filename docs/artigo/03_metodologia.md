# 3. Método

O método transforma um vídeo da viga em vibração numa matriz de deslocamentos espaço-tempo e
extrai dela a frequência fundamental e a forma modal. Está implementado em Python (OpenCV,
NumPy, SciPy) em `app_final/`; as escolhas que afetam os resultados estão registradas como
DM-NNN em `docs/decisoes_metodologicas.md`.

## 3.1 Região de interesse e calibração de escala

Em cada quadro, convertido para tons de cinza, recorta-se uma região de interesse (ROI)
retangular que contém a borda superior da viga, definida em porcentagem das dimensões do quadro.
O fator de escala *s* (mm/px) é obtido de uma região de altura conhecida *h* da viga: em cada
coluna da região, localizam-se a primeira e a última borda (máximos do gradiente vertical) e
*s = h / ⟨Δy⟩*, sendo ⟨Δy⟩ a altura média em pixels. Sem calibração, os resultados ficam em
pixels.

## 3.2 Detecção da borda com precisão sub-pixel

Para cada coluna *x* da ROI, tomada a cada *p* pixels (passo; *p* = 2 nos resultados
apresentados), a imagem é suavizada por um filtro gaussiano 5×5 e derivada na vertical pelo
operador de Sobel 3×3, ambos em ponto flutuante (sem arredondar a imagem suavizada para
inteiros, DM-010), obtendo-se |*G_y*(*x*, *y*)|. A borda superior é o primeiro máximo local
(de cima para baixo) de |*G_y*| acima de um limiar *τ* (*τ* = 30 níveis de cinza por pixel nos
resultados apresentados). A posição é refinada pela parábola que passa pelos três valores em
torno do máximo *y*₀:

$$ \hat{y} = y_0 + \frac{1}{2}\,\frac{g_{-1} - g_{+1}}{g_{-1} - 2g_0 + g_{+1}}, $$

com *g_k* = |*G_y*(*x*, *y*₀ + *k*)|. Se nenhuma amostra acima do limiar for um máximo local,
usa-se a primeira acima do limiar; se ela estiver na primeira ou na última linha da ROI, a
posição inteira é mantida.

Como alternativa, a borda pode ser localizada pelo detector de Canny [@canny1986] aplicado à
imagem suavizada, com limiares de histerese *τ_b* ≤ *τ_a* sobre a magnitude euclidiana do
gradiente de Sobel 3×3: em cada coluna, toma-se o primeiro pixel de borda de cima para baixo,
*y*₀. No modo "Canny + parábola", a posição é refinada pela mesma parábola sobre |*G_y*| em torno
de *y*₀, desde que o perfil seja côncavo ali e o deslocamento seja inferior a 1 px; no modo
"Canny puro", mantém-se *y*₀ inteiro (DM-009). Os três modos permitem separar o efeito da
localização da borda do efeito do refinamento sub-pixel.

## 3.3 Série temporal e matriz de deslocamentos

As posições *ŷ*(*x*, *t_i*), com *t_i = i/f_q* (*f_q*: taxa de quadros), formam uma matriz
tempo × coluna. Quadros em que a borda não foi detectada numa coluna são preenchidos por spline
cúbica no tempo (ou interpolação linear, com menos de quatro leituras), seguida de extensão
pelos valores vizinhos nas extremidades. A confiabilidade de cada coluna é a fração de quadros
com detecção válida. O deslocamento é obtido subtraindo-se de cada coluna a sua média temporal
e convertendo-se para milímetros pelo fator *s*. Com subamostragem de 1 a cada *N* quadros, a
taxa efetiva é *f_s* = *f_q*/*N*, estimada pela mediana dos intervalos entre instantes (DM-002).

## 3.4 Estimação da frequência fundamental

De cada coluna da matriz **Y** ∈ ℝ^(T×N) remove-se a tendência linear por mínimos quadrados,
eliminando derivas lentas da câmera e da iluminação (DM-004). A matriz resultante é decomposta,
**Y** = **UΣV**ᵀ, e toma-se como sinal temporal representativo o primeiro componente, *u₁σ₁*.
O espectro é obtido pela transformada discreta de Fourier de *u₁σ₁* ponderado por uma janela de
Hann. A frequência fundamental é a do maior pico fora da componente contínua, refinada pela
interpolação parabólica do logaritmo da magnitude nos três bins em torno do pico (DM-003):

$$ \hat{f} = \left(k + \frac{1}{2}\,\frac{\ln|X_{k-1}| - \ln|X_{k+1}|}{\ln|X_{k-1}| - 2\ln|X_k| + \ln|X_{k+1}|}\right)\frac{f_s}{T}. $$

Reportam-se também a resolução espectral Δ*f* = *f_s*/*T* e a razão de variância explicada do
primeiro componente, EVR = σ₁²/Σσᵢ².

## 3.5 Forma modal

A forma modal é o primeiro vetor singular espacial, **v₁**, escalado para deslocamento físico.
Como os ensaios não são estacionários (repouso, vibração forçada, vibração livre e repouso; ver
Seção 4), a escala usa a amplitude típica do trecho de vibração forte: com
*e*(*t*) = |ℋ{*u₁*}(*t*)| a envoltória de Hilbert do componente temporal, o trecho ativo é o
conjunto de instantes com *e*(*t*) ≥ 0,5·P₉₉(*e*), e

$$ \hat{\phi}(x_j) = \sigma_1\, v_{1j}\; \mathrm{mediana}_{t\,\in\,\text{ativo}}\, e(t) \qquad \text{(DM-005).} $$

O sinal, arbitrário na SVD, é fixado de modo que o ponto de maior amplitude seja positivo
(DM-006). A forma **não** é suavizada (DM-013): um filtro de Savitzky-Golay com janela fixa
em colunas [@savitzky1964], usado em versões anteriores, apagava diferenças locais e crescia em
milímetros com a redução de resolução.

## 3.6 Comparação com a forma teórica

São calculadas duas comparações com o primeiro modo da viga biapoiada (Seção 2.1):

1. **Ajuste livre:** mínimos quadrados de *A* sin(π*x*/*L* + φ) + *C* sobre a forma,
   com *A*, *L*, φ e *C* livres, reportando *R²*. Por ter quatro parâmetros livres, esse ajuste
   discrimina pouco (*R²* = 0,9999 no caso de referência).
2. **Geometria fixa:** com o vão *L* e a posição *x*₀ da borda esquerda da ROI no vão, cada
   coluna corresponde à posição *s_j* = *x*₀ + *x_j*·*s*; compara-se a forma **não suavizada**
   com sin(π*s_j*/*L*) pelo MAC e pelo *R²* com apenas a amplitude ajustada (DM-007). Aqui,
   *L* = 760 mm (D-125) e *x*₀ vem de o meio do vão estar no centro horizontal da imagem (Seção 4.3).

## 3.7 Diagnóstico de cintilação

Iluminação alimentada pela rede de 60 Hz pode variar de brilho a 120 Hz, o que deslocaria a
borda detectada. Em cada ensaio, o brilho médio do quadro inteiro é analisado (Hann + FFT) na
frequência aparente de 120 Hz após a amostragem, |((120 + *f_s*/2) mod *f_s*) − *f_s*/2|; um
pico com relação sinal-ruído acima de 10 dB gera um aviso. Quando a frequência aparente fica
abaixo de max(1 Hz, 5Δ*f*), o teste é declarado não aplicável, pois a cintilação não se
distingue de deriva lenta de brilho (DM-008).

## 3.8 Redução digital de resolução

Para estudar o efeito da resolução espacial, cada quadro é processado também em resoluções
menores, obtidas digitalmente: a ROI recortada é reamostrada por um fator *r* ≥ 1 com média de
área (`cv2.INTER_AREA`), o que equivale a somar a luz de blocos de *r* × *r* pixels, e mantida
em 8 bits. Suavização, gradiente e passo entre colunas são os mesmos, em pixels da imagem
reduzida, como numa câmera de menor resolução processada pelo mesmo programa. As posições
detectadas são levadas de volta às coordenadas originais, *x* = (*x_r* + 0,5)·*r* − 0,5, e a
escala é calibrada sempre na resolução original, de modo que o erro de calibração não se
mistura ao efeito estudado (DM-011). A grandeza que governa a qualidade da medição é a
amplitude da vibração em pixels da imagem analisada, *A/r*, comparada à precisão do detector;
por isso os resultados são apresentados em função de *r* e dessa amplitude.

A redução digital não reproduz a óptica, a compressão nem o ruído de um sensor de baixa
resolução — a média de área reduz o ruído por pixel. Como validação física, usam-se os clipes
gravados com zoom óptico (≈ 5,1–5,3 × mais pixels por milímetro que o enquadramento aberto):
o clipe com zoom reduzido por esse fator é comparado ao clipe aberto na mesma condição de
excitação e iluminação, com as ressalvas de que são tomadas diferentes e de que a exposição
automática diferiu entre os enquadramentos (resultado na Seção 5.5.5).

## 3.9 Verificação da implementação

A implementação é verificada em três níveis: (i) testes unitários com imagens sintéticas de
borda em posição sub-pixel conhecida e com sinais modais sintéticos de frequência, forma e
amplitude conhecidas; (ii) teste de regressão, que reprocessa um ensaio de referência e
compara frequência, EVR, *R²*, forma modal e estatísticas da matriz com valores gravados
(tolerância relativa 10⁻⁶); (iii) testes de equivalência entre a implementação otimizada e a
original. Toda mudança de método que altera resultados é registrada como DM-NNN e acompanhada
da regravação justificada dos valores de referência.

## 3.10 Custo computacional

A detecção é vetorizada por coluna (máscara de máximos locais e primeira ocorrência por
coluna), o gradiente é calculado em inteiros de 16 bits (exato para imagens de 8 bits) e a
série temporal é montada uma única vez como matriz densa. O tempo de processamento é medido
por etapa (`app_final/benchmark.py`, mediana de três execuções).

## 3.11 Rastreabilidade de cada processamento

Cada processamento grava, junto dos resultados, um arquivo `metadados.json` com os parâmetros
pedidos e os efetivamente usados (taxa de quadros e sua fonte, região de interesse, fator de
escala, detector e seus limiares, fator de redução), os resultados escalares, os avisos, os
tempos por etapa, as versões das bibliotecas e o identificador do commit do código, com a
indicação de alterações não registradas. A taxa de quadros é tomada, nesta ordem, do valor
informado pelo usuário, dos metadados da câmera (captura) ou do contêiner do vídeo, e
divergências entre essas fontes são registradas como avisos. Também é registrado onde os modos
superiores de uma viga biapoiada (*f_n* = *n*² *f*₁) apareceriam dobrados no espectro quando
excedem a frequência de Nyquist.
