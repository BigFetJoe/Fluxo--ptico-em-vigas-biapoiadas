# Documentação acadêmica (artigo em construção)

Documentação **paralela** às demais (README, ROADMAP, rigor metodológico, decisões): descreve o
projeto como um artigo científico — o que foi feito, por que é válido e o que se mediu — para
que, na hora de escrever o artigo de verdade, a base já exista e seja rastreável.

| Arquivo | Seção |
|---|---|
| [00_resumo.md](00_resumo.md) | Resumo (rascunho; reescrito ao final) |
| [01_introducao.md](01_introducao.md) | Introdução, lacuna e objetivos |
| [02_fundamentacao.md](02_fundamentacao.md) | Fundamentação teórica |
| [03_metodologia.md](03_metodologia.md) | Método de medição e processamento |
| [04_experimentos.md](04_experimentos.md) | Bancadas, câmeras e ensaios |
| [05_resultados.md](05_resultados.md) | Resultados (verificação, desempenho, primeiros ensaios) |
| [06_discussao.md](06_discussao.md) | Discussão e limitações |
| [07_conclusao.md](07_conclusao.md) | Conclusões (a escrever) |
| [referencias.bib](referencias.bib) | Referências (BibTeX) |

## Convenções

- **Tom e forma:** texto corrido, impessoal, com equações, tabelas e citações `[@chave]`
  (chaves do `referencias.bib`).
- **`[PENDENTE: …]`** marca o que ainda não existe (dado, ensaio, análise). Nada é inventado:
  um número só entra quando foi medido, e diz de onde veio (script, commit, ensaio).
- **Rastreabilidade:** decisões metodológicas citam o registro DM-NNN
  ([decisoes_metodologicas.md](../decisoes_metodologicas.md)); números de desempenho vêm de
  `benchmarks/historico.csv`; números de verificação, dos testes em `app_final/tests/`.
- **Atualização:** a cada etapa do ROADMAP concluída, a seção correspondente é atualizada no
  mesmo commit.
- **Idioma:** português; o artigo final pode ser traduzido.

## Versão de entrega

`entrega/artigo_ICOVP_resolucao_EN.md`: versão enxuta em inglês, no formato do artigo-irmão do ICOVP (D-093), com as figuras em `entrega/figuras/` (geradas por `app_final/figuras_artigo.py --quadros --en` e `app_final/validacao_fisica.py`). Esta pasta (`00`–`07`) continua como versão longa de trabalho, em português.
