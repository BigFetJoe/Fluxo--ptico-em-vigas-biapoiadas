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
