---
stage: "plan"
bolt: "017-entrega"
implementation: "IMP-030"
status: "approved"
created: "2026-12-09T18:53:28Z"
updated: "2026-12-09T19:37:21Z"
---
# Plan do artigo — IMP-030

## Âmbito e dependências

Luis aprovou o Plan e Q-C-66 em 2026-12-09T19:37:21Z. Luis autorizou o fecho administrativo da PHASE-06.
O `031-core` e a TASK-028 registam DONE, com V-028 aprovado, revisão
de Fillmore e o commit `da0e716c` presente em `Denji` e `main`.
A conclusão de V-028 fornece material para o artigo.
V-027 e G-CORE do cenário complexo continuam pendentes após o fecho
administrativo de 016-core. A TASK-026 permanece em curso com a
evidência detalhada de V-026-B por arquivar.
[IMP-030](../../../add.md#imp-030) · [Fecho de 031-core](../031-core/closure-walkthrough.md) · [Fecho de 016-core](../016-core/closure-walkthrough.md) · [PHASE-06](../../../docs/phases/PHASE-06-CORE-VALIDATION.md) · [Pré-requisitos da PHASE-07](../../../docs/phases/PHASE-07-DELIVERY.md#3-pré-requisitos)

Luis indicou o template existente em `Projeto/docs/Report`. A proposta
é desenvolver o artigo em português no `report-pi.tex`, usar
`bibliography.bib` para as fontes efetivamente citadas e reutilizar
`universidade.png`. Preservar a identificação e a linguagem visual do
template original, com título, autores e resumo na primeira página.
O índice, a lista de figuras e o anexo vazio do esqueleto dão lugar
às secções do artigo. O PDF do bolt fica na mesma pasta com o nome
`ESR-TP2-PL3-G30-Rel.pdf`, derivado de PL3 e Grupo 30 no template.
A compilação pode usar uma pasta temporária para os ficheiros auxiliares.

Esta proposta substitui, para IMP-030, os caminhos planeados em
`report/` e a adoção interna da classe LNCS pela classe `article` do
template pedido. O formato de artigo e o limite de 12 páginas
continuam obrigatórios. Formalizar a decisão nos contratos e índices
aplicáveis após aprovação de Plan, antes de editar o LaTeX. Fillmore é
o responsável de origem e Denji o revisor. O empacotamento do código,
a defesa e a submissão têm bolts próprios.
[Enunciado, p. 5](../../../ESR-TP2-26-27.pdf) · [ADR-023](../../../add.md#adr-023) · [ADR-024](../../../add.md#adr-024) · [TASK-029](../../../docs/tasks/PHASE-07/TASK-029.md)

## Leitura do enunciado

- **Obrigatório.** Artigo até 12 páginas. A contagem incide sobre
  o PDF completo, incluindo página de título se separada, figuras,
  tabelas e referências. A página 5 estabelece o nome
  `ESR-TP2-PLx-Gy-Rel.pdf` para a entrega.
- **Estrutura recomendada.** Introdução, arquitetura, protocolos com
  formato e interações, implementação com parâmetros e bibliotecas,
  testes e resultados, conclusões e trabalho futuro. A classe LNCS é
  recomendada pelo enunciado. O projeto tinha adotado essa recomendação
  na ADR-023 e no REQ-022.
- **Avaliação.** As páginas 2–5 pedem justificar a topologia overlay,
  a gestão dos fluxos, o controlo, o streaming e a solução integrada.
  Relacionar cada aspeto com o desenho, a qualidade da implementação,
  os ensaios e a respetiva apreciação crítica. Dar espaço à gestão de
  fluxos (25%) e à solução integrada (30%), sem omitir os restantes
  aspetos. Cobrir os três cenários, a escolha de rotas por métricas e
  as quatro streams em duas origens no cenário complexo.
- **Créditos.** Citar o enunciado, o livro e os exemplos docentes
  quando usados, e as fontes técnicas e dos conteúdos efetivamente
  utilizados. Conferir as licenças/créditos quando referenciados.

## Estrutura proposta

| Secção | Páginas | Conteúdo |
| --- | ---: | --- |
| Título, resumo e introdução | 1 | Identificação PL3/G30, objetivo, requisitos e contribuição. |
| Arquitetura | 1,5 | Bootstrap, servidores, relays e clientes. Separar ligações overlay de percursos IP e mostrar a árvore por stream. |
| Especificação dos protocolos | 2 | Envelopes e interações TCP v2, incluindo descoberta, anúncios, ativação, confirmação, renovação e poda. Formato UDP OTT1, identificação e fragmentação. |
| Implementação | 1,5 | Java 21, leitura MJPEG, cadência, encaminhamento, reassemblagem, apresentação e limites de recursos. |
| Metodologia, resultados e crítica | 3,5 | Perfis e janelas CORE, partilha e alternativas, resultados parciais e negativos, contadores e unidades. |
| Conclusões e trabalho futuro | 1 | Contributos demonstrados, limitações observadas e questões por resolver. |
| Referências | 1 | Enunciado, recursos docentes usados, documentação técnica e origens dos conteúdos. |

O orçamento é indicativo, soma 11,5 páginas e inclui figuras e tabelas. Fixar a revisão
do código e a proveniência do JAR de cada ensaio. Conferir os campos,
versões, unidades e limites nos codecs, nas fixtures e nos contratos
atuais. Identificar decisões relevantes como o encaminhamento UDP OTT1
e a recuperação orientada por controlo TCP. Distinguir os resultados de
laboratório, os de CORE e as metas propostas. O novo modo de apresentação
dos logs está na árvore de trabalho. A sua descrição, se pertinente,
depende da revisão que o artigo fixar. Os ensaios CORE históricos
mantêm os artefactos e as versões registados nos respetivos manifestos.
[Contratos de interface](../../../docs/07-API-AND-INTERFACES.md) · [Registo de V-024](../028-video/test-walkthrough.md)

## Evidência a usar

- **Cenário 1.** Usar o relatório e o CSV de V-025-B para descrever
  W1/W2/W3, partilha no tronco, continuidade de C2 após o primeiro Stop
  e poda após o último. A tabela consolidada rotula essa sequência como
  falha de S1. O relatório primário é a fonte para o artigo.
  [Fecho de V-025-B](../029-core/closure-walkthrough.md) · [Métricas](../../../experiments/scenario-1/metrics.csv)
- **Cenário 2.** Usar a matriz de V-026-A para os resultados aprovados.
  A5 passou 3/3 com o oráculo revisto, na classe de reconvergência IP
  seguida de reconexão R1↔R2. Manter os FAIL históricos com o oráculo
  anterior. Para V-026-B, registar a confirmação recebida e a falta
  da série de medições B1–B3 no repositório.
  [V-026-A](../015-core/closure-walkthrough.md) · [V-026-B](../030-core/closure-walkthrough.md)
- **Cenário 3.** A matriz original tem três FAIL e um INCONCLUSIVE.
  As 436 chaves em C3.2 são duplicados observados em C3, com uma cópia
  por chave no tronco. Distinguir a recuperação observada no novo
  ensaio C3.3 do FAIL global desse ensaio, e a perda de A/B após a
  paragem de S1 da perda transitória de autoridade em C enquanto S2
  emitia. Relatar as limitações da correlação de tempos.
  [Matriz de V-027](../016-core/test-walkthrough.md) · [Correlação com PCAPs](../../../experiments/scenario-3/test-correlation-01/report.md) · [Carimbos do coletor](../../../experiments/scenario-3/test-receipts-01/report.md)
- **Agregado V-028.** Usar para localizar ensaios e auditar a
  proveniência. As 55 072 linhas incluem 54 932 sem valor em
  `metric_value`. Contar separadamente chaves de PCAP, medições
  disponíveis e valores ausentes. Para cada valor publicado, guardar
  origem, condição, janela, unidade, denominador e limite de
  interpretação. Tratar os erros de ambiente e os resultados negativos
  pelo registo da execução a que pertencem.
  [Tabela consolidada](../../../experiments/results/conditions-table.md) · [Limitações](../../../experiments/results/limitations.md)

## V-029 e condições de retoma

1. Conferir o conteúdo com o checklist do enunciado e auditar as
   interações TCP e UDP contra as fixtures e o código da versão descrita.
2. Refazer as contas das tabelas e verificar cada figura contra as
   fontes, com unidades, condições e resultados negativos identificados.
3. Compilar o template com pdfLaTeX e BibTeX, com o ambiente TeX
   identificado e saída auxiliar fora das fontes. Usar `pdfinfo`
   para contar todas as páginas e rever visualmente legibilidade,
   figuras e referências. `pdfinfo` está disponível. O preflight
   do Plan não encontrou `latexmk`, `pdflatex`, `kpsewhich` ou
   `bibtex` no PATH. Preparar um ambiente TeX na etapa Implement
   e registar o comando e a versão usados.
4. Guardar a revisão e o hash do PDF ensaiado. Apresentar Implement e
   Test nas etapas próprias. O fecho exige revisão de Denji e integração.

O fecho administrativo da PHASE-06 e a integração de IMP-029
satisfazem a condição de entrada de 017-entrega. O formato e o âmbito
aprovados estão no ADD antes de Implement.
[Fecho da PHASE-06](../../../docs/phases/PHASE-06-CORE-VALIDATION.md#decisão-de-fecho--9-de-dezembro-de-2026)

## Critérios de aceitação

- [ ] Artigo cobre arquitetura, protocolos, implementação e avaliação.
- [ ] Até 12 páginas no ficheiro final.
- [ ] Todas as afirmações experimentais têm evidência e limites.
- [ ] Validação V-029 executada e evidência ligada no progresso.
