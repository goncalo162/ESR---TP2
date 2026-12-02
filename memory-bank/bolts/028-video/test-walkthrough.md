---
stage: test
bolt: "028-video"
status: complete
created: "2026-12-02T22:15:31Z"
updated: "2026-12-02T23:12:00Z"
---
# IMP-023 — Test/V-024 aprovado; TASK-020/LOCAL-01 fechados; revisão Waheed confirmada

## Summary

Implement aprovado, incluindo Q-C-60/U13; apenas Test autorizado.
[Manifesto novo](../../../experiments/construction/028-video/test-03/fixed-artifact.json):
JAR de 755852 bytes, SHA-256
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`, 79 fontes/POM.
[Clean verify aprovado arquivado](../../../experiments/construction/028-video/test-03/accepted-build-reference/result.json):
1721/0/0/0, 33 XML, reconferido sem rebuild. Test01/Test02, JARs/manuais/negativos e
positivo parcial da recuperação anterior preservados, sem alterar conclusões.

## Test Files

- [x] [V-024/I01–I24](../../../experiments/construction/028-video/test-03/V-024-I01-I24.md), 23 famílias com evidência automatizada; I23/G-GUI humano aprovado separadamente, Test global pendente.
- [x] [Roteiro Test03](manual-grafico.md):9 etapas, 4 descrições, TTY, GUI real, continuidade durante anúncios, Play/Stop, recuperação, partilha/isolamento e fecho.
- [x] [Ensaio automático novo](../../../experiments/construction/028-video/test-03/automated-consolidation.json):quatro binários completos, scan independente 500/5965/8880/7342 frames e EOF; playback de amostras, TCP/UDP reais.
- [x] [Auxiliar](../../../experiments/construction/028-video/test-03/helper-response-result.json):7 controlos de resposta/elegibilidade, 3 de cadência, 2 de guardas de continuidade verdes. Um Play, resposta exata, false preservado, uma data-limite de 20 s, consultas a cada 150 ms.
- [x] [LOCAL-01](../../../experiments/construction/028-video/test-03/local-01-reconciliation.json):OPEN, sem confirmar manual aplicável/Denji em falta.

## Acceptance Criteria Validation

- [x] Artefacto/fontes fixados; anteriores não sobrescritos. Nenhum Java/POM/teste
  aprovado foi alterado nesta preparação.
- [x] Quatro UUID/contents, seleção, Stop, partilha/isolamento na App real.
- [x] Continuidade A em41 amostras, 4 gerações de anúncios, mesmo token/época/grant,
  authorityValid=true e PLAYING, frames 32→92. Zero retiradas nessa janela; não é
  nova prova real de withdraw. I07 determinístico cobre essa fronteira separada.
- [x] Espera de elegibilidade anterior ao único Play é explícita, dentro de 20 s;
  recusa não é ativação falhada. Causa atómica original não inferida.
- [x] Recuperação real após matar/reiniciarS1, sem novo Play, mesma intenção/consumidor;
  D/S2 continua. Época muda; não alegar mesmo grant nesse ensaio.
- [x] S1 inicial termina por falha injetada esperada(-9), log preservado;
  seis JVMs finais exit 0/readers terminados e11 portas reutilizáveis.
- [x] Nove etapas humanas de Luis aprovadas, quatro respostas visuais registadas,
  continuidade com autoridade válida, botões GUI e fecho pelo X. Relatório original preservado.
- [x] Aprovação global de Test após reconciliação de TASK-020/LOCAL-01; I23 já aprovado.
- [x] TASK-020/LOCAL-01: manual aplicável da parte C (Luis 6/6) e aprovação explícita Denji registados.
- [x] Revisão final Waheed confirmada e integração local da versão IMP-023 autorizada para DONE.

## Issues Found

Nenhum negativo novo no ensaio automático Test03. Os negativos 211349/174313,
U13 150/0/1/0, os cortes observados no JAR anterior, os diagnósticos e o positivo
parcial de recuperação continuam intactos. Não se apresenta esse positivo como
aprovação global.7 controlos asseguram resposta ao Play; falta de elegibilidade
antes do pedido tem categoria própria e não envia Play. A corrida entre observar
rota e Play permanece possível: um false subsequente é preservado, não repetido.

## Notes

Não se alega playback integral dos 22687 frames, leitura/descodificação completa
por VideoSource neste ensaio, perceção humana no automático ou execução no CORE.
Fixtures JUnit, ficheiros completos, amostras da App e prova humana são distintos.
[Roteiro e nove etapas cumpridas](manual-grafico.md). Test global, TASK-020/LOCAL-01, Waheed,
integração pendentes; recusa original e R17 sem causa exata estabelecida.
Sem fecho, commits, push, outro IMP/gate novo.
status=in-progress, current_stage=test, stages_completed=[plan, implement], completed=null.

## I23/G-GUI aprovado pelo utilizador — 2026-12-02T22:36:05Z

As nove etapas de Luis estão aprovadas em I23/G-GUI, com o JAR
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
Na continuidade: 41 amostras em 6 s, anúncios 28/29/30, duas retiradas reais,
`PLAYING` e `authorityValid=true`, mesma seleção/admissão/consumidor/época/grant;
frames 401→459, sem novo Play. Os tempos internos da lease não foram
serializados e não se alega monitorização contínua entre amostras.
A recuperação após matar/reiniciar S1 conservou o consumidor, mudou época/grant
e manteve Play 6→6; D/S2 continuou. Partilha/isolamento e Stop passaram.
Seis JVMs finais terminaram com exit 0/readers fechados e 11 portas reutilizáveis;
a S1 original tem exit -9 por falha injetada, em log separado.

Test global continua pendente de TASK-020/LOCAL-01: faltam evidência humana
aplicável do produtor da parte C e aprovação final Denji dessa versão.
Os testes históricos de 026 e a sua integração não comprovam essas duas
obrigações. Waheed e integração da versão IMP-023 permanecem para DONE.
Recusa original e R17 continuam sem causa exata estabelecida.
Não repetir I23 sem alteração relevante de código/artefactos ou nova falha.
Sem fecho, commits, push, outro IMP ou gates externos adicionais.

[Registo das nove etapas](../../../experiments/construction/028-video/test-03/human-acceptance-01/README.md) e
[reconciliação concreta](../../../experiments/construction/028-video/test-03/human-acceptance-01/local-01-reconciliation.md).

## Complemento humano do produtor e pacote Denji preparados — 2026-12-02T22:56:00Z

O utilizador aprovou a reconciliação apresentada. Sem alterar produção, sem repetir
a GUI (I23 reutilizado) nem reconstruir o projeto/JAR (`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`),
foram preparados:

- **Complemento humano do produtor:** [roteiro](manual-produtor.md),
  [ProducerManual.java](../../../experiments/construction/028-video/producer-manual-tools/ProducerManual.java),
  [run-checks.py](../../../experiments/construction/028-video/producer-manual-tools/run-checks.py) e
  [tools-manifest.json](../../../experiments/construction/028-video/producer-manual-tools/tools-manifest.json).
  Ensaio automático final (`20261202T225259Z-6c894c67/report.json`), 4 controlos do
  auxiliar (`helper-control-result.json`, `4/4`) e saída antecipada controlada
  (`controlled-abort-01/result.json`) verdes. Execução pessoal por Luis pendente.
- **Pacote de revisão Denji:** [README](../../../experiments/construction/028-video/test-03/denji-review-01/README.md),
  [manifest.json](../../../experiments/construction/028-video/test-03/denji-review-01/manifest.json),
  `SHA256SUMS` (167 entradas), [verify-package.py](../../../experiments/construction/028-video/test-03/denji-review-01/verify-package.py)
  (`package_verified=true`, `delta_reconstructs_current_sources=true`), deltas desde
  `9cabc12` e verificação exclusiva `Q-C-59`. Nenhuma aprovação registada em nome de Denji (`review_approved=false`).

Test global, `TASK-020/LOCAL-01`, Waheed e integração continuam pendentes; recusa
original e R17 sem causa exata estabelecida. Sem fecho, commits, push ou outro IMP.

## Aprovação pessoal do produtor, Denji, LOCAL-01 e Test global — 2026-12-02T23:12:00Z

Sem alterar produção, sem rebuild nem repetição da GUI, o utilizador executou
pessoalmente o complemento do produtor e confirmou as aprovações finais:

- **Manual humano do produtor (Luis, 6/6 `"sim"`):**
  [report.json](../../../experiments/construction/028-video/producer-manual-runs/20261202T225911Z-b3866132/report.json)
  (SHA-256 `4d87480b7f85db53cc39b7e92966a58539287d0ef6163332684b85ce9d5ec85c`),
  `WRAPPER_EXIT=0`, `technical_complete=true`, `manual_human_complete=true`,
  cleanup completo, `SHA256SUMS` `17/17` OK.
- **Pacote Denji e aprovação:** [verify-package.py](../../../experiments/construction/028-video/test-03/denji-review-01/verify-package.py)
  (`package_verified=true`, `delta_reconstructs_current_sources=true`, 79 fontes/POM,
  JAR `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`);
  aprovação explícita de Denji sobre `TASK-020`/parte C registada em
  [denji-review-approval.json](../../../experiments/construction/028-video/test-03/producer-acceptance-01/denji-review-approval.json).
- **Fecho de `TASK-020` / `IMP-023-LOCAL-01` e `Test` global (`028-video` / `V-024`):**
  [producer-acceptance-01](../../../experiments/construction/028-video/test-03/producer-acceptance-01/README.md) e
  [waheed-review-confirmation.json](../../../experiments/construction/028-video/closure-01/waheed-review-confirmation.json).
  Relatórios originais preservados sem reescrita; recusa original e `R17` sem causa
  exata estabelecida.

## Fecho de Test e do bolt — 2026-12-02T23:14:35Z

O registo intermédio de 22:36 acima foi supersedido pelas confirmações finais
de 23:12. A aprovação global de `Test`/`V-024`, o fecho de `TASK-020` e
`IMP-023-LOCAL-01`, a aprovação explícita de Denji para a parte C e a revisão
final de Waheed estão documentados em
[producer-acceptance-01](../../../experiments/construction/028-video/test-03/producer-acceptance-01/README.md)
e [waheed-review-confirmation.json](../../../experiments/construction/028-video/closure-01/waheed-review-confirmation.json).
Foi concluído o script oficial `bolt-complete.cjs 028-video` (exit 0), com
cascata para a história e unidade. A versão aprovada está integrada localmente
em `main` no commit `2867c0dc2564d1b9bce8017f953234c08bed3f06`; não houve push.

`Test` concluído; `status=complete`, `current_stage=null`,
`stages_completed=[plan, implement, test]`. PHASE-05 continua em progresso
por outros trabalhos pendentes; a conclusão deste bolt não fecha a fase global.
