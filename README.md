# Fluxo óptico em vigas biapoiadas

**Monitoramento de integridade estrutural (SHM) de vigas por visão computacional.**

Aplicativo de pesquisa que extrai a vibração de uma viga biapoiada a partir de vídeo de alta
velocidade e estima seus parâmetros modais — **frequência natural** e **forma modal** — sem
sensores de contato. Os resultados são validados contra acelerômetros.

O projeto é a base de um artigo de **análise de sensibilidade**: como os parâmetros de
processamento (resolução, limiares de detecção de borda, taxa de amostragem, ROI…) afetam o
erro das grandezas modais estimadas. Veja o [ROADMAP](ROADMAP.md).

---

## Como funciona

```
vídeo ──► recorte da ROI ──► borda superior sub-pixel ──► matriz espaço-tempo Y(t, x)
                             (Sobel-Y + interpolação       (deslocamento em mm,
                              parabólica, por coluna)        lacunas interpoladas)
                                                                    │
                                                                   SVD
                                                ┌───────────────────┴───────────────────┐
                                           U[:,0] (tempo)                          Vt[0,:] (espaço)
                                                │                                       │
                                               FFT                  ajuste (sem suavização, DM-013)
                                                │                           A·sin(πx/L+φ)+C  (R²)
                                     frequência fundamental                       forma modal
```

1. **Detecção de borda** — para cada coluna da ROI, o gradiente vertical (Sobel-Y sobre
   imagem suavizada) é limiarizado; o primeiro pico local é a borda superior da viga, refinada
   para precisão sub-pixel por interpolação parabólica.
2. **Série temporal** — os pontos de cada coluna formam uma série no tempo; frames sem
   detecção são preenchidos (spline cúbica), a média temporal é subtraída (deslocamento) e o
   resultado é convertido para mm com um fator de escala calibrado por uma altura conhecida.
3. **Análise modal** — a SVD da matriz `Y` separa o movimento estrutural dominante do ruído.
   O 1º vetor singular temporal alimenta a FFT; o 1º vetor espacial é a forma modal, comparada
   ao 1º modo teórico de uma viga biapoiada.
4. **Saída** — por vídeo, em `frames_saida/<nome_do_vídeo>/`:
   - `matriz_deslocamentos.csv` — matriz tempo × posição (deslocamento em mm, ou px sem escala);
   - `resumo_colunas.csv` — confiabilidade e frames com falha de detecção de cada coluna;
   - `dados_vibracao.csv` — formato longo, **opcional** (`salvar_csv_longo=True`; grande e lento);
   - gráficos HTML interativos (integridade, espectro FFT, forma modal) + `plotly.min.js`
     (os HTML precisam dele na mesma pasta; funcionam sem internet);
   - `forma_modal_deslocamento_max.xlsx`;
   - imagens de verificação: `frame_maior_deflexao.jpg` e `proc_fNNNNNN.jpg` a cada 100 frames.

   Caso de referência (1863 frames): **~2,8 s** de processamento.

Detalhes de arquitetura em [docs/arquitetura.md](docs/arquitetura.md).

## Instalação

Requer Python 3.10+.

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Uso

### Interface gráfica

Rode de dentro de `app_final/` (os módulos se importam pelo nome e a saída vai para
`./frames_saida`):

```powershell
cd app_final
..\.venv\Scripts\python main.py
```

Na janela:

| Campo | Significado |
|---|---|
| Vídeo(s) | Um ou mais vídeos; cada um é processado e salvo em sua própria subpasta |
| Taxa de extração | Processa 1 a cada *N* frames (1 = todos) |
| FPS | FPS real da câmera (padrão 440). Vazio = lê do arquivo. **Essencial para o eixo de frequência** |
| Corte inicial | Segundos iniciais descartados (transientes, mão do operador) |
| ROI | Região da viga, em **% do frame** (x1, x2, y1, y2), com preview |
| Escala | Região de altura conhecida da viga (mm) para o fator mm/px, com preview |

> ⚠️ Cada execução **apaga** a subpasta de saída do vídeo antes de começar.

> ⚠️ Os vídeos MP4 do projeto declaram 200 fps no arquivo, mas foram gravados a 440 fps.
> Deixar o campo FPS vazio nesses vídeos dá frequências erradas.

## Testes e desempenho

Instale as dependências de desenvolvimento (`pytest`):

```powershell
.venv\Scripts\pip install -r requirements-dev.txt
```

Todos os comandos abaixo rodam de dentro de `app_final/`.

| Comando | O que faz | Tempo |
|---|---|---|
| `..\.venv\Scripts\python -X utf8 -m pytest -m "not lento"` | Testes unitários: detector com bordas sintéticas sub-pixel, análise modal com sinais sintéticos | ~2 s |
| `..\.venv\Scripts\python -X utf8 -m pytest` | Os unitários + regressão ponta a ponta | ~20 s |
| `..\.venv\Scripts\python -X utf8 regressao.py` | Compara o pipeline com os valores de ouro (`tests/referencia_regressao.json`) | ~15 s |
| `..\.venv\Scripts\python -X utf8 benchmark.py -n 3` | Tempo por etapa (mediana de 3); `--registrar --nota "..."` grava em `benchmarks/historico.csv` | ~45 s |
| `..\.venv\Scripts\python -X utf8 test_headless.py` | Teste de fumaça com `1a freq.mp4` | ~1 min |

**Regra para mudanças no código:** `regressao.py` tem de passar. Se a mudança alterar os
resultados de propósito (ex.: um método novo), regrave a referência com
`regressao.py --gravar` e explique o motivo no commit.

Os testes de regressão e de fumaça usam vídeos que ficam fora do repositório (raiz do
projeto); sem eles, são pulados.

## Estrutura do repositório

```
app_final/                  aplicativo
  main.py                   entrada Tkinter, orquestração, thread de processamento
  widgets.py                componentes de interface (ROI, escala, campos)
  tools.py                  laço de leitura do vídeo, I/O, calibração de escala
  data_extraction.py        detector de borda sub-pixel e série temporal
  structural_modal_analysis.py  SVD, FFT, forma modal, ajuste teórico
  data_visualization.py     gráficos Plotly e exportação XLSX
  regressao.py              teste de regressão numérica (valores de ouro)
  benchmark.py              tempo por etapa do pipeline
  test_headless.py          teste de fumaça
  tests/                    testes pytest + referência da regressão
benchmarks/historico.csv    histórico de desempenho por commit
docs/                       arquitetura, rigor metodológico e decisões metodológicas (DM-NNN)
  artigo/                   documentação acadêmica: o projeto escrito como artigo (em construção)
  ensaios/                  fichas e inventários dos ensaios
ROADMAP.md                  plano de desenvolvimento
requirements.txt            dependências (requirements-dev.txt: + pytest)
```

Vídeos e resultados **não** são versionados (são grandes): ficam fora deste repositório.

## Dados experimentais

Gravações com câmera Basler acA640-750uc a 440 fps, viga excitada por shaker, em três
distâncias da câmera (155, 215 e 290 cm) e dois enquadramentos (shaker e centro do vão).

## Estado

Pipeline funcional de ponta a ponta. Limitações conhecidas e próximos passos no
[ROADMAP](ROADMAP.md).
