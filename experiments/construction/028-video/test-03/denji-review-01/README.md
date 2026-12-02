# IMP-023 / TASK-020-C — Pacote de Revisão Denji

Estado: **PREPARED_NOT_REVIEWED** (`review_approved: false`).
Nenhuma aprovação é registada em nome do revisor neste pacote.
Waheed continua o revisor final distinto de IMP-023; integração da versão permanece pendente para DONE.

## Identificação da versão

- **Revisor alvo (TASK-020 / parte C):** Denji
- **Âmbito:** Versão aplicável de `TASK-020`/parte C (produtor `StreamingServer`/`VideoSource` e composição atual de owner/procura/disponibilidade)
- **Commit base:** `9cabc121b82a25fac4945dae608172dc2274ee8a`
- **Workspace HEAD:** `0102115d0fb4494677d93e4c90140209f036a1b1` (branch `Denji`)
- **JAR fixado:** `experiments/construction/028-video/test-03/ott-streaming-1.0-SNAPSHOT.jar` (`755852` bytes, SHA-256 `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`)
- **Fontes/POM verificados:** 79 ficheiros por SHA-256 em [manifest.json](manifest.json) (mais hashes individuais das 20 classes `StreamingServer*.class` dentro do JAR e assinaturas públicas em [public-APIs.txt](public-APIs.txt))

## Deltas desde `9cabc12`, incluindo Q-C-59

- [deltas/all-java-POM-since-9cabc12.patch](deltas/all-java-POM-since-9cabc12.patch): delta completo dos 21 ficheiros Java/POM alterados ou adicionados (incluindo ficheiros untracked no workspace) entre `sources/base/` (`9cabc12`) e `sources/current/`.
- [deltas/producer-and-owner-focus.patch](deltas/producer-and-owner-focus.patch): delta focado na fronteira produtor/owner (`OttApplication.java`, `OverlayNode.java`, `RoutingService.java`, `StreamingServer.java`, `OttApplicationTest.java`, `SourceLoopLifecycleTest.java`, `OverlayNodeRoutingTest.java`, `RoutingServiceTest.java`, `StreamingServerTest.java`).
- [deltas/Q-C-59-exclusive.patch](deltas/Q-C-59-exclusive.patch) e [deltas/Q-C-59-verification.json](deltas/Q-C-59-verification.json): confirmam que a única alteração em `StreamingServer.java` desde `9cabc12` é o patch exclusivo `Q-C-59` (tratar `VideoSource.State.END` como `CleanupOutcome.CLOSED` mantendo `FAILED`/`CLEANUP_UNCERTAIN`), coberto pelo oráculo de regressão `SourceLoopLifecycleTest.I24_loopEofMustNotPreventCleanupOfTheReplacementHandle`.

## Evidências referenciadas

- **Regressão JDK21 aprovada (reutilizada sem rebuild):** [result.json](../accepted-build-reference/result.json) (`1721/0/0/0`, 33 XML), incluindo [TEST-pt.uminho.esr.ott.server.StreamingServerTest.xml](../accepted-build-reference/surefire-reports/TEST-pt.uminho.esr.ott.server.StreamingServerTest.xml) e [TEST-pt.uminho.esr.ott.integration.SourceLoopLifecycleTest.xml](../accepted-build-reference/surefire-reports/TEST-pt.uminho.esr.ott.integration.SourceLoopLifecycleTest.xml).
- **Manual integrado I23/G-GUI aprovado (reutilizado sem repetir GUI):** [acceptance.json](../human-acceptance-01/acceptance.json) e [report.json](../../test-manual-runs/20261202T222318Z-c1901cef/report.json) (Luis 9/9 etapas), mais [reconciliação concreta](../human-acceptance-01/local-01-reconciliation.md).
- **Evidências históricas A/B (reutilizadas no respetivo âmbito):** [full-content-consolidation.json](../../../025-video/test-02/full-content-consolidation.json), [acceptance-and-review.json](../../../025-video/test-02/acceptance-and-review.json) (`025-video`) e [review-approval.json](../../../011-video/final-integration-plan-01/review-approval.json) (`011-video`).
- **Complemento humano do produtor (preparado, execução pessoal pendente):**
  - Roteiro: [manual-produtor.md](../../../../memory-bank/bolts/028-video/manual-produtor.md)
  - Auxiliar e contratos: [ProducerManual.java](../../producer-manual-tools/ProducerManual.java), [run-checks.py](../../producer-manual-tools/run-checks.py), [tools-manifest.json](../../producer-manual-tools/tools-manifest.json)
  - Execuções automáticas técnicas (não substituem execução humana): [20261202T224724Z-8a9df862/report.json](../../producer-manual-runs/20261202T224724Z-8a9df862/report.json) e [20261202T225259Z-6c894c67/report.json](../../producer-manual-runs/20261202T225259Z-6c894c67/report.json)
  - Controlos do auxiliar e saída antecipada controlada: [helper-control-result.json](../producer-preparation-01/helper-control-result.json) (`4/4` OK) e [controlled-abort-01/result.json](../producer-preparation-01/controlled-abort-01/result.json).

## Verificação read-only do pacote

```bash
python3 -B experiments/construction/028-video/test-03/denji-review-01/verify-package.py
```

Verifica todos os hashes de `SHA256SUMS`, as 79 fontes/POM aprovadas, o JAR fixado, as evidências referenciadas e aplica `deltas/all-java-POM-since-9cabc12.patch` sobre `sources/base` numa pasta temporária para confirmar reconstrução byte-a-byte das fontes atuais.

## Pendências explícitas

- Execução pessoal por Luis de [manual-produtor.md](../../../../memory-bank/bolts/028-video/manual-produtor.md); o resultado humano pessoal deve ser anexado posteriormente sem reescrever os relatórios originais.
- Aprovação explícita de Denji sobre esta versão (`review_approved` permanece `false`).
- Fecho de `TASK-020`/`IMP-023-LOCAL-01`, aprovação global de `Test` de `028-video`, revisão final Waheed e integração da versão para `DONE`.
- Causa exata da recusa original e `R17` histórico permanecem `UNKNOWN`.
