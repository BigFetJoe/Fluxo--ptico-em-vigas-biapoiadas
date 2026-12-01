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
espacial e à iluminação. Uma viga de aço biapoiada com defeito (vão de 840 mm, seção de 24 mm × 5,6 mm),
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
detecção de dano. A frequência ficou 0,9–1,6 % abaixo da obtida pela FRF medida na mesma montagem e praticamente
não variou até a maior redução (96 vezes; menos de 0,08 da resolução espectral). A forma se manteve dentro de 5 % do pico até 16 vezes e de 10 % até 24
vezes, quando a vibração ocupava de 0,24 a 0,63 px da imagem analisada, e se degradou
rapidamente a partir daí (11–24 % em 32 vezes). O MAC ficou acima de 0,98 com diferenças de até
24 % e acima de 0,92 com diferenças de 55 %, e a curvatura do modo não foi mensurável no trecho
filmado em nenhuma resolução. A falta de luz, compensada pela câmera com 19–21 dB de ganho, só
afetou a resolução cheia. Na mesma escala, porém, o enquadramento aberto real teve ruído 3,8 a
9,4 vezes maior que o aproximado reduzido digitalmente e não identificou o modo em duas de três
tomadas: a redução digital é otimista, e as faixas obtidas com ela são limites superiores para
uma câmera real.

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
the first mode shape to spatial resolution and illumination. A damaged simply supported steel beam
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
detection. The frequency was 0.9–1.6 % below that of the FRF measured on the same setup and barely changed up
to the largest reduction (96 times; less than 0.08 of the spectral resolution). The mode shape stayed within 5 % of its peak up to 16 times and
within 10 % up to 24 times, when the vibration spanned 0.24 to 0.63 px of the analysed image, and
degraded quickly beyond (11–24 % at 32 times). The MAC stayed above 0.98 for differences of up to
24 % and above 0.92 for differences of 55 %, and the modal curvature was not measurable over the
recorded segment at any resolution. Lack of light, compensated by the camera with 19–21 dB of
gain, affected only the full resolution. At the same scale, however, the actual full-span framing
showed 3.8 to 9.4 times more noise than the digitally downsampled zoomed framing and failed to
identify the mode in two of three takes: digital downsampling is optimistic, and the ranges it
yields are upper bounds for a real camera.

**Keywords:** video-based vibration measurement; subpixel edge detection; spatial resolution;
illumination; sensitivity analysis; structural health monitoring.
