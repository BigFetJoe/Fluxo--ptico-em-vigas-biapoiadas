# 1. Introdução

O monitoramento de integridade estrutural (SHM, *structural health monitoring*) busca
identificar alterações no comportamento de uma estrutura a partir de medições periódicas ou
contínuas da sua resposta. Os parâmetros modais — frequências naturais, formas modais e
amortecimento — são indicadores clássicos, pois dependem diretamente da rigidez, da massa e
das condições de contorno: uma perda de rigidez local, por exemplo, reduz as frequências e
altera a curvatura das formas modais [@doebling1996; @pandey1991].

A medição convencional usa acelerômetros, que são exatos mas pontuais, exigem contato, cabos
e instalação, e acrescentam massa à estrutura. Câmeras oferecem uma alternativa sem contato e
com informação espacial densa: cada coluna da imagem é um ponto de medição. O avanço de câmeras
de alta velocidade e de algoritmos de visão computacional tornou essa abordagem viável para
estruturas de laboratório e de campo [@feng2018; @spencer2019].

A exatidão dessas medições, porém, depende de uma cadeia de escolhas: a resolução da imagem e
a distância da câmera, que fixam quantos milímetros cada pixel representa; o detector de borda
e seus limiares; a taxa de quadros e o tempo de exposição; a compressão do vídeo; e a
iluminação, que governa o contraste da borda e o ruído da imagem. Na maior parte dos trabalhos,
esses parâmetros são fixados por tentativa e erro, e o seu efeito sobre o erro final raramente
é quantificado de forma sistemática.

A iluminação e a relação pixel-milímetro atuam na mesma cadeia causal: a primeira define o
contraste da borda e, com exposição automática, o ganho e o ruído do sensor; a segunda define
quantos pixels o deslocamento ocupa na imagem. Juntas, fixam a relação sinal-ruído da borda e
a incerteza da posição subpixel, que se propagam às séries de deslocamento e aos parâmetros
modais. Em campo, a relação pixel-milímetro é uma escolha de projeto da inspeção: enquadrar a
estrutura inteira é rápido, aproximar com zoom ganha resolução ao custo de várias tomadas.

**Lacuna.** Falta quantificar, num mesmo arranjo experimental, quanta resolução é de fato
necessária para estimar a frequência e a forma modal por vídeo, e com que métricas isso deve
ser julgado. A literatura costuma reportar o MAC e formas suavizadas, que são pouco sensíveis
a diferenças locais — justamente as que interessam à detecção e à localização de dano. Também
é pouco discutido se a redução digital da resolução, prática comum para simular câmeras
piores, reproduz o que se obtém filmando de fato com menos pixels por milímetro.

**Objetivos.**
1. Descrever e verificar um método de medição da vibração transversal de vigas por vídeo,
   com detecção de borda subpixel e extração modal por decomposição em valores singulares.
2. Quantificar a sensibilidade da frequência fundamental e da forma do primeiro modo à
   resolução espacial, reduzida digitalmente por fatores de 1 a 96, com métricas sem
   suavização (diferença ponto a ponto, ruído entre metades do registro, ruído de curvatura).
3. Verificar a redução digital contra uma redução física da resolução (zoom óptico), na mesma
   excitação e iluminação.
4. Avaliar o efeito da iluminação, sob exposição automática, em cada resolução.

**Contribuições:** (i) faixas de resolução — expressas em fator de redução e em amplitude da
vibração em pixels — em que frequência, forma e curvatura do primeiro modo se mantêm;
(ii) a demonstração de que o MAC e a suavização da forma escondem diferenças locais de dezenas
de por cento; (iii) uma comparação entre redução digital e física da resolução que mostra os
limites da primeira; (iv) um método aberto, verificado e rastreável (cada execução registra
parâmetros, versão do código e metadados da câmera).

O restante do texto está organizado assim: a Seção 2 resume a fundamentação teórica; a Seção 3
descreve o método; a Seção 4, os ensaios; a Seção 5 apresenta os resultados; a Seção 6 discute
as limitações; e a Seção 7 conclui.
