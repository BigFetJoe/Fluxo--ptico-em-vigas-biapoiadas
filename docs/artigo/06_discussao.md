# 6. Discussão e limitações

**Vibração forçada × natural.** Sob excitação senoidal, o pico espectral é a frequência do
excitador; ele só coincide com a frequência natural quando o excitador está na ressonância. Os
registros contêm trechos de vibração livre após o desligamento do excitador, que permitem
estimar a frequência natural amortecida e a razão de amortecimento sem novos ensaios.
[PENDENTE: segmentação automática dos trechos e análise do decaimento livre.]

**Não estacionariedade.** Repouso, vibração forçada e vibração livre coexistem num mesmo
registro. A frequência e a forma obtidas do registro inteiro são dominadas pelo trecho forçado,
e "a amplitude" do registro depende da definição adotada (Seção 3.5). Métricas por trecho são
necessárias para comparar condições.

**Iluminação e exposição automática.** No ensaio de 06/07, a variação de iluminação foi
acompanhada de ajustes automáticos de abertura, ganho e tempo de exposição. O efeito medido da
iluminação inclui, portanto, o de ruído (ganho), profundidade de campo (abertura) e borrão
(exposição). Isso corresponde ao uso prático de câmeras comuns, mas impede atribuir o efeito à
iluminação isoladamente; os metadados por quadro permitem incluir essas grandezas como
covariáveis. [PENDENTE: ensaio com exposição manual fixa.]

**Taxa de amostragem e *aliasing*.** A 119,88 quadros/s, modos acima de 59,94 Hz aparecem
dobrados no espectro; numa viga biapoiada com *f₁* ≈ 20 Hz, *f₂* ≈ 80 Hz e *f₃* ≈ 180 Hz
apareceriam em ≈ 40 e ≈ 60 Hz sob ruído branco. Subamostrar quadros sem filtro reduz ainda
mais a taxa de Nyquist.

**Incerteza da taxa de quadros.** A taxa declarada no contêiner MP4 da câmera industrial (200)
diferia da de captura (nominal 440; efetiva estimada em 435,7). Como as frequências escalam com
a taxa, a taxa efetiva precisa ser medida e reportada.

**Obturador de cortina.** A câmera 4K lê o sensor linha a linha; para uma viga horizontal a
borda ocupa poucas linhas e o efeito é pequeno, mas não nulo. [PENDENTE: estimativa.]

**Correlação espacial.** A suavização 5×5 e o operador de Sobel combinam colunas vizinhas; com
passo de 2 px, pontos adjacentes da forma modal não são independentes (resolução espacial
efetiva ≈ 5 px), o que afeta graus de liberdade e a interpretação do MAC.

**Métrica de forma.** O *R²* do ajuste com quatro parâmetros livres é otimista (0,9999 no caso
de referência); o MAC com a geometria real é a comparação adequada.

**Resolução: margem ampla e o que a limita.** [EM REVISÃO: ver o aviso da Seção 5.5.] No enquadramento aproximado, a frequência e a forma
se mantiveram até uma redução de 32 vezes (Seção 5.5.2), com a vibração ocupando de 0,16 a
0,31 px da imagem analisada. Para a identificação do primeiro modo, portanto, a amplitude em
pixels pode ficar bem abaixo de 1 px, desde que a borda seja detectada em muitas colunas e
quadros: o que limitou a medição foi a geometria da imagem — a viga com 1 a 2,4 px de altura,
menor que o núcleo de suavização, e a ROI com poucas linhas —, não a amplitude. Em termos
práticos, o enquadramento aproximado tinha cerca de 30 vezes mais resolução do que o necessário
para *f₁* e a forma no trecho filmado. A amplitude em milímetros é mais sensível (variação de até
20 % em *r* = 32) e deve guiar a escolha da resolução quando a escala da forma importa.
[PENDENTE: confirmar com a ROI mais alta e com o enquadramento aberto.]

**A redução digital é otimista quanto ao ruído.** A média de área reduz o ruído do sensor por
pixel; por isso o EVR subiu ao reduzir a imagem (Seção 5.5.3). Uma câmera de resolução menor com
pixels maiores também integra mais luz, mas uma câmera com o mesmo tamanho de pixel e menos
pixels, não. O resultado vale como limite superior de desempenho para a resolução simulada, e a
comparação com o enquadramento aberto, que tem de fato menos pixels por milímetro, é a
verificação necessária.

**MAC contra a forma teórica no trecho aproximado.** O campo do zoom cobre cerca de 180 mm em
torno do meio do vão, onde sen(π*x*/*L*) varia pouco. O MAC teórico discrimina pouco ali: no
clipe C1320, cujo primeiro componente é uma deriva lenta e não o modo (Seção 5.5.4), ele foi de
0,997. Por isso a comparação entre fatores usa o MAC contra a forma em *r* = 1, nas mesmas
posições físicas.
