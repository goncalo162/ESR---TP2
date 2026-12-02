# TASK-020 / IMP-023-LOCAL-01 — evidência e faltas concretas

Estado em 2026-12-02T22:36:05Z: **OPEN / TASK-020 IN PROGRESS / Test global não aprovado**.
[Inventário com hashes](local-01-reconciliation.json). Isto reconcilia obrigações
já existentes; não acrescenta um gate externo nem reabre o bolt 026.

## Evidência existente

| Parte | Evidência localizada | O que demonstra e limite |
| --- | --- | --- |
| A / IMP-017 | [Fecho 011](../../../../../memory-bank/bolts/011-video/closure-walkthrough.md) | Quatro conteúdos, auditoria22687 JPEGs, manual Francisco13, revisão Denji e integração local documentados. |
| B / IMP-018 | [Fecho 025](../../../../../memory-bank/bolts/025-video/closure-walkthrough.md), [passagem integral](../../../025-video/test-02/full-content-consolidation.json) | VideoSource completo/hash/count/EOF/cleanup; execução delegada autorizada apenas neste bolt, Denji e integração documentados. A exceção pessoal não se estende à parte C. |
| C / IMP-019 | [Relatório 026](../../../../../memory-bank/bolts/026-video/ddd-03-test-report.md), [fecho 026](../../../../../memory-bank/bolts/026-video/bolt.md) | Test aceite historicamente: 5 focados/150 pertinentes/1599 totais reportados; oráculos de procura/pacing/loop/EOF/cleanup. O próprio fecho não afirma manual humano, Denji ou integração nesse checkpoint. |
| Integração histórica C | Commit `9cabc121b82a25fac4945dae608172dc2274ee8a`, ancestral da main local | Prova de presença dessa versão na main; não é aprovação humana, revisão Denji nem integração da versão atual de IMP-023. |
| Regressão atual | [1721/0/0/0](../accepted-build-reference/result.json); StreamingServerTest8 e SourceLoopLifecycleTest1 | Prova automática atual com JAR990…; p02/P03, p12/P14 e I24 cobrem fronteiras controladas. Sem execução nova nesta atualização. |
| Manual integrado atual | [Luis9/9](../../test-manual-runs/20261202T222318Z-c1901cef/report.json), [aprovação](acceptance.json) | I23/G-GUI aprovado: quatro ficheiros, TCP/UDP, continuidade, Play/Stop, recuperação, partilha/isolamento e fecho físico. Reutiliza-se esta prova, sem repetir o manual. |

## Manual aplicável da parte C ainda não localizado

A pendência é um registo de **inspeção humana do produtor/pacing**, com operador,
versão/fontes/JAR, comandos e saídas observadas. O diretório de evidência de026
contém Model/Design/ADR; o relatório de Test é automático. Não foi localizado
nessas fontes um relatório humano do produtor. Os caminhos verificados estão
inventariados por hash no JSON; não se afirma inexistência fora desse conjunto.

O manual I23 já cobre a reprodução integrada, os botões, parte da procura
agregada, isolamento e a terminação da App. **Não deve ser repetido.**
O que falta registar, por evidência anterior aplicável ou complemento próprio,
é a observação humana das fronteiras do produtor que I23 não mede:

1. **Qualificação e ausência de procura:** primeiro frame validado antes da
   oferta; depois da qualificação, sem novas leituras/ofertas enquanto não há
   procura confirmada. O primeiro frame retido é permitido. Uma imagem parada
   no cliente ou ausência de UDP não prova ausência de leitura na fonte.
2. **Pausa/retoma e cadência:** suspender e retomar a procura da mesma stream,
   conservar cursor/seq/timeline e observar cadência sem rajada de atraso.
   Stop/novo Play na GUI não é, isoladamente, uma leitura do cursor do produtor.
   A aritmética exata e as corridas continuam nos testes controlados existentes;
   não se impõe repetir manualmente todos os P01–P20 ou medir throughput.
3. **Fronteiras loop/EOF isoladas:** verificar um wrap real de loop com seq/time
   monotónicos e um EOF `loop=false` que retira só essa publicação, preservando
   outra. Em I23 os quatro perfis têm `fps=10/loop=true`; o scan Python EOF não
   é um EOF observado no produtor e o manual não afirma atravessar um wrap.

Usar, caso exista, um registo anterior ligado à versão efetiva. Para um
complemento novo, documentar primeiro o procedimento e os meios de observação
em âmbito autorizado; não se inicia nem implementa esse auxiliar aqui.
`StreamingServer.FrameEmission` expõe `frameSeq/timestampNanos` num porto explícito,
`metrics()` expõe contadores agregados e `TerminationStatus` expõe cleanup;
são contratos de biblioteca, **não comandos CLI de fonte já ligados na App**.
O CLI `video` mede o cliente e não substitui estas observações do produtor.
Não se inventam observabilidade, timestamps internos ou sucesso.
A terminação integrada já observada em I23 e os oráculos de shutdown são
reutilizáveis; não se exige novo fecho gráfico para repetir essa prova.

## Aprovação Denji necessária

Falta uma **aprovação final explícita de Denji para a parte C/TASK-020 na versão
aplicável**, ligada à revisão de código e ao manual do produtor. A revisão de
Denji de A/B e o nome da branch Denji não aprovam C.

Referências para essa revisão: base `9cabc121b82a25fac4945dae608172dc2274ee8a` e os hashes atuais
em `current_relevant_source_hashes` no [inventário](local-01-reconciliation.json),
JAR `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`. Devem ficar reconciliadas as alterações desde a base, incluindo
Q-C-59/cleanup do handle substituto e composição atual de owner/procura/
disponibilidade. Uma eventual revisão histórica tem de identificar a versão
que aprovou; não se presume aplicabilidade aos deltas posteriores.
A aprovação pode ser registada como confirmação explícita ligada a essa versão;
não se introduz exigência de plataforma externa ou nova revisão em PR.
Waheed continua o revisor final distinto de IMP-023.

## Condição de saída

Apresentar o registo humano aplicável e a aprovação Denji, reconciliar o pai e
pedir aprovação global de Test quando essas pendências estiverem satisfeitas.
Nenhuma destas aprovações foi dada pela aprovação de I23/G-GUI. TASK-020 não
passa a DONE,026 continua complete historicamente e028 permanece em Test.
Integração da versão atual e revisão Waheed continuam obrigatórias para DONE.
Recusa original e R17 sem causa exata estabelecida. Sem novo ensaio,build,
correção Java,fecho,commits,push,outro IMP ou gate externo adicional.

## Resolução posterior — 2026-12-02T23:12:00Z

Pendências satisfeitas, sem reescrever os registos originais acima:

- **Manual aplicável do produtor (Luis, 6/6 `"sim"`):**
  [report.json](../../producer-manual-runs/20261202T225911Z-b3866132/report.json)
  (SHA-256 `4d87480b7f85db53cc39b7e92966a58539287d0ef6163332684b85ce9d5ec85c`),
  `WRAPPER_EXIT=0`, `technical_complete=true`, `manual_human_complete=true`, cleanup
  completo e `SHA256SUMS` `17/17` OK.
- **Pacote Denji verificado read-only e aprovado:**
  [verify-package.py](../denji-review-01/verify-package.py) (`package_verified=true`,
  `delta_reconstructs_current_sources=true`, 79 hashes fonte/POM, JAR `990156…e6e3d0`);
  aprovação explícita de Denji sobre `TASK-020`/parte C registada em
  [denji-review-approval.json](../producer-acceptance-01/denji-review-approval.json).
- **Fecho de `TASK-020` e `IMP-023-LOCAL-01`:** `TASK-020` **DONE** e `IMP-023-LOCAL-01`
  **CLOSED** em [local-01-closure.json](../producer-acceptance-01/local-01-closure.json).
  `Test` global (`028-video`) aprovado em [test-global-approval.json](../producer-acceptance-01/test-global-approval.json).
  Recusa original e `R17` histórico mantêm causa exata desconhecida.
