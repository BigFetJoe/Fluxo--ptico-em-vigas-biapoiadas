# 7. Conclusões

[PENDENTE: escrever ao final da análise de sensibilidade.]

Até o momento (2026-11-30):

- Foi desenvolvido e verificado um método de medição da vibração de vigas por vídeo com
  detecção de borda sub-pixel (viés ≤ 0,003 px numa borda ideal; ≤ 0,08 px com borrão óptico de até 3 px) e estimação de frequência com
  erro ≤ 0,016 Δ*f*, a um custo de 2,8 s para 1863 quadros VGA.
- O método recuperou a frequência de excitação (20,000 Hz) num clipe 4K de uma câmera de vídeo
  de uso geral.
- Os ensaios disponíveis permitem uma análise de sensibilidade com a iluminação como fator, com
  a ressalva de que a exposição automática acompanhou a iluminação.
- [EM REVISÃO, ver Seção 5.5] Resolução (resultado parcial, enquadramento aproximado, 5 clipes válidos): reduzindo a imagem
  em até 32 vezes, a frequência variou menos de 0,001 Hz e o MAC em relação à resolução cheia
  ficou acima de 0,985, com a vibração ocupando 0,16–0,31 px; a medição quebrou a partir de 48
  vezes, quando a viga passou a ocupar menos pixels que o núcleo de suavização. A falta de luz
  (ganho de 19–21 dB) só reduziu o EVR na resolução cheia. [PENDENTE: enquadramento aberto e
  validação física.]
