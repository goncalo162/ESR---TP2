---
bolt: "029-core"
implementation: "IMP-025"
status: complete
completed: "2026-12-08T00:29:49Z"
---
# Fecho do 029-core, IMP-025 e TASK-025

Luis confirmou o parecer final favorável de Denji sobre a versão revista e autorizou o fecho e o commit. A versão `94f2b528a3616a771500ed7ded13fe2907cd4733` foi integrada por fast-forward em `main` local a partir de `fd66e8b4a4d11ffa92ee1f0e2c88acc7fe4016dd`. Conferiram o JAR aprovado, os 254 inputs do build e os hashes de 980 ficheiros de 11 execuções. Os quatro ponteiros LFS conferiram com os binários completos arquivados. [Parecer comunicado por Luis](../../../experiments/construction/029-core/closure-01/review-confirmation.json) · [Verificação de integração](../../../experiments/construction/029-core/closure-01/integration.json)

V-025-A está aprovado no 014-core. V-025-B passou três repetições técnicas e o ensaio pessoal de Luis. Test e G-CORE foram aprovados, incluindo a série W1/W2/W3, a continuidade de C2 após Stop de C1, o silêncio após o último Stop e o fecho dos processos e da sessão. O `clean verify` JDK21 passou com 1740 testes. O agregado `metrics.csv` contém 140 linhas das quatro execuções aprovadas com o JAR revisto, com os contadores de captura distintos dos contadores da aplicação. [Fecho de V-025-A](../014-core/closure-walkthrough.md) · [Relatório de Test](test-walkthrough.md) · [Métricas](../../../experiments/scenario-1/metrics.csv) · [Proveniência das métricas](../../../experiments/construction/029-core/closure-01/metrics.json)

Os originais e os negativos foram preservados. A correção da cache trata o descarte observado na ocorrência instrumentada em R. A lacuna canónica de 601 e as faltas anteriores de W2/W3 continuam sem causa confirmada. [Diagnóstico em R](../../../experiments/construction/029-core/diagnosis-relay-jfr-01/README.md) · [Negativo canónico](../../../experiments/scenario-1/runs/imp025-technical-04/analysis.json)

O 029-core e a sua história ficam `complete`. IMP-025 e TASK-025 ficam **DONE**. O 015-core fica elegível e mantém-se planeado. A unidade 006-core e a PHASE-06 continuam em curso. [Conclusão do bolt](../../../experiments/construction/029-core/closure-01/bolt-complete.log)
