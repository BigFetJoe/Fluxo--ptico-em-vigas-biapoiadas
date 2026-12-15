# Roadmap

Objetivo final: um aplicativo que **varia automaticamente os parâmetros de processamento**
(principalmente resolução e limiares de detecção de borda) e **plota o erro** das grandezas
modais em relação a uma referência, servindo de base para um artigo de análise de
sensibilidade.

Prioridades atuais: **(1) velocidade**, **(2) mais parâmetros na interface**, (3) design.

Legenda: ✅ feito · 🟡 parcial (começado; o próprio item diz o que falta) · 🔜 próximo / em andamento · ⬜ planejado

---

## Fase 0 — Faxina ✅

- ✅ Repositório só com código; vídeos e resultados fora do git
- ✅ `.gitignore`, `requirements.txt`, teste de fumaça headless funcionando
- ✅ README, ROADMAP, documentação de arquitetura e de rigor metodológico

## Fase 1 — Base para mudar o código com segurança 🟡

Antes de otimizar, é preciso garantir que a otimização **não muda os resultados**.

- ✅ **Teste de regressão** (`app_final/regressao.py`, 2026-11-25): roda o pipeline em
  `vídeos experimento dia 2/pos 5 (1).mp4` (440 fps, taxa 1, ROI padrão) e compara
  frequência, EVR, R², forma modal e estatísticas da matriz com os valores de ouro em
  `app_final/tests/referencia_regressao.json` (rtol 1e-6). Valores de referência:
  f = 44,874 Hz · EVR = 99,96 % · R² = 0,9999 · matriz 1863 × 336.
- ✅ **Benchmark** (`app_final/benchmark.py`): tempo por etapa, mediana de *n* execuções,
  histórico em `benchmarks/historico.csv` (commit, máquina, tempos).
- ✅ **Testes unitários** (pytest, `app_final/tests/`): detector com bordas sintéticas em
  posição sub-pixel conhecida (erro máximo medido: **0,015 px** numa borda ideal; 0,003 px após DM-010),
  monotonicidade, limiar, passo, ruído, preenchimento de lacunas; análise modal com sinais
  sintéticos (frequência com subamostragem, EVR, forma senoidal, R²). 25 testes.
- ✅ **Bugs corrigidos:**
  - ✅ **B-11:** a FFT agora usa a taxa de amostragem efetiva, medida pelos instantes da
    matriz (`fps/taxa`), em vez do fps do vídeo. Coberto por teste com taxa 1, 2 e 5.
  - ✅ **B-12:** `tools.py` não chama mais o Tkinter; o status vai por um callback
    (`status_cb`) e a GUI só é tocada via `janela.after`.
  - ✅ **B-13:** cada gráfico roda isolado; as falhas são devolvidas em `resultado['erros']` e
    aparecem no aviso final da GUI, junto com o resumo (f, EVR, R², tempo) de cada vídeo.
- ✅ `ler_vibracoes` devolve um dicionário de resultados (parâmetros efetivos, fonte do fps,
  números, matriz, tempos por etapa, erros) — base para a varredura da Fase 4.
- ✅ **Itens de rigor desta fase** (2026-11-26; referência regravada de propósito — ver
  [decisões metodológicas](docs/decisoes_metodologicas.md) DM-003 a DM-008): janela de Hann +
  interpolação do pico, `detrend`, amplitude pela envoltória no trecho ativo, convenção de
  sinal (bug: o sinal era decidido por arredondamento), MAC com geometria real (API pronta,
  falta a geometria da viga), diagnóstico de cintilação. 46 testes.
  Caso de referência agora: **f = 44,768 Hz** (antes 44,874; −0,45·Δf) · EVR 99,961 % ·
  forma máx. 7,494 px (antes 7,686) · sem cintilação (SNR 0 dB) · 15,2 s.
  Após DM-010 (2026-11-30, blur em float): f igual (Δ < 1e-5 Hz) · EVR 99,964 % · forma Δ ≤ 0,0007 px.
- ⬜ **Pendente do usuário:** vão `L`, posição do segmento filmado (`x0`) e altura da viga
  (escala mm/px) de cada ensaio, para calcular o MAC (DM-007).

## Fase 2 — Velocidade ✅

Linha de base (2026-11-25, `benchmark.py -n 3`, caso de referência, 1863 frames):
**15,0 s no total**.

| Etapa | Tempo | % |
|---|---:|---:|
| Detecção de borda | 5,00 s | 33 % |
| Exportar `dados_vibracao.csv` (formato longo) | 4,44 s | 30 % |
| Exportar `matriz_deslocamentos.csv` | 1,58 s | 11 % |
| Gravar `proc_*.jpg` | 1,28 s | 9 % |
| `to_dataframe()` (chamado 3×; só 1 medido aqui) | 0,61 s | 4 % |
| Leitura do vídeo | 0,53 s | 4 % |
| Forma modal + FFT (SVD 2×) | 0,85 s | 6 % |
| Demais | 0,66 s | 4 % |

Perfil anterior com cProfile (2026-11-18, `1a freq.mp4`, taxa 5, ROI = frame inteiro, 71 s):
CSV longo 30 %, detecção 29 % (laço Python 11 s + Sobel 5 s), leitura 8 % (decodifica até os
frames descartados), CSV da matriz 8 %, JPGs 7 %, `to_dataframe()` 6 %.

Causas principais: o CSV longo tem ~600 mil linhas (1863 × 336) e repete a lista de frames
inválidos como texto em cada linha; o detector percorre colunas e pixels em Python.

Otimizações feitas (2026-11-28), todas com resultado **idêntico** (regressão rtol 1e-6 e
testes de equivalência contra a implementação original em `tests/implementacao_referencia.py`):

- ✅ **Detector vetorizado** (`EdgeDetector.detect_arrays`): máscara de máximos locais e
  primeira ocorrência por coluna com `argmax`, parábola vetorizada; Sobel em `int16` (valores
  inteiros ≤ 1020, idênticos aos de `float64`). 5,28 → 0,92 s.
- ✅ **Série temporal em matriz densa** com cache (`to_dataframe()` montado uma vez);
  `frames_invalidos` saiu do CSV longo para `resumo_colunas.csv`.
- ✅ **CSV longo opcional** (`salvar_csv_longo`, desligado por padrão; 4,4 s). Matriz gravada
  com `to_csv(sep=';')` + troca do ponto (mesmo arquivo, 1,5× mais rápido).
- ✅ **Leitura:** `cap.grab()` nos frames descartados (corte inicial e subamostragem); brilho
  médio com `cv2.mean`. Teste de fumaça (taxa 5): 53 → 16 s.
- ✅ **Visualizações amostradas:** 1 JPG a cada 100 frames processados
  (`intervalo_visualizacao`), nomeados pelo frame (`proc_f000123.jpg`).
- ✅ **SVD uma vez só** (cache das últimas 3 decomposições) e gráficos HTML compartilhando um
  único `plotly.min.js` na pasta (antes, 4,8 MB embutidos em cada HTML).

| Etapa | Antes | Depois |
|---|---:|---:|
| Detecção de borda | 5,28 s | 0,92 s |
| CSV longo | 4,41 s | 0 (opcional) |
| CSV da matriz | 1,58 s | 0,69 s |
| JPGs | 1,28 s | 0,04 s |
| Leitura | 0,53 s | 0,41 s |
| FFT + forma modal | 0,96 s | 0,41 s |
| **Total** | **15,15 s** | **2,81 s** (5,4×) |

Pendente:

- ⬜ **Paralelismo:** processar vídeos em processos separados (`multiprocessing`). Fica para
  junto da CLI (Fase 3) e do motor de varredura (Fase 4), onde é essencial; na GUI os vídeos
  continuam em sequência.
- ⬜ Detecção restrita a uma faixa em torno da borda do frame anterior (ganho estimado
  pequeno agora: ~0,5 ms/frame no total; muda resultados se a faixa cortar a borda — exige
  cuidado).

Meta (< 3 s no caso de referência) **atingida**.

## Fase 3 — Parâmetros na interface 🔜

Correções pré-MVP trazidas pelos vídeos novos (2026-11-28, ensaio Sony de 06/07):

- ✅ **Ler o fps real dos metadados** (2026-12-01): com o campo FPS vazio, usa o `captureFps` do
  XML da Sony (`fonte_fps = 'XML da câmera'`); avisos quando o fps usado diverge do arquivo ou do
  XML (aparecem no resumo final da interface e no `metadados.json`).
- ✅ **Blur e Sobel em ponto flutuante** (2026-11-30, DM-010): o blur em uint8 arredondava a imagem
  suavizada e o erro subpixel crescia com a largura da borda em px (até 0,25–0,34 px com borrão
  σ = 3 px), o que contaminaria a análise de resolução. Agora 0,03–0,08 px; referência regravada.
- ⬜ **Decodificação 4K é o novo gargalo** (22,7 ms/frame contra ~0,2 ms da Basler): avaliar
  decodificação por hardware (`CAP_PROP_HW_ACCELERATION`), ler com FFmpeg já recortando a ROI
  (`-vf crop`) e em escala de cinza, e paralelizar por vídeo.
- ✅ **Aviso de aliasing** (2026-12-01): `sma.prever_aliasing` — supondo viga biapoiada, onde os
  modos 2 e 3 (n²·f₁) aparecem dobrados; vai para `resultado['aliasing']` e para os avisos do
  resumo final. Falta: permitir informar a faixa de frequências esperada (hoje parte de f₁ medida).
- ⬜ **Inventário automático** de uma pasta de vídeos (já existe `inventario_videos.py`, agora
  com leitura dos metadados por quadro via ExifTool) como primeira etapa da análise em lote.
- ⬜ **Exposição por quadro como dado de entrada:** usar o tempo de exposição de cada quadro
  (metadados Sony) para corrigir a atenuação por integração temporal (amplitude × sinc(f·T_exp),
  −4,5 % a 20 Hz com 1/120 s) e para registrar ganho/obturador por quadro no resultado.
- ⬜ **FPS efetivo do dia 2:** evidência (cintilação a 0,2754 ciclo/frame) de que a Basler gravou
  a ~435,7 fps e não 440 — erro de ~1 % nas frequências do dia 2. Confirmar com o parceiro
  (formulário) antes de regravar a referência.

- 🟡 **Expor os parâmetros do detector** (2026-11-28): método, passo entre colunas, limiar do
  Sobel e limiares do Canny já estão na interface (painel "Detecção de borda") e em
  `ler_vibracoes(detector=...)`, registrados em `resultado['detector']`. Faltam: kernel e sigma
  do blur, `ksize` do Sobel, janela e ordem do Savitzky-Golay.
- ✅ **Detector Canny como opção** (implementado em 2026-11-28, DM-009), com **limiar baixo e limiar
  alto**: o Canny localiza a borda (histerese com os dois limiares) e a interpolação
  parabólica no |gradiente| refina a posição para sub-pixel. O detector Sobel atual continua
  disponível. Seletor de detector na interface: `Sobel + parábola` · `Canny + parábola` ·
  `Canny puro (1 px)`. Ter os três permite medir no artigo quanto o refinamento sub-pixel
  contribui para o erro (ver [rigor §7](docs/rigor_metodologico.md#7-detector-de-borda-sobel--canny)).
- ✅ **Resolução** (2026-11-30, DM-011): `fator_reducao` em `ler_vibracoes` (`cv2.resize`,
  `INTER_AREA`, coordenadas de volta em pixels originais, escala calibrada na resolução cheia),
  campo na interface e `varredura_resolucao.py` (tabela por fator: frequência, EVR, MAC teórico
  e contra o fator 1, amplitude em px, colunas, taxa de detecção). Script dos clipes Sony:
  `rodar_varredura_sony.sh`.
- ⬜ Escolha da pasta de saída (hoje fixa em `./frames_saida`).
- ⬜ Salvar e carregar **presets** de parâmetros (JSON).
- ✅ `metadados.json` por execução (2026-12-01): parâmetros, fps e sua fonte, escala, hash do commit,
  versões das bibliotecas, tempo de processamento.
- ⬜ Separar a lógica da GUI: uma CLI (`python -m app_final.cli video.mp4 --params p.json`)
  que a GUI e a varredura reutilizam.

### Design (baixa prioridade)
- ⬜ Layout em abas (Entrada · Detecção · Calibração · Saída), barra de progresso real
  (frames processados / total), preview da detecção de borda ao vivo sobre o 1º frame,
  resumo dos resultados (frequência, EVR, R²/MAC) na própria janela.

## Fase 4 — Análise de sensibilidade automática 🟡 (objetivo final)

- ⬜ **Referência "viga perfeita":**
  - gerador de **vídeo sintético** de viga com deslocamento conhecido (erro absoluto exato);
  - frequência do **acelerômetro** e modelo analítico Euler-Bernoulli para os vídeos reais.
- ⬜ **Métricas de erro:** erro relativo da frequência, **MAC** da forma modal, RMSE do
  deslocamento (sintético), EVR, % de pontos interpolados, tempo de processamento.
- 🟡 **Motor de varredura** (2026-12-01: feito para a resolução — `varredura_resolucao.py`, 9 clipes Sony, métricas sem suavização; falta a grade com os limiares): grade fatorial (resolução × limiar baixo × limiar alto) e
  amostragem Latin Hypercube para mais parâmetros; cache de resultados (não reprocessar
  combinações já feitas); execução paralela; tabela consolidada `resultados.csv`.
- 🟡 **Plotagem automática** (2026-12-01: `figuras_artigo.py`, Figs. 1–6, e `validacao_fisica.py`, Fig. 7; faltam barras entre tomadas e mapas de calor): erro × parâmetro (com barras de erro entre tomadas), mapas de
  calor de erro para pares de parâmetros, superfície de erro, região ótima destacada.
- ⬜ **Sensibilidade global:** índices de Sobol / Morris (`SALib`) para ranquear a influência
  de cada parâmetro.
- ⬜ Aba "Sensibilidade" na GUI para configurar faixas e disparar a varredura.

## Rigor metodológico (transversal) ⬜

Itens que fortalecem o artigo. Cada um indica em que fase entra; a justificativa completa
está em [docs/rigor_metodologico.md](docs/rigor_metodologico.md) (§ entre parênteses).

### Referência e métricas
- ⬜ **Vídeo sintético** de viga com deslocamento conhecido como "viga perfeita" — erro
  absoluto exato (§1) · *Fase 4*
- ⬜ **Acelerômetro + modelo Euler-Bernoulli** como referências dos vídeos reais (§1) · *Fase 4*
- 🟡 **MAC** da forma modal, além do R² (§2) · *Fase 1* — implementado (DM-007); falta a
  geometria da viga. No caso de referência o R² livre é 0,9999: quase não discrimina
- 🟡 **Ajuste teórico com `L` e origem fixos** (§2) · *Fase 1* — implementado junto com o MAC;
  mesma pendência
- ⬜ Métricas de qualidade por execução: EVR, SNR do pico, % de pontos interpolados (§2) · *Fase 3*
- 🟡 **Métricas sem suavização para SHM** (D-079, 2026-11-30): o Savitzky-Golay da forma (janela
  fixa de 51 colunas = 4,9 mm em resolução cheia, 155 mm com redução 32×) e o MAC escondem
  diferenças locais — justamente o que a detecção de dano precisa. A varredura já usa forma
  bruta, diferença RMS/máxima, ruído por metades do registro, resíduo por coluna e ruído de
  curvatura. ✅ SG removido do pipeline inteiro (DM-013, 2026-12-01). Falta: reportar resolução
  espacial efetiva (blur 5×5 · r, passo 2·r).
- ⬜ **Teste de dano sintético**: implantar uma anomalia local conhecida (degrau ou mudança de
  curvatura) nos quadros e medir, por resolução, se a forma bruta e a curvatura a detectam —
  é o teste que responde se o processamento apaga falhas · *Fase 4*
- ⬜ **Falsas bordas com ganho alto (B-16)**: o detector pega o 1º máximo acima do limiar de cima
  para baixo; em resolução cheia com ganho de 19–21 dB, o ruído do fundo passa do limiar 30 e
  gera detecções espúrias (EVR 90,6 → 18 % ao subir o topo da ROI). Avaliar limiar relativo ao
  ruído medido do fundo ou escolher o máximo de maior gradiente perto da posição anterior

### Processamento de sinal
- ✅ **Janela de Hann + interpolação do pico** da FFT; Δf reportado (DM-003) — erro máx.
  0,016·Δf (antes 0,5·Δf)
- ✅ **Remover tendência linear** (`detrend`) antes da SVD/FFT (DM-004)
- 🟡 **Aliasing** da subamostragem: eixo corrigido (B-11); falta a discussão no texto e,
  opcionalmente, filtro anti-aliasing temporal antes de subamostrar (§3) · *texto / Fase 3*
- ⬜ Deixar explícito que, com shaker, o pico é a **frequência de excitação**; para a natural,
  usar decaimento livre ou varredura (§3) · *texto* — **os vídeos já têm decaimento livre**,
  ver o item abaixo
- ⬜ **Segmentar o registro e analisar o decaimento livre** (§9) · *próxima, Fase 3*. Também
  reduz o tempo: só os trechos úteis passam pela detecção; para achar os trechos sem decodificar
  o 4K inteiro, usar a **trilha de áudio** da Sony (o shaker é audível; ligar/desligar marca as
  fases) ou uma passada rápida em baixa resolução. Os
  ensaios têm repouso → vibração forçada → **decaimento livre** → repouso (no caso de
  referência: 0–1,4 s, 1,4–2,8 s, 2,8–3,5 s, 3,5–4,2 s). Detectar os trechos pela
  envoltória; no forçado, frequência de excitação e amplitude; no **livre, frequência
  natural amortecida e razão de amortecimento** (decremento logarítmico ou ajuste
  exponencial); nos de repouso, **piso de ruído**. Resolve a questão forçada × natural com os
  vídeos que já existem.
- ✅ **Cintilação da iluminação** (DM-008): diagnóstico automático a cada execução; caso de
  referência sem cintilação
- ✅ **Amplitude da forma modal** (DM-005): mediana da envoltória de Hilbert no trecho ativo;
  o RMS global diluía a amplitude (55 %) porque os ensaios não são estacionários
- ✅ **FPS do contêiner não é confiável**: todos os vídeos MP4 declaram 200 fps, mas os
  ensaios foram gravados a 440 fps. O resultado agora registra `fonte_fps`; o fps manual é
  obrigatório nesses vídeos (§3)

### Desenho do experimento
- ⬜ **Protocolo definido antes de rodar**: parâmetros, faixas, métricas e critério de "ótimo" (§4) · *Fase 4*
- ⬜ **Fatorial** (resolução × limiar baixo × limiar alto) + **Sobol/Morris** com LHS (§4) · *Fase 4*
- ⬜ **Iluminação como fator principal** (§4, §10): o ensaio de 06/07 varia sem/média/alta luz em
  cada excitação e enquadramento. **Prioridade do usuário: é o argumento de pesquisa mais
  forte.** Cuidado: com exposição automática, a luz mudou junto abertura, ganho e obturador —
  analisar com essas grandezas por quadro como covariáveis · *Fase 4*
- ⬜ **Comparação entre câmeras** (possibilidade registrada pelo usuário): Basler industrial
  (obturador global, 640×480, ~436 fps) × Sony de vídeo (obturador de cortina, 4K, 119,88 fps,
  exposição automática), na mesma viga · *Fase 4 / artigo*
- ⬜ **Repetições**: média ± desvio e IC entre as 2 tomadas × 6 posições; ANOVA com tamanho de efeito (§4, §8) · *Fase 4*
- ✅ **Resolução física × digital** (2026-12-01, DM-012): pares aberto × zoom da Sony (zoom óptico, ≈ 5,1–5,3×; D-074) contra `cv2.resize`; na mesma escala, o aberto real teve ruído 3,8–9,4× maior e não achou o modo em 2 de 3 tomadas — a redução digital é otimista. As distâncias da Basler ficaram de fora (D-069)
- ⬜ **Parâmetros em unidades físicas ou normalizadas** ao reduzir a resolução (passo em mm,
  limiares relativos ao contraste), para não confundir efeitos (§8) · *Fase 3*
- ⬜ **Correlação espacial entre colunas** (§8): o blur 5×5 e o Sobel misturam colunas vizinhas,
  então pontos a cada 2 px não são independentes; considerar na estatística (graus de
  liberdade, MAC) e no `step` mínimo · *Fase 4*
- ⬜ **Custo computacional como resposta**: fronteira de Pareto erro × tempo (§8) · *Fase 4*

### Incertezas e fontes de erro
- ⬜ **Propagar incerteza da escala** mm/px (§5) · *Fase 3*
- ⬜ **Perspectiva/distorção de lente**: calibração com tabuleiro ou justificativa (§5) · *ensaios*
- ⬜ **Critério de exclusão de colunas** por confiabilidade, reportando quantas saíram (§5) · *Fase 3*
- ⬜ Medir o **viés sub-pixel** (*pixel-locking*) com o sintético (§5) · *Fase 4* — primeira
  medida (borda ideal, sem ruído/borrão): ≤ 0,015 px; após DM-010, ≤ 0,003 px e 0,03–0,08 px com
  borrão σ = 1–3 px; falta com compressão
- ⬜ **Movimento da câmera/tripé**: subtrair o deslocamento de uma referência fixa da cena (§8) · *Fase 3*
- ⬜ **Borrão de movimento**: comparar velocidade da viga × tempo de exposição (1876 µs) (§8) · *texto*
- ⬜ **Obturador de cortina (rolling shutter)** da Sony: cada linha é de um instante diferente;
  estimar o efeito na borda e citar (§8) · *texto*
- ⬜ **Estabilização eletrônica** e correção de distorção da câmera: confirmar desligadas
  (formulário) — se ligadas, a medição de deslocamento é inválida · *ensaios*
- ⬜ **Compressão do vídeo** (H.264 com perdas) como fonte de erro sub-pixel (§8) · *ensaios / Fase 4*
- ⬜ **Piso de ruído do método** (§8) · *Fase 1/2* — não precisa de ensaio novo: os trechos de
  repouso do início e do fim de cada vídeo servem. Primeira leitura no caso de referência:
  envoltória ~0,08 px na viga parada

### Validação com o acelerômetro (§11)
- ⬜ Obter os dados do acelerômetro (formato a descobrir) e sincronizar com o vídeo, que
  começaram a gravar em instantes diferentes. Para **frequência** não é preciso sincronizar
  (compara-se espectro com espectro). Para **amplitude e fase**: alinhar por correlação cruzada
  da envoltória (os instantes em que o shaker liga e desliga aparecem nos dois sinais) e refinar
  pela correlação dos próprios sinais. Nos próximos ensaios: um evento comum registrado pelos
  dois (batida na bancada, LED ligado a um canal do sistema de aquisição) · *Fase 4*

### Reprodutibilidade
- ✅ `metadados.json` por execução (parâmetros, fps, escala, commit, versões, tempo) (§6) · *Fase 3* — feito 2026-12-01
- ⬜ Versões fixadas, tag do commit do artigo, script único das figuras, dados com DOI (§6) · *Fase 5*

## Fase 5 — Artigo 🔜

- ✅ Documentação acadêmica paralela iniciada em `docs/artigo/` (2026-11-28): seções 0–7 e
  referências, com o que já foi feito e `[PENDENTE: …]` no que falta. Atualizar a cada fase.

- 🟡 Script único que regenera as figuras e tabelas do artigo (`figuras_artigo.py` + `validacao_fisica.py`; dados versionados em `docs/artigo/dados/`).
- ⬜ Fixar versões das dependências e marcar o commit usado (tag `v1.0-artigo`).
- ⬜ Publicar dados (Zenodo, com DOI) e citar código e dados.
- ⬜ Fechar os itens pendentes de **Rigor metodológico** acima.

## Ideias futuras

- **Monitoramento contínuo (SHM de verdade).** Câmera fixa filmando a estrutura de tempos em
  tempos (ex.: 30 s a cada 10 min, por dias), sob excitação ambiente ou com um impulso
  padronizado, e o app rodando em lote: série temporal de frequência natural, amortecimento e
  forma modal, junto com temperatura e umidade. Resultados possíveis: (1) a variação "normal"
  da frequência com a temperatura (linha de base); (2) detecção de dano como desvio dessa
  linha de base (afrouxar um parafuso do apoio, adicionar massa, fazer um corte); (3) a deriva
  do próprio método (câmera, luz, foco) ao longo do tempo, como medida de robustez. Exige
  processamento em lote, separação das fases, compensação do movimento da câmera e da
  variação de luz ao longo do dia, e um modelo frequência × temperatura para separar efeito
  ambiental de dano.

- **Comparação de métodos de identificação modal (candidato a outro artigo).** Nos mesmos
  vídeos, comparar: (1) SVD espaço-tempo + FFT (método original do app); (2) o mesmo com
  passa-alta de 2 Hz antes da SVD (corrige a deriva lenta que excluiu o C1320, artigo §5.5.4);
  (3) FDD; (4) SSI-COV. Critério fixado antes: f₁ × FRF da mesma tomada, estabilidade de f₁ e
  MAC ao longo de *r*, taxa de identificação (inclusive C1320). Hipótese: com um modo só, f₁
  empata dentro de Δf; a diferença está na robustez. Origem: reunião de 02/12 e D-118/D-119
  (o artigo do ICOVP adotou o FDD sem essa comparação).
- Modos superiores (`find_peaks` no espectro, componentes 2..k da SVD). Com 119,88 fps o 2º
  modo (~72–84 Hz) aparece dobrado em ~36–48 Hz; a 240 fps fica abaixo de Nyquist.
- Estimativa de amortecimento (meia potência ou decaimento livre).
- Curvatura modal para localização de dano (sensível a ruído; exige suavização robusta).
- Fluxo óptico denso (Farnebäck) ou correlação de imagem (DIC) como alternativas à detecção
  de borda.
