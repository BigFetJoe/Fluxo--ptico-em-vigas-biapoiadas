# Decisões metodológicas

Escolhas que **afetam os números** produzidos pelo app (e, portanto, o artigo). Cada uma
diz o que foi decidido, por quê, quem decidiu, e o efeito medido no caso de referência
(`vídeos experimento dia 2/pos 5 (1).mp4`, 440 fps, taxa 1, ROI y 40–70 %).

**Quem decidiu:** *Usuário* · *Claude → aprovada* (proposta aprovada pelo usuário) ·
*Claude (autônoma)* (decidida pelo assistente dentro de um pedido mais amplo — a revisar).

O registro completo de decisões do projeto (incluindo as de processo e organização) fica na
bancada de trabalho, fora do repositório (`claude_workspace/decisions/registro_decisoes.md`).

---

## DM-001 — Caso de referência da regressão
- **Data:** 2026-11-25 · **Quem:** Claude (autônoma) · **Revisar:** sim
- **Decisão:** `pos 5 (1).mp4` (dia 2), fps 440 (manual), taxa 1, ROI x 0–100 % / y 40–70 %
  (padrão da interface), sem calibração de escala (resultados em px).
- **Por quê:** é o vídeo real mais curto (1863 frames, 15 s de processamento) com sinal
  forte (EVR 99,96 %); a ROI padrão contém a borda superior da viga (~58 % da altura).
- **A revisar:** se outro vídeo for mais representativo para o artigo; trocar o caso exige
  regravar a referência.
- **Revisão do usuário (2026-11-27):** será substituído por um dos vídeos novos (maior
  resolução, menor fps). Ao trocar: escolher o vídeo, regravar a referência e registrar aqui.

## DM-002 — Taxa de amostragem da FFT
- **Data:** 2026-11-25 · **Quem:** Claude (autônoma) · **Revisar:** não
- **Decisão:** `fs = 1 / mediana(diff(instantes))` da matriz espaço-tempo, em vez do fps do
  vídeo (corrige o bug B-11: com `taxa_extracao = N`, a frequência saía multiplicada por N).
- **Efeito no caso de referência:** nenhum (taxa 1).

## DM-003 — Estimativa da frequência: janela de Hann + interpolação do pico
- **Data:** 2026-11-26 · **Quem:** Usuário escolheu fazer os itens de rigor da Fase 1; método
  escolhido pelo Claude (autônoma) · **Revisar:** não
- **Decisão:** janela de Hann sobre o 1º componente temporal da SVD; pico = maior magnitude
  fora do bin 0; posição refinada por parábola de 3 pontos sobre o **log** da magnitude.
- **Por quê:** sem janela e sem interpolação, a frequência é o centro do bin (erro até
  ±0,5·Δf). Medido em sinais sintéticos: erro máximo de **0,016·Δf** com Hann + parábola no
  log, contra 0,17·Δf com parábola sem janela e 0,5·Δf sem interpolação.
- **Alternativas:** zero-padding (mais custo, mesmo efeito), estimadores de Jacobsen/Quinn
  (equivalentes para este uso), ajuste senoidal no tempo (mais lento).
- **Efeito no caso de referência:** 44,874 → **44,768 Hz** (−0,106 Hz = −0,45·Δf; Δf =
  0,236 Hz). O valor antigo continua disponível em `resultado['freq_hz_metodo_antigo']`.

## DM-004 — Remoção de tendência linear antes da SVD
- **Data:** 2026-11-26 · **Quem:** Claude (autônoma) · **Revisar:** não
- **Decisão:** em cada coluna (posição x), subtrair a reta de mínimos quadrados no tempo
  (`scipy.signal.detrend`), e não só a média.
- **Por quê:** deriva lenta (câmera, iluminação, acomodação da viga) vaza energia para as
  baixas frequências e pode competir com o pico estrutural. Teste: uma deriva de 5 mm/s sobre
  uma vibração de 0,2 mm não desloca a frequência estimada.
- **Efeito no caso de referência:** EVR 99,9605 → 99,9610 %; desprezível nos demais.

## DM-005 — Amplitude da forma modal: envoltória no trecho ativo
- **Data:** 2026-11-26 · **Quem:** Claude (autônoma) · **Revisar:** **sim**
- **Decisão:** `amplitude(x) = S₀ · Vt₀(x) · mediana(e(t) no trecho ativo)`, em que
  `e(t) = |hilbert(U₀(t))|` e o trecho ativo são as amostras com `e ≥ 0,5 · P99(e)`.
- **Por quê:** os ensaios **não são estacionários**. No caso de referência: repouso
  (0–1,4 s), vibração forçada de ~7,6 px (1,4–2,8 s), decaimento livre (2,8–3,5 s), repouso.
  - O método anterior (máximo de uma única amostra de |U₀|) depende de 1 frame: sensível a
    ruído e a falhas de detecção; e enviesado (+0,6 %) com ciclos incompletos.
  - O RMS do registro inteiro dilui a amplitude com os trechos parados (dava 4,23 px, 55 %
    do valor real).
  - O P95 da envoltória superestimava ~3 % num seno puro (oscilações de Hilbert nas bordas).
  - A mediana no trecho ativo: erro < 0,5 % em seno puro com ciclos incompletos, < 3 % em
    surto (40 % do registro ativo), imune a um frame espúrio.
- **A revisar:** o limiar de 50 % do P99 é arbitrário; o ideal é segmentar explicitamente o
  trecho de vibração forçada (ver ROADMAP, "janela de análise").
- **Efeito no caso de referência:** máximo da forma 7,686 → **7,494 px** (−2,5 %).

## DM-006 — Sinal da forma modal
- **Data:** 2026-11-26 · **Quem:** Claude (autônoma) · **Revisar:** não
- **Decisão:** o ponto de maior |amplitude| fica positivo.
- **Por quê:** a SVD devolve o sinal arbitrário. A correção anterior usava a correlação com a
  matriz já centrada no tempo, que é ≈ 0 por construção — o sinal era decidido por ruído de
  arredondamento (bug encontrado em 2026-11-26).
- **Efeito no caso de referência:** nenhum (o sinal já saía positivo).

## DM-007 — MAC e R² com a geometria real da viga
- **Data:** 2026-11-26 · **Quem:** Claude (autônoma) · **Revisar:** sim
- **Decisão:** comparação opcional com o 1º modo teórico `sin(πs/L)` na posição real
  `s = x0_mm + x_px · escala`, sem parâmetros geométricos livres; métricas: **MAC** e R² com
  só a amplitude ajustada. Usa a forma **não suavizada** (o Savitzky-Golay puxa a curva para
  uma senoide suave e inflaria a concordância). Exige calibração de escala e a geometria
  `{'L_mm', 'x0_mm'}` (parâmetro `geometria` de `ler_vibracoes`).
- **Por quê:** o ajuste antigo `A·sin(πx/L+φ)+C` tem L e φ livres e quase sempre dá
  R² ≈ 1 (0,9999 no caso de referência) — discrimina pouco. O MAC é a métrica padrão de
  comparação de formas modais e não depende de escala nem sinal.
- **Pendente:** o vão L, a posição do segmento filmado e a altura da viga (para a escala)
  ainda não foram informados; sem eles o MAC não é calculado. O R² antigo continua sendo
  reportado.

## DM-008 — Diagnóstico de cintilação da iluminação
- **Data:** 2026-11-26 · **Quem:** Claude (autônoma) · **Revisar:** não
- **Decisão:** em cada execução, analisar o brilho médio do **quadro inteiro** ao longo do
  tempo (Hann + FFT) na frequência 2 × rede (120 Hz para 60 Hz), já corrigida para o
  aliasing da amostragem efetiva. Reportar amplitude e SNR (pico ÷ mediana do espectro);
  aviso se SNR > 10 dB. Rede padrão: 60 Hz (`freq_rede_hz`).
- **Por quê:** a cintilação desloca a borda detectada e criaria um pico espúrio na vibração.
  Quadro inteiro (e não só a ROI) porque o fundo domina e a viga em movimento modula menos o
  brilho médio.
- **Efeito no caso de referência:** sem cintilação — SNR 0 dB, amplitude 0,09 % do brilho.

## DM-009 — Detector de Canny (três modos)
- **Data:** 2026-11-28 · **Quem:** Usuário decidiu o Canny como opção (ADR-003); detalhes de
  implementação pelo Claude (autônoma) · **Revisar:** sim (limiares padrão)
- **Decisão:** `EdgeDetector(metodo=...)` com 'sobel' (padrão, inalterado), 'canny_parabola' e
  'canny'. No Canny: o mesmo blur gaussiano 5×5 do Sobel antes de `cv2.Canny(apertureSize=3,
  L2gradient=True)` (magnitude euclidiana exata); borda = primeiro pixel de borda de cima para
  baixo em cada coluna; no modo 'canny_parabola', refinamento pela mesma parábola sobre |Sobel-Y|,
  aplicado só se o perfil for côncavo e o deslocamento ficar a menos de 1 px. Limiares padrão
  50/150 (razão 1:3 usual), **provisórios** até a análise de sensibilidade.
- **Por quê:** separar o efeito da localização (Canny com histerese) do efeito do refinamento
  sub-pixel; L2 para que os limiares tenham o significado físico de magnitude do gradiente.
- **Verificação:** borda sintética ideal — 'canny_parabola' erro ≤ 0,015 px (igual ao Sobel);
  'canny' erro ≤ 0,5 px (quantização). Caso de referência: frequência igual ao Sobel em
  menos de 0,001 Hz; EVR 99,96 % (Sobel), 99,51 % (Canny + parábola), 98,24 % (Canny puro).
- **Efeito no caso de referência:** nenhum (o padrão continua 'sobel').

## DM-010 — Suavização e gradiente em ponto flutuante
- **Data:** 2026-11-30 · **Quem:** Usuário decidiu corrigir antes da varredura de resolução;
  implementação pelo Claude · **Revisar:** não
- **Decisão:** o blur gaussiano 5×5 e o Sobel-Y 3×3 do detector passam a ser calculados em
  float32 (`data_extraction.sobel_y_float`), também na calibração de escala
  (`tools.calcular_escala`). Antes, `cv2.GaussianBlur` recebia a imagem uint8 e devolvia uint8,
  arredondando a imagem suavizada para inteiros. No modo Canny, a escolha do pixel inteiro
  continua sobre o blur uint8 (`cv2.Canny` exige 8 bits); só o refinamento subpixel usa o float.
- **Por quê:** o arredondamento cria degraus e patamares no perfil de |G_y|, tanto maiores
  quanto mais larga a borda em pixels. O erro subpixel passava a depender da largura da borda
  e, portanto, da resolução — o fator do estudo de sensibilidade.
- **Verificação (borda sintética, contraste 150, 8 bits, borrão óptico σ simulado em 8× e
  reduzido por média de área):** erro máximo antes/depois — borda ideal 0,015 / 0,003 px;
  σ = 1 px 0,040 / 0,027; σ = 2 px 0,100 / 0,028; σ = 3 px 0,250 / 0,077. Com ruído de desvio
  5 níveis, erro médio 0,019 px. Velocidade: detecção 0,94 → 0,88 s no caso de referência
  (`benchmarks/historico.csv`).
- **Efeito no caso de referência (referência da regressão regravada):** frequência
  44,768030 → 44,768028 Hz; EVR 99,9610 → 99,9643 %; R² 0,999878 → 0,999877; forma modal com
  diferença máxima de 0,0007 px. Canny + parábola: EVR 99,51 → 99,52 %; Canny puro inalterado.

## DM-011 — Redução digital de resolução
- **Data:** 2026-11-30 · **Quem:** Usuário escolheu a resolução como eixo do artigo (D-068) e
  aprovou manter blur/Sobel fixos em pixels (D-071); implementação pelo Claude (autônoma)
  · **Revisar:** sim (método de reamostragem, uint8)
- **Decisão:** `ler_vibracoes(..., fator_reducao=r)` (r ≥ 1; padrão 1 = caminho antigo, sem
  cópia). Em cada quadro, a ROI recortada é reduzida para round(L/r) × round(H/r) com
  `cv2.INTER_AREA` (média de área, como um sensor de pixels maiores) e continua em uint8 (como
  uma câmera real de 8 bits); blur 5×5, Sobel 3×3 e passo entre colunas ficam em pixels da
  imagem reduzida. As posições detectadas voltam para pixels originais por
  x_orig = (x_red + 0,5)·f_x − 0,5 (idem y), de modo que a escala mm/px — calibrada sempre na
  resolução original — e a geometria (x0) não mudam com r. Resultado registra fatores efetivos
  (f_x, f_y), dimensões da ROI reduzida, taxa de detecção e amplitude da forma em pixels da
  imagem reduzida. A calibração de escala passou a usar o primeiro quadro após o corte inicial
  (antes: quadro 0, que nos clipes Sony mostra o cartão).
- **Por quê:** isolar o efeito da amostragem espacial sobre a medição; calibração em resolução
  cheia para que o erro de escala não se misture ao efeito estudado; coordenadas originais para
  comparar formas entre fatores nas mesmas posições físicas.
- **Limitações (declarar no artigo):** a redução digital não reproduz a óptica (MTF), a
  compressão nem o ruído de um sensor de baixa resolução: a média de área reduz o ruído por
  pixel (otimista em relação a uma câmera com pixels pequenos e pouca luz). Validação física
  com os pares aberto × zoom (D-069, D-074; razão de escala ≈ 5,1–5,3×).
- **Verificação:** borda sintética com borrão σ = 2 px, reduzida por 2, 3, 4 e 8: erro de
  posição ≤ 0,03 px da imagem reduzida (0,010–0,030); borda oscilando ±6 px recuperada com
  erro < 0,25 px originais com r = 4 (`tests/test_resolucao.py`).
- **Efeito no caso de referência:** nenhum (r = 1; regressão passa).

## DM-012 — Passa-banda apenas na validação física
- **Data:** 2026-12-01 · **Quem:** Claude (autônoma) · **Revisar:** sim (banda)
- **Decisão:** na comparação aberto × aproximado reduzido (`app_final/validacao_fisica.py`), as
  matrizes dos dois enquadramentos passam pelo mesmo passa-banda Butterworth de ordem 4, fase
  zero (`sosfiltfilt`), de 5 a 50 Hz, depois da remoção de tendência linear e antes da SVD. O
  pipeline (`ler_vibracoes`) **não** filtra; a varredura de resolução também não.
- **Por quê:** em C1315 (aberto, sem luz) e C1320 o 1º componente sem filtro é uma deriva lenta
  (0,03–0,05 Hz); sem filtrar, a validação compararia a deriva, não o modo. Banda em torno de
  f₁ ≈ 21,7 Hz, abaixo de Nyquist (59,9 Hz) e acima da deriva.
- **Efeito:** só nos números da Seção 5.5.5 do artigo.

## DM-013 — Forma modal sem suavização
- **Data:** 2026-12-01 · **Quem:** Usuário decidiu remover o filtro (após o Claude mostrar o efeito
  dele na análise de resolução); implementação pelo Claude · **Revisar:** não
- **Decisão:** removida a suavização de Savitzky-Golay (janela de 51 colunas, ordem 3) da forma
  modal (`sma.suavizar_forma_modal`, que vinha do código original). Gráfico, Excel,
  `forma_modal_mm`, ajuste teórico (R²) e MAC passam a usar a forma do 1º componente da SVD, sem
  filtro espacial adicional.
- **Por quê:** a janela era fixa em número de colunas, então crescia em milímetros com o passo e
  com a redução de resolução (4,9 mm em resolução cheia, 155 mm com redução de 32×) e apagava
  diferenças locais — justamente as que interessam à detecção de dano. Na análise de resolução,
  forma suavizada + MAC davam a falsa impressão de "forma preservada até 32×" (D-079).
- **Efeito no caso de referência (referência regravada):** frequência e EVR inalterados; R² livre
  0,999877 → 0,999837; forma modal com diferença máxima de 0,038 px. Os números da análise de
  resolução não mudam (a varredura já usava a forma não suavizada).

