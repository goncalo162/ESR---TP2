---
stage: "implement"
bolt: "017-entrega"
implementation: "IMP-030"
status: "pending-review"
created: "2026-12-09T19:46:23Z"
updated: "2026-12-09T20:24:28Z"
---
# Implement do artigo — IMP-030

## Entrega para revisão

O PDF revisto tem doze páginas A4, incluindo as referências. O artigo usa a
classe `article`, a identificação PL3/G30, o logótipo, a tipografia
e os elementos de página do template fornecido. O título, os autores
e o resumo partilham a primeira página. O ADD e os derivados
registaram Q-C-66 antes de editar as fontes.

- [x] [PDF ESR-TP2-PL3-G30-Rel.pdf](../../../Projeto/docs/Report/ESR-TP2-PL3-G30-Rel.pdf).
- [x] [Fonte LaTeX](../../../Projeto/docs/Report/report-pi.tex) com arquitetura, protocolos, implementação, metodologia, avaliação e conclusões.
- [x] [Bibliografia](../../../Projeto/docs/Report/bibliography.bib) com ligações à documentação técnica, conteúdos e relatórios primários.
- [x] [Logótipo original](../../../Projeto/docs/Report/universidade.png) reutilizado.

## Revisão pedida por Luis

A versão anterior tinha oito páginas. A revisão desenvolve a
composição, o executor serial, a seleção por custo, a agregação, a
cadência, o encaminhamento UDP e a reconstrução. Inclui diagramas de
ativação e do percurso do vídeo. A secção de extensões explica a
aprendizagem entre perdas e reparação sem bootstrap, a histerese com
confirmação de percurso e a retoma automática sem novo Play.

O gráfico D22 representa os limites de observação de reparação TCP
e retoma do vídeo. Os doze limites em segundos conferem com os
três relatórios primários. O gráfico W2 decompõe os bytes do payload
UDP em JPEG e cabeçalho OTT1 nos três ensaios, com 64 bytes por
datagrama alinhado e concordância das seis parcelas. A comparação
com dois envios independentes é um cálculo com os mesmos bytes e
caminho, identificado no artigo como referência calculada.
[D22-01](../../../experiments/construction/015-core/test-01/D22-r01/run/analysis.json)
[D22-02](../../../experiments/construction/015-core/test-01/D22-r02/run/analysis.json)
[D22-03](../../../experiments/construction/015-core/test-01/D22-r03/run/analysis.json)
[V-025-B](../../../experiments/construction/029-core/verify-cache-core-01/README.md)

Na revisão de 20:24 UTC, as citações, os códigos de validação e os
identificadores de artefactos saíram do corpo e das legendas. A
bibliografia e os links para as fontes estão na secção final. As
remissões internas para figuras/tabelas, os resultados e os dados
dos gráficos foram preservados.

## Proveniência das afirmações

O artigo descreve a base de código `067b0eeb`. Os hashes dos JARs
continuam registados nos manifestos dos ensaios. A leitura técnica cruzou os envelopes
TCP e UDP e os valores por omissão com os codecs e parâmetros dessa
base. O artigo indica a condição e a unidade de cada grandeza.

- V-025-B: as nove contagens de W1/W2/W3 foram conferidas nas
  análises 01–03. O contador de apresentação de C2 e o silêncio após
  Stop constam no resumo da série. O diagnóstico da cache em R é
  limitado à ocorrência instrumentada. A causa da lacuna 601 e das
  faltas anteriores de W2/W3 continua em aberto.
  [Série e análises primárias](../../../experiments/construction/029-core/verify-cache-core-01/README.md)
- A5: os tempos da tabela resultam da diferença entre cada instância
  observada e `event.applied_ns` nos três relatórios. Todos os PASS
  revistos demonstram reconvergência IP seguida de reconexão
  R1↔R2. V-026-B conserva a confirmação de fecho e a falta de
  evidência arquivada de B1–B3.
  [A5 e três relatórios](../../../experiments/construction/015-core/test-a5-oracle-01/report.md)
  [Fecho de V-026-B](../030-core/closure-walkthrough.md)
- V-027: o texto preserva os três FAIL e um INCONCLUSIVE originais.
  Distingue lacunas de capturas, duplicação, perda de autoridade e
  o resultado parcial positivo de recuperação de C3.3.
  [Matriz e relatórios](../016-core/test-walkthrough.md)
  [Correlação com PCAPs](../../../experiments/scenario-3/test-correlation-01/report.md)
  [Tempos de receção do coletor](../../../experiments/scenario-3/test-receipts-01/report.md)
- V-028: a leitura do CSV confirmou 55 072 linhas, incluindo 54 932
  com `metric_value` vazio. O artigo mantém os erros de ambiente
  registados nessa execução e separa-os da regressão revista de
  V-025-B. A causa histórica de R17 continua desconhecida.
  [Agregado](../../../experiments/metrics/consolidated.csv)
  [Limitações](../../../experiments/results/limitations.md)

## Compilação e identificação

Compilação num contentor temporário a partir de `core-core:latest`,
com pdfTeX 1.40.22 e BibTeX 0.99d (TeX Live 2022/dev/Debian).
Usou-se pdfLaTeX, BibTeX e duas passagens finais de pdfLaTeX numa
pasta de trabalho temporária, com `SOURCE_DATE_EPOCH=1796846400`.
O log final ficou sem referências indefinidas, caixas fora da margem
ou avisos. `pdfinfo` contou doze páginas A4. A inspeção da
renderização conferiu título, identificação, tabelas e referências.
As primeiras compilações da versão de oito páginas expuseram uma substituição de fonte no
cabeçalho e uma linha de hash fora da largura. A versão final usa a
variante small caps disponível e coloca os hashes em linhas próprias.
A versão ampliada chegou a 13 páginas quando se forçou uma quebra
antes da bibliografia. A paginação final deixa as referências seguir
o texto e mantém a figura D22 antes da análise de A5.
A validação documental V-ADD passou com zero erros. O contentor da
compilação foi removido após a conferência.

| Ficheiro | SHA-256 |
| --- | --- |
| `report-pi.tex` | `695f1ebf883293ef34f8f07d6432a076a432f74c291d4236d88cdb6fbdfb6ebe` |
| `bibliography.bib` | `8afc44f7c5bbbe6a1a5f10677643a6f32d742c549a42a97ac257ca4c82829e28` |
| `universidade.png` | `12541e0a15feb5d00f3120a079b19e22e6cdcc63b83c3aca014ca8c04f226a3b` |
| `ESR-TP2-PL3-G30-Rel.pdf` | `0f9ec9fffe2f04bc41883fe4644c6c88c4298ad78137d94d5d003ae886f7831a` |

Implement está para revisão. A execução formal de V-029, o parecer
de Denji e a integração da versão revista continuam pendentes.
