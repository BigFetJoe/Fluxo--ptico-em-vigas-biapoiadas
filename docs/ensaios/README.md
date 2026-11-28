# Ensaios

Anotações de gravação de cada ensaio. Os vídeos ficam **fora** do repositório (raiz do
projeto, pastas `vídeos*/`); aqui ficam só os metadados, que o artigo precisa citar.

| Ensaio | Arquivo | Situação |
|---|---|---|
| Dia 2 | [dia2_ordem_de_gravacao.txt](dia2_ordem_de_gravacao.txt) | fps 440, exposição 1876 µs, 6 posições (shaker/centro × 290/215/155 cm) |
| Dia 3 | — | `setup gravação 3.txt` original está **vazio**: setup não registrado |
| Exemplos para reunião | — | sem anotações; os MP4 declaram 200 fps (fps real desconhecido) |
| 2026-07-06 (Sony PXW-Z200) | [2026-07-06_sony_ficha.md](2026-07-06_sony_ficha.md), [inventário](2026-07-06_sony_inventario.csv) | 4K a 119,88 fps; fatorial excitação × iluminação × enquadramento × posição; formulário pendente |

## Ficha de ensaio (preencher para cada gravação nova)

Copie para `diaN_ficha.md`. Cada campo responde a uma pergunta que um revisor faria ou que
o processamento precisa.

```
Data:
Câmera / lente:                        (modelo, distância focal)
Resolução gravada (px):                (largura × altura)
FPS real da câmera:                    (o MP4 pode declarar outro valor!)
Tempo de exposição (µs):               (borrão de movimento)
Formato / codec / taxa de bits:        (compressão com perdas afeta o sub-pixel)
Iluminação:                            (tipo de lâmpada; LED DC ou ligada à rede 60 Hz?)
Viga: material, vão L entre apoios (mm), seção b × h (mm), E, ρ (se conhecidos)
Apoios: tipo (biapoiada? como os apoios foram feitos)
Excitação: shaker (posição, frequência, amplitude/ganho), impacto, livre...
Acelerômetro: modelo, posição (mm do apoio esquerdo), taxa de aquisição, arquivo dos dados
Para cada vídeo:
  arquivo | posição da câmera (distância, ângulo) | trecho do vão filmado (mm a mm do apoio
  esquerdo) | frequência de excitação | observações (ex.: shaker desligado aos X s)
Régua/alvo de calibração na cena?      (sim/não; dimensões)
Referência fixa na cena?               (para medir/subtrair o movimento da câmera)
Vídeo com a viga parada?               (piso de ruído)
```
