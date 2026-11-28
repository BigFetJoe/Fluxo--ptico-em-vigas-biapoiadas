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

**Lacuna.** Falta uma análise de sensibilidade que quantifique, num mesmo arranjo experimental
e com referências independentes (acelerômetro e modelo teórico), como os parâmetros de
processamento e as condições de iluminação afetam o erro das grandezas modais estimadas por
vídeo. A iluminação, em particular, é um fator pouco explorado e de grande importância
prática, pois varia em qualquer aplicação fora do laboratório e interage com o controle
automático de exposição das câmeras comuns.

**Objetivos.**
1. Desenvolver um método de medição da vibração transversal de vigas por vídeo, com detecção
   de borda sub-pixel e extração modal por decomposição em valores singulares.
2. Verificar o método com dados sintéticos de resposta conhecida.
3. Quantificar a sensibilidade do erro da frequência fundamental e da forma modal à resolução
   da imagem, aos limiares do detector de borda e à iluminação.
   [PENDENTE: demais fatores a confirmar — taxa de amostragem, tipo de detector, enquadramento.]

**Contribuições** [PENDENTE: confirmar ao final]: (i) um método aberto e verificado, com
custo computacional baixo o bastante para varreduras paramétricas; (ii) uma análise de
sensibilidade global com a iluminação como fator; (iii) a comparação entre uma câmera
industrial de obturador global e uma câmera de vídeo 4K de uso geral na mesma viga.

O restante do texto está organizado assim: a Seção 2 resume a fundamentação teórica; a Seção 3
descreve o método; a Seção 4, os ensaios; a Seção 5 apresenta os resultados; a Seção 6 discute
as limitações; e a Seção 7 conclui.
