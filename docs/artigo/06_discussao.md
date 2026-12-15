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
de referência), e o MAC, como mostrado adiante, também discrimina pouco.

**Quanta resolução é necessária.** No trecho central da viga, a frequência do primeiro modo
resistiu a qualquer redução testada (até 96 vezes), e a forma se manteve dentro de 5 % do pico
até 16 vezes, com a vibração ocupando de 0,35 a 0,63 px da imagem analisada (Seção 5.5.2).
Frequência e forma não precisam, portanto, de amplitudes de vários pixels: a decomposição combina
milhares de quadros e dezenas de colunas, e o erro de uma posição isolada (0,03–0,08 px numa
borda borrada, Seção 5.1) se reduz na média. Esses fatores, porém, valem para a redução
digital, que é otimista (próximo parágrafo), e para o trecho central, onde a amplitude é máxima.

**A redução digital é otimista.** Na mesma escala, o enquadramento aberto teve resíduo por coluna
3,8 a 9,4 vezes maior que o aproximado reduzido digitalmente e, em duas das três tomadas, não
identificou o modo que a redução digital recuperou com folga (Seção 5.5.5). A média de
área de *r* × *r* pixels reduz o ruído do sensor por pixel, o que uma câmera com pixels pequenos e
pouca luz não faz; além disso, a redução parte de uma imagem já formada pela óptica e comprimida
em 4K. Simular câmeras piores por redução digital — prática comum — subestima o ruído; os
fatores válidos deste trabalho são limites superiores para uma câmera real, e a validação física
é indispensável para traduzi-los em especificação de equipamento.

**Métricas que escondem diferenças locais.** O MAC acima de 0,9 é o critério usual de concordância
de formas, mas aqui ele ficou acima de 0,98 com diferenças RMS de até 24 % do pico e acima de 0,92
com diferenças de 55 % (Seção 5.5.2). A suavização por Savitzky-Golay com janela fixa em número
de colunas agrava o problema, porque a janela cresce em milímetros com a redução: 4,9 mm em
resolução cheia e 155 mm — 85 % do campo — com redução de 32 vezes. Para o monitoramento de
integridade estrutural, em que o dano altera a forma e sobretudo a curvatura localmente, as
formas devem ser comparadas sem suavização e por métricas ponto a ponto; o MAC pode
acompanhá-las, mas não substituí-las.

**Implicações para a detecção de dano.** A frequência e o MAC do primeiro modo são indicadores
globais, pouco sensíveis a dano local, e são justamente os mais robustos à resolução. A
curvatura, usada para localizar dano, não foi mensurável no trecho central em nenhuma resolução
(Seção 5.5.2): o ruído de curvatura ficou acima da curvatura do próprio modo. Que a resolução
"suficiente" para frequência e forma não garante a detecção de dano é a principal ressalva deste
trabalho para a aplicação em SHM. A verificação direta — implantar uma anomalia local conhecida
nas imagens e medir, por resolução, se ela é detectada — fica como trabalho futuro.

**Referência sem valor verdadeiro.** Cada resolução foi comparada com o próprio clipe em
resolução cheia, que também tem ruído e, nos clipes sem luz, detecções espúrias de borda (Seção
5.5.4). As diferenças medidas são, portanto, entre medições, não erros absolutos. Referências
absolutas — acelerômetro sincronizado, ou um vídeo sintético com deslocamento conhecido — não
estavam disponíveis para este conjunto de dados.

**Deriva e filtragem.** Em dois clipes, o primeiro componente da decomposição foi uma deriva lenta,
não o modo. O pipeline remove só a tendência linear; um passa-alta antes da decomposição, como o
usado na validação física, resolveria esses casos, mas mudaria o método e foi deixado para uma
próxima versão, com registro próprio. A origem da deriva não foi determinada.

**Frequência medida × modelo e × FRF.** A FRF no ponto de excitação, medida na mesma
montagem, deu *f₁* ≈ 21,95 Hz, e o vídeo, 21,6–21,7 Hz (0,9–1,6 % abaixo; Seção 5.5.6). Uma viga de
Euler-Bernoulli de aço com as dimensões nominais (vão de 760 mm, D-125; seção 24 × 5,6 mm; E = 200 GPa e
ρ = 7850 kg/m³ adotados — [PENDENTE: fonte de E e ρ]) e apoios ideais daria ≈ 22,2 Hz, 1,1 % acima da
FRF: o modelo fica próximo, mas a FRF continua sendo a referência de frequência, por medir a montagem
real (apoios, haste do excitador, entalhe). (Com o vão antigo de 840 mm o modelo dava 18,2 Hz.) No
trecho aproximado, o MAC contra sen(π*x*/*L*) também não discrimina: foi de 0,997 até para a
deriva de C1320.

**Viga com defeito e comparação com a viga íntegra.** Os vídeos analisados são da viga com
defeito. Há registros da viga íntegra em outros dias (07/07 e 09/07), mas, pela FRF no ponto de
excitação na mesma configuração, a íntegra teve *f₁* de 21,48–21,52 Hz, cerca de 2 % **abaixo** da
viga com defeito, ao contrário do que o dano produziria. Entre as sessões mudou algo — montagem dos
apoios ou da haste, temperatura, aperto — de efeito maior que o do defeito. Uma comparação entre
viga íntegra e com defeito exige controlar essas condições e não foi feita aqui.
