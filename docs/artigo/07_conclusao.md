# 7. Conclusões

Este trabalho quantificou a sensibilidade da frequência e da forma do primeiro modo de uma viga
biapoiada com defeito, medidas por vídeo, à resolução espacial e à iluminação, com redução digital da
resolução validada por zoom óptico. As conclusões valem para o trecho central da viga, a
excitação usada e a câmera de vídeo 4K empregada.

1. **Frequência.** Ficou 0,9–1,6 % abaixo da FRF medida na mesma montagem e é praticamente
   insensível à resolução: variou menos de 0,08 da resolução espectral mesmo com a imagem
   reduzida 96 vezes. Ela não serve, portanto, para escolher a
   resolução de um ensaio.
2. **Forma.** Sem suavização, manteve-se dentro de 5 % do pico até redução de 16 vezes e de 10 %
   até 24 vezes, com a vibração ocupando de 0,24 a 0,63 px da imagem analisada; a partir daí,
   degradou-se rapidamente. A amplitude em pixels, e não o fator de redução, é a grandeza que
   transfere esse resultado a outras montagens.
3. **Métricas.** O MAC e a suavização da forma escondem diferenças locais de dezenas de por
   cento (MAC > 0,98 com 24 % de diferença); para fins de SHM, as formas devem ser comparadas
   ponto a ponto e sem suavização.
4. **Curvatura.** Não foi mensurável no trecho filmado em nenhuma resolução; uma resolução
   suficiente para frequência e forma não garante a detecção de dano pela curvatura.
5. **Iluminação.** Sob exposição automática, a falta de luz agiu pelo ganho do sensor e só
   pesou na resolução cheia, onde reduziu o EVR (até 61,9 %) e aumentou o ruído; uma média de
   2 × 2 pixels já removeu o efeito.
6. **Redução digital × física.** Na mesma escala, o enquadramento real com menos pixels por
   milímetro teve ruído 3,8 a 9,4 vezes maior que a redução digital e não identificou o modo em
   duas de três tomadas. A redução digital é otimista: os fatores obtidos com ela são limites
   superiores para uma câmera real.

**Trabalhos futuros.** Referência absoluta (acelerômetro sincronizado ou vídeo sintético com
deslocamento conhecido); teste de dano sintético implantado nas imagens; passa-alta no pipeline
para eliminar a deriva lenta; detector robusto a ruído de fundo com ganho alto; e ensaio com
exposição manual fixa, para separar luz, ganho e tempo de exposição.
