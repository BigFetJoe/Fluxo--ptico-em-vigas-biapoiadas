# 2. Fundamentação teórica

## 2.1 Vibração transversal de vigas biapoiadas

Para uma viga esbelta, homogênea e de seção constante, a teoria de Euler-Bernoulli descreve o
deslocamento transversal *w(x, t)* por

$$ EI\,\frac{\partial^4 w}{\partial x^4} + \rho A\,\frac{\partial^2 w}{\partial t^2} = f(x,t), $$

em que *E* é o módulo de elasticidade, *I* o momento de inércia da seção, *ρ* a massa
específica e *A* a área da seção [@rao2017]. Com apoios simples nas duas extremidades
(*w* = 0 e momento nulo em *x* = 0 e *x* = *L*), os modos de vibração e as frequências
naturais são

$$ \phi_n(x) = \sin\!\left(\frac{n\pi x}{L}\right), \qquad
f_n = \frac{n^2 \pi}{2L^2}\sqrt{\frac{EI}{\rho A}}, \qquad n = 1, 2, \dots $$

Assim, *f₂ = 4 f₁* e *f₃ = 9 f₁*. Apoios reais raramente são simples ideais: alguma rigidez à
rotação aumenta as frequências e altera a forma perto dos apoios. A massa de sensores fixados
à viga reduz as frequências.

Sob excitação harmônica de frequência *f_e*, a resposta em regime permanente oscila em *f_e*,
com amplitude máxima quando *f_e* se aproxima de uma frequência natural (ressonância). Em
vibração livre, a viga oscila nas frequências naturais amortecidas, com amplitude decaindo
como *e^(−ζ ω_n t)*, em que *ζ* é a razão de amortecimento [@rao2017; @ewins2000].

## 2.2 Comparação de formas modais

O critério de garantia modal (MAC) mede o grau de proporcionalidade entre duas formas
modais **a** e **b** avaliadas nos mesmos pontos [@allemang2003]:

$$ \mathrm{MAC}(\mathbf{a},\mathbf{b}) =
   \frac{|\mathbf{a}^{\mathsf T}\mathbf{b}|^2}{(\mathbf{a}^{\mathsf T}\mathbf{a})(\mathbf{b}^{\mathsf T}\mathbf{b})}. $$

Varia de 0 a 1 e não depende de escala nem de sinal.

## 2.3 Decomposição em valores singulares de dados de vibração

Seja **Y** ∈ ℝ^(T×N) a matriz de deslocamentos medidos em *N* pontos e *T* instantes. A
decomposição em valores singulares (SVD), **Y** = **UΣV**ᵀ, ordena pares de padrões temporais
(colunas de **U**) e espaciais (colunas de **V**) pela energia σ²ᵢ. Quando a resposta é
dominada por um modo, o primeiro par aproxima a forma modal (**v₁**) e a sua história no tempo
(**u₁σ₁**). A razão de variância explicada, σ₁²/Σσᵢ², indica quanto da resposta é descrito por
esse padrão. A SVD de dados centrados equivale à análise de componentes principais e à
decomposição ortogonal própria (POD), cuja relação com os modos normais de sistemas mecânicos
é conhecida [@feeny1998; @kerschen2005].

## 2.4 Análise espectral

A transformada discreta de Fourier de *T* amostras tomadas a uma taxa *f_s* produz
componentes espaçadas de Δ*f* = *f_s*/*T*. Componentes acima de *f_s*/2 (frequência de
Nyquist) aparecem dobradas em |*f* − *k f_s*| (*aliasing*). O truncamento do sinal espalha a
energia de uma senoide por bins vizinhos (vazamento espectral); a ponderação por uma janela de
Hann reduz o vazamento, ao custo de alargar o pico [@harris1978; @oppenheim2010]. A frequência
verdadeira de um pico isolado pode ser estimada com resolução melhor que Δ*f* por interpolação
parabólica dos três bins em torno do máximo [@jacobsen2007].

## 2.5 Detecção de borda sub-pixel

Bordas são regiões de variação rápida de intensidade. O operador de Sobel aproxima a derivada
da imagem suavizada; o detector de Canny acrescenta supressão de não máximos e limiarização
por histerese com dois limiares [@canny1986]. Ambos localizam a borda com precisão de um pixel.
Para precisão sub-pixel, ajusta-se uma função ao perfil do gradiente em torno do máximo — por
exemplo, uma parábola de três pontos —, cujo vértice dá a posição fracionária; esse
procedimento tem um viés sistemático dependente da posição dentro do pixel (*pixel-locking*)
[@fisher1996].

## 2.6 Formação da imagem em movimento

Durante o tempo de exposição *T_e*, o sensor integra a luz; para uma borda que se move, a
posição registrada é a média da posição nesse intervalo. Para um movimento senoidal de
frequência *f*, isso equivale a um filtro de média móvel, que multiplica a amplitude por
|sinc(*f T_e*)| = |sin(π*f T_e*)/(π*f T_e*)| e atrasa a fase em *T_e*/2. Em sensores de leitura
por linhas (*rolling shutter*), cada linha é exposta num instante diferente [@liang2008].
