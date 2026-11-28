# 4. Ensaios

## 4.1 Viga e excitação

Uma mesma viga [PENDENTE: material, seção, vão *L*, massa, condição dos apoios] foi montada
sobre dois apoios e excitada por um excitador eletrodinâmico (Brüel & Kjær, Type 4809) ligado
à viga por uma haste. Um acelerômetro [PENDENTE: modelo, massa, posição] foi fixado sobre a
viga como referência. [PENDENTE: sistema de aquisição, taxa de amostragem, formato dos dados.]

## 4.2 Ensaio com câmera industrial (dia 2)

Câmera Basler acA640-750uc, resolução 672×512 px, taxa nominal de 440 quadros/s, exposição de
1876 µs. Seis posições de câmera: três distâncias à viga (155, 215 e 290 cm) × dois
enquadramentos (região do excitador e centro do vão), duas tomadas cada. Os arquivos MP4
declaram 200 quadros/s, diferente da taxa de captura. Um pico de cintilação a 0,2754 ciclo por
quadro no brilho do fundo de um dos vídeos só é compatível com 120 Hz amostrados a cerca de
435,7 quadros/s, o que sugere taxa efetiva ligeiramente inferior à nominal.
[PENDENTE: confirmar a taxa efetiva e a frequência de excitação deste ensaio.]

O registro de referência (`pos 5 (1)`, 1863 quadros) contém quatro trechos: repouso
(0–1,4 s), vibração forçada (1,4–2,8 s), vibração livre (2,8–3,5 s) e repouso (3,5–4,2 s).

## 4.3 Ensaio com câmera de vídeo 4K (06/07/2026)

Câmera Sony PXW-Z200, 3840×2160 px a 119,88 quadros/s, H.264 (AVC, 8 bits, 200 Mbit/s), em
tripé. Os clipes seguem um planejamento fatorial, registrado em cartões filmados no início de
cada clipe:

| Fator | Níveis |
|---|---|
| Excitação | senoidal em 20 Hz (1º modo); ruído branco; "pontual" [PENDENTE: definição] |
| Iluminação (refletor LED) | sem; média; alta |
| Enquadramento | aberto (vão inteiro); aproximado (zoom) |
| Posição | "Pos 8"; "Pos 17"; não indicada [PENDENTE: significado] |

Foram registrados 38 clipes de 3 a 93 s (lista em `docs/ensaios/2026-07-06_sony_ficha.md`).

**Exposição automática.** Os metadados por quadro (lidos com ExifTool) mostram que abertura,
ganho e, em parte dos clipes, o tempo de exposição foram ajustados automaticamente pela
câmera conforme a iluminação: no enquadramento aberto, f/2,8 com ganho de 14 dB sem luz e
f/4,4–7,3 com ganho nulo com luz; no aproximado, ganho variando entre 17 e 21 dB durante os
clipes sem luz e exposição variando entre 1/205 e 1/356 s durante os clipes com luz alta; nos
demais, exposição de 1/120 s, igual ao período de quadro. [PENDENTE: estabilização de imagem,
foco e distância focal — formulário enviado ao responsável pela filmagem.]
