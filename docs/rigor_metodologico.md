# Notas de rigor metodológico

Pontos para fortalecer o artigo de **análise de sensibilidade**. Cada item diz o problema,
por que importa para o revisor e o que fazer. A ordem segue o impacto estimado.

---

## 1. Ter uma referência de erro com valor verdadeiro conhecido

**Problema.** Para medir o "erro em relação à viga perfeita" é preciso saber o valor
verdadeiro. Com vídeo real, a verdade só é conhecida de forma indireta (acelerômetro, modelo
analítico), e as duas têm incerteza própria.

**Proposta — usar três referências complementares:**

| Referência | O que dá | Limitação |
|---|---|---|
| **Vídeo sintético** de uma viga renderizada com deslocamento `w(x,t) = A·sin(πx/L)·sin(2πf t)` conhecido, com borrão, ruído e anti-aliasing controlados | Erro **absoluto** de deslocamento (em px e mm), de frequência e de forma modal, ponto a ponto | Não reproduz iluminação, reflexos e textura reais |
| **Acelerômetro** (ground truth experimental) | Frequência de referência nos ensaios reais | Massa adicional do sensor; posição pontual |
| **Modelo analítico** Euler-Bernoulli: `f₁ = (π / 2L²)·√(EI / ρA)` e `φ₁(x) = sin(πx/L)` | Forma modal teórica e ordem de grandeza da frequência | Depende de E, I, ρ, A, L e da idealização dos apoios |

O vídeo sintético é o que permite uma análise de sensibilidade **limpa**: varia-se um
parâmetro do algoritmo e mede-se o erro contra um valor exato, sem confundir com a variação
do ensaio. Recomenda-se gerar os sintéticos com a mesma resolução, fps e contraste dos vídeos
reais, e varrer também amplitude (sub-pixel até alguns px) e nível de ruído.

## 2. Métricas de erro padronizadas

- **Frequência:** erro relativo `|f̂ − f_ref| / f_ref` (%).
- **Forma modal:** usar o **MAC** (Modal Assurance Criterion), que é o padrão em dinâmica
  estrutural, em vez de (ou além de) R².
  `MAC = |φ̂ᵀφ|² / ((φ̂ᵀφ̂)(φᵀφ))`. Ele não depende da escala nem do sinal da forma.
- **Deslocamento (sintético):** RMSE em px e em mm; erro máximo; viés (média do erro).
- **Qualidade do sinal:** EVR do 1º componente da SVD, SNR do pico espectral, % de pontos
  interpolados.

**Atenção ao R² atual.** O ajuste `A·sin(πx/L+φ)+C` tem 4 parâmetros livres, incluindo `L` e
`φ`. Com essa liberdade, um trecho de senoide se ajusta bem a quase qualquer curva suave, e o
R² fica otimista. Para comparar com a viga biapoiada, `L` e a origem deveriam ser
**fixados** pelas posições dos apoios (em px, ou em mm pela escala). Se a câmera vê só um
trecho do vão, é preciso mapear o x da imagem para a posição física no vão.

## 3. Processamento de sinal

- **Resolução em frequência.** `Δf = fs / N`. Informar Δf em cada resultado. O pico hoje é
  lido no bin da FFT (erro de até Δf/2). Usar **janela de Hann** (reduz vazamento espectral) e
  **interpolação do pico** (parabólica ou Jacobsen), ou zero-padding, para precisão abaixo de
  Δf.
- **Subamostragem e aliasing.** Processar 1 a cada *N* frames reduz a taxa efetiva para
  `fps/N` e o Nyquist para `fps/(2N)`, **sem filtro anti-aliasing**. Frequências acima
  disso reaparecem dobradas no espectro. Se `taxa_extracao` for parâmetro da análise, isso
  precisa ser discutido; o eixo de frequência também precisa usar `fps/N` (ver bug B-11 no
  ROADMAP).
- **Vibração forçada.** Nos ensaios, a viga é excitada por shaker. O pico do espectro é a
  **frequência de excitação**; ela só coincide com a natural se o shaker estiver na
  ressonância. Para frequência natural, preferir decaimento livre (impacto ou desligar o
  shaker) ou varredura senoidal e identificar a ressonância. Deixar isso explícito no texto.
- **FPS real.** O eixo de frequência depende do fps verdadeiro da câmera, não do fps gravado
  no contêiner MP4, que pode ser diferente (ex.: o vídeo `1a freq.mp4` declara 200 fps,
  enquanto os ensaios do dia 2 foram gravados a 440 fps). Conferir com os metadados da câmera
  e registrar a fonte do fps em cada execução.
  *Verificado em 2026-11-25:* **todos** os vídeos do projeto declaram 200 fps no MP4,
  inclusive os do dia 2, gravados a 440 fps. Usar o fps do arquivo daria frequências 2,2×
  menores. Cada execução agora registra a fonte do fps (`manual`/`contêiner`) no resultado.
- **Amplitude da forma modal.** *(Resolvido em 2026-11-26, DM-005.)* A amplitude era o
  **máximo de uma única amostra** de `U[:,0]`: sensível a ruído e a picos isolados, e
  enviesada (+0,6 %) com ciclos incompletos. O RMS do registro inteiro, a primeira
  alternativa cogitada, falha nos ensaios reais por não serem estacionários (§9). Adotado:
  mediana da envoltória de Hilbert no trecho ativo.
- **Tendência.** Remover tendência linear (`detrend`) além da média, para evitar vazamento
  de baixa frequência por deriva da câmera ou da iluminação.

## 4. Desenho do experimento de sensibilidade

- **Parâmetros e faixas** definidos antes, com justificativa física (ex.: limiar de gradiente
  em relação ao contraste medido da borda; resolução em px por mm).
- **Um-de-cada-vez (OAT)** é fácil de ler, mas não captura interações (ex.: limiar ótimo
  depende da resolução). Recomenda-se:
  1. **Varredura fatorial** nos 2–3 parâmetros principais (resolução × limiar baixo × limiar
     alto) → mapas de calor de erro;
  2. **Sensibilidade global** (índices de Sobol, ou Morris para triagem) com amostragem Latin
     Hypercube, quando houver mais parâmetros. A biblioteca `SALib` faz isso.
- **Repetições.** Há 2 tomadas por posição e 6 posições. Reportar média ± desvio e intervalo
  de confiança entre tomadas, para separar o efeito do parâmetro da variabilidade do ensaio.
- **Resolução física × digital.** As três distâncias de câmera (155/215/290 cm) já são um
  experimento de resolução **física**. Reduzir a resolução por `cv2.resize(INTER_AREA)` é a
  versão **digital**. Comparar as duas valida se a redução digital é um bom substituto do
  afastamento da câmera.

## 5. Incertezas da medição

- **Escala mm/px.** O fator vem de `h_mm / altura_px`. Propagar a incerteza de `h_mm`
  (paquímetro) e o desvio das alturas medidas por coluna para o deslocamento em mm.
- **Perspectiva e distorção de lente.** Se o eixo óptico não é perpendicular à viga, a escala
  varia ao longo de x. Citar calibração de câmera (tabuleiro de xadrez, `cv2.calibrateCamera`)
  ou justificar que o efeito é desprezível.
- **Lacunas.** Hoje, colunas com falhas de detecção são interpoladas sem critério de
  exclusão. Definir um limiar de confiabilidade (ex.: descartar colunas com < 90 % de leituras
  válidas) e reportar quantas colunas foram excluídas.
- **Precisão sub-pixel.** A interpolação parabólica tem viés conhecido (efeito *pixel-locking*:
  as estimativas se concentram perto de valores inteiros). Medir esse viés com o vídeo
  sintético; considerar ajuste gaussiano ou de centroide como alternativa.
  *Primeira medida (2026-11-25, `tests/test_detector.py`):* numa borda ideal, sem ruído nem
  borrão, o erro do detector Sobel + parábola fica em **≤ 0,015 px**, oscilando com a
  posição dentro do pixel. *Atualização (2026-11-30, DM-010):* com a suavização em ponto
  flutuante, ≤ 0,003 px na borda ideal e 0,027 / 0,028 / 0,077 px com borrão σ = 1 / 2 / 3 px
  (antes 0,040 / 0,100 / 0,250 px: o blur em uint8 arredondava a imagem suavizada). É o limite inferior teórico do método; o erro real virá de
  ruído, borrão, compressão e iluminação.

## 6. Reprodutibilidade

- Salvar, a cada execução, um `metadados.json` com: todos os parâmetros, fps e sua fonte,
  fator de escala, versão do código (hash do commit git), versões das bibliotecas, data e
  tempo de processamento.
- Fixar versões no `requirements.txt` na hora de gerar os resultados do artigo.
- Script único (linha de comando) que regenera todas as figuras e tabelas do artigo a partir
  dos vídeos.
- Disponibilizar o código (este repositório) e, se possível, os vídeos (Zenodo ou similar,
  com DOI) e citar no artigo.

## 7. Detector de borda: Sobel × Canny

O detector atual **não é o Canny**: usa Sobel-Y com um único limiar e refinamento
sub-pixel. O Canny tem dois limiares (histerese), afina as bordas, mas sua saída é binária,
com precisão de 1 px. Se o artigo estuda "os dois limites do Canny", há dois caminhos:

1. **Canny para localizar + refinamento sub-pixel no gradiente:** o Canny decide *onde* está
  a borda (com os dois limiares), e a parábola no |grad| refina a posição.
2. **Comparar os dois detectores** como fator da análise: Sobel+parábola × Canny puro ×
  Canny+parábola.

Os dois caminhos deixam o artigo mais forte, porque mostram quanto a precisão sub-pixel
contribui para o erro final.

**Decisão (2026-11-19):** o Canny entra como **opção**, ao lado do Sobel atual, com três
modos selecionáveis: `Sobel + parábola`, `Canny + parábola` e `Canny puro (1 px)`. O tipo de
detector pode então ser um fator da análise.

Cuidados para o Canny ser comparável:
- O Canny do OpenCV aplica o seu próprio Sobel (`apertureSize`) e usa a magnitude
  |∇I| (x e y), enquanto o detector atual usa só ∂I/∂y. Os limiares dos dois **não estão na
  mesma escala**; não comparar valores numéricos de limiar entre detectores.
- Informar o blur aplicado antes do Canny (o OpenCV não suaviza internamente).
- O Canny pode devolver mais de uma borda por coluna; o critério "primeira borda de cima
  para baixo" precisa ser o mesmo nos dois detectores.

## 8. Outras fontes de erro e cuidados

- **Cintilação da iluminação.** Lâmpadas ligadas à rede de 60 Hz variam de intensidade a
  120 Hz. A 440 fps isso aparece no vídeo e pode deslocar a borda detectada, gerando um pico
  espúrio em 120 Hz (ou no seu alias). Verificar o espectro de um trecho com a viga parada;
  se houver pico, usar iluminação contínua (LED DC) ou citar e excluir a faixa.
- **Movimento da câmera.** Vibração do tripé ou do piso aparece como deslocamento comum a
  todas as colunas. Rastrear uma borda **fixa** da cena (apoio, régua) no mesmo vídeo e
  subtraí-la. Isso também serve de medida do piso de ruído do método.
- **Borrão de movimento.** Com exposição de 1876 µs, a viga anda `v·t_exp` durante a
  captura. Estimar `v_max = 2π·f·A` e comparar com o tamanho do pixel; se o borrão passar de
  ~0,1 px, ele afeta a precisão sub-pixel e deve ser discutido.
- **Compressão do vídeo.** H.264 descarta detalhe fino e cria blocos, o que afeta
  justamente a escala sub-pixel. Gravar ao menos um ensaio sem perdas (ou com alta taxa de
  bits) e comparar, ou citar como limitação.
- **Parâmetros que mudam de significado com a resolução.** Ao reduzir a imagem, um `step`
  de 2 px e um limiar de gradiente fixo passam a significar outra coisa fisicamente
  (espaçamento em mm maior; gradiente com outra magnitude). Sem normalizar, o efeito da
  "resolução" fica misturado com o desses parâmetros. Expressar o passo em mm e os limiares
  em relação ao contraste medido da borda (ex.: fração do gradiente máximo).
- **Estatística dos resultados.** Na varredura fatorial, uma ANOVA (ou modelo linear com
  interações) diz quais parâmetros e interações são significativos; reportar o tamanho de
  efeito (η²), não só o p-valor.
- **Custo computacional.** Tempo de processamento é uma resposta útil para quem vai usar o
  método: uma fronteira de Pareto erro × tempo mostra as configurações que valem a pena.
- **Pontos vizinhos não são independentes.** O detector suaviza a imagem (Gaussiana 5×5) e o
  Sobel combina 3 colunas; com `step` = 2 px, cada ponto da forma modal compartilha
  informação com os vizinhos (resolução espacial efetiva ≈ 5 px, não 2 px). Isso importa
  ao (a) contar graus de liberdade em testes estatísticos e intervalos de confiança sobre a
  forma, (b) interpretar o MAC (muitos pontos correlacionados parecem mais evidência do que
  são) e (c) variar o `step` na análise de sensibilidade: abaixo de ~5 px, o ganho de
  informação é pequeno.
- **Ruído do método (piso).** Um vídeo da viga **parada** dá a incerteza mínima do
  deslocamento medido (desvio padrão das posições). Bom para reportar resolução efetiva em
  mm e para definir o menor deslocamento detectável.

## 9. Os ensaios não são estacionários: segmentar o registro

*Achado de 2026-11-26.* A envoltória do 1º componente temporal no caso de referência
(`pos 5 (1).mp4`) mostra quatro trechos bem distintos:

| Trecho | Tempo | Envoltória | O que é |
|---|---|---|---|
| 1 | 0 – 1,4 s | ~0,08 px | viga parada (ruído do método) |
| 2 | 1,4 – 2,8 s | ~7,6 px | vibração forçada pelo shaker |
| 3 | 2,8 – 3,5 s | decai de ~7 px a ~0,3 px | **decaimento livre** |
| 4 | 3,5 – 4,2 s | ~0,08 px | viga parada |

Consequências para o artigo:

- **Frequência natural × de excitação.** A FFT do registro inteiro é dominada pelo trecho
  forçado, ou seja, mede a frequência do shaker. O trecho 3 é vibração **livre**: a viga
  oscila na sua frequência natural amortecida. Analisá-lo separadamente dá a frequência
  natural e a **razão de amortecimento** (decremento logarítmico ou ajuste de
  `A·e^(−ζωt)·cos(ω_d t + φ)`), sem novos ensaios.
- **Piso de ruído.** Os trechos 1 e 4 medem o ruído do método com a viga parada, em cada
  vídeo e nas mesmas condições — melhor do que um ensaio separado.
- **Amplitude.** "A amplitude" do registro inteiro não é bem definida. A escolha atual
  (DM-005, mediana da envoltória no trecho ativo) aproxima a amplitude do trecho forçado; o
  correto é segmentar e reportar a amplitude de cada trecho.
- **Comparação entre parâmetros (análise de sensibilidade).** Como os trechos variam de vídeo
  para vídeo, comparar parâmetros usando o registro inteiro mistura efeitos. As métricas
  devem ser calculadas **por trecho**, com os limites dos trechos fixados uma vez por vídeo
  (não recalculados a cada combinação de parâmetros, para não confundir efeitos).
- **SVD.** Com trechos de amplitudes muito diferentes, a SVD do registro inteiro é dominada
  pelo trecho forte. Isso é bom para a forma modal, mas é preciso conferir se a forma no
  decaimento livre (vibração no modo natural) coincide com a do trecho forçado.

## 10. Exposição automática e integração temporal (ensaio de 06/07)

*Achado de 2026-11-28, pelos metadados por quadro da Sony.* A exposição estava em automático:
ao mudar a iluminação, a câmera mudou abertura (f/2.8 a f/8), ganho (0 a 21 dB, variando
dentro de alguns clipes) e, no zoom com luz alta, o obturador (1/205 a 1/356 s, variando).

- **Confusão de fatores.** O efeito "da luz" medido inclui ruído (ganho), profundidade de
  campo (abertura) e borrão (obturador). Dois enquadramentos honestos para o artigo:
  (a) "iluminação com exposição automática", o cenário prático de quem usa uma câmera comum;
  (b) modelar o erro em função das grandezas por quadro (ganho, T_exp, abertura), que os
  metadados fornecem. Para o próximo ensaio: exposição **manual** fixa, variando luz e
  exposição separadamente.
- **Integração temporal.** Durante a exposição T_exp o sensor faz a média da imagem; a borda
  medida é a média da posição nesse intervalo. É um filtro de média móvel: atenua a amplitude
  por |sinc(f·T_exp)| = |sin(πfT)/(πfT)| e atrasa a fase em T_exp/2. A 20 Hz: 1/120 s → × 0,955;
  1/330 s → × 0,994. Corrigível quando T_exp é conhecido.
- **Não estacionariedade da imagem.** Ganho e obturador variando no clipe mudam o ruído e o
  borrão ao longo do registro; registrar e, se preciso, segmentar.

## 11. Sincronização vídeo × acelerômetro

O vídeo e o acelerômetro começaram a gravar em instantes diferentes. **Frequência** não precisa
de sincronização (compara-se pico com pico). **Amplitude, fase e forma ao longo do tempo**
precisam:
1. Alinhamento grosso pela envoltória: o instante em que o shaker liga (ou desliga) aparece
   como um degrau nos dois sinais; a correlação cruzada das envoltórias dá o atraso.
2. Alinhamento fino pela correlação cruzada dos sinais no trecho forçado, com grandezas
   equivalentes: aceleração do sensor × segunda derivada do deslocamento do vídeo (filtrada)
   no ponto do vão onde está o acelerômetro.
3. Taxas diferentes: reamostrar o acelerômetro para a taxa do vídeo (com filtro anti-aliasing)
   antes de correlacionar.
4. Próximos ensaios: um evento comum registrado pelos dois (batida na bancada vista pela
   câmera, ou um LED que acende junto com um pulso num canal do sistema de aquisição).
