# Resumo (rascunho)

Base: rascunho anterior desta pasta + resumo do coautor (`resumo2_final.docx`, recebido em
2026-11-30), cuja **cadeia causal** (iluminação → contraste e ruído; relação pixel-milímetro →
pixels por deslocamento; juntas → incerteza subpixel → parâmetros modais) e cuja **motivação de
campo** (enquadrar a estrutura inteira × aproximar com zoom) foram adotadas. Onde o resumo do
coautor diverge das decisões deste projeto, valem as decisões (D-080): ver
`claude_workspace/reference/resumo_coautor_comparacao.md`.

**Título proposto:** Sensibilidade da análise modal por vídeo à resolução espacial e à
iluminação: redução digital de resolução validada por zoom óptico

## Resumo

A extração de parâmetros modais a partir de vídeo depende da qualidade do sinal de deslocamento
obtido no processamento das imagens. Dois fatores de aquisição atuam na mesma cadeia causal: a
iluminação define o contraste da borda da estrutura e, com exposição automática, o ganho e o
ruído do sensor; a relação pixel-milímetro define quantos pixels o deslocamento ocupa na imagem.
Juntos, eles determinam a relação sinal-ruído da borda detectada e a incerteza da sua posição
subpixel, que se propagam às séries de deslocamento e aos parâmetros modais. Este trabalho
quantifica a sensibilidade da frequência fundamental e da forma do primeiro modo à resolução
espacial e à iluminação. Uma viga de aço biapoiada (vão de 840 mm, seção de 24 mm × 5,6 mm),
excitada por um excitador eletrodinâmico com sinal senoidal e com ruído branco, foi filmada por
uma câmera Sony PXW-Z200 em 4K a 119,88 quadros/s, em três níveis de iluminação e dois
enquadramentos obtidos por zoom óptico: o vão inteiro e um trecho central de cerca de 180 mm,
com 5,1 a 5,3 vezes mais pixels por milímetro. A borda superior da viga é localizada com
precisão subpixel em cada coluna da imagem, e a frequência e a forma são obtidas pela
decomposição em valores singulares da matriz de deslocamentos espaço-tempo. A resolução foi
reduzida digitalmente, por média de área, por fatores de 1 a 96, e a redução foi validada
comparando o enquadramento aproximado reduzido ao enquadramento aberto. A forma é avaliada sem
suavização — diferença ponto a ponto, ruído entre metades do registro e ruído de curvatura —,
porque o MAC e a suavização espacial ocultam diferenças locais, justamente as que interessam à
detecção de dano. [PENDENTE: resultados da 2ª varredura (D-079) — fator de redução até o qual
frequência, forma e curvatura se mantêm, expresso também em amplitude em pixels; efeito da
iluminação; resultado da validação física.]

**Palavras-chave:** medição de vibração por vídeo; detecção de borda subpixel; resolução
espacial; iluminação; análise de sensibilidade; monitoramento de integridade estrutural.

## Abstract (tradução de trabalho)

**Title:** Sensitivity of Video-Based Modal Analysis to Spatial Resolution and Illumination:
Digital Downsampling Validated by Optical Zoom

Extracting modal parameters from video depends on the quality of the displacement signal
obtained in image processing. Two acquisition factors act along the same causal chain:
illumination sets the contrast of the structure's edge and, under automatic exposure, the sensor
gain and noise; the pixel-to-millimeter ratio sets how many pixels the displacement spans in the
image. Together they determine the signal-to-noise ratio of the detected edge and the
uncertainty of its subpixel position, which propagate to the displacement time series and to
the modal parameters. This work quantifies the sensitivity of the fundamental frequency and of
the first mode shape to spatial resolution and illumination. A simply supported steel beam
(840 mm span, 24 mm × 5.6 mm cross-section), driven by an electrodynamic shaker with sine and
white-noise signals, was recorded by a Sony PXW-Z200 camera in 4K at 119.88 fps under three
illumination levels and two optical-zoom framings: the full span and a central segment of about
180 mm, with 5.1 to 5.3 times more pixels per millimeter. The top edge of the beam is located
with subpixel precision in every image column, and frequency and mode shape are obtained from the
singular value decomposition of the space-time displacement matrix. Resolution was reduced
digitally, by area averaging, by factors from 1 to 96, and the reduction was validated by
comparing the downsampled zoomed framing with the full-span framing. The mode shape is assessed
without smoothing — point-wise difference, split-record noise and curvature noise — because the
MAC and spatial smoothing hide local differences, precisely those that matter for damage
detection. [PENDING: results.]

**Keywords:** video-based vibration measurement; subpixel edge detection; spatial resolution;
illumination; sensitivity analysis; structural health monitoring.
