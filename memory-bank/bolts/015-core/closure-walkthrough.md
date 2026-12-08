---
bolt: "015-core"
implementation: "IMP-026"
status: complete
completed: "2026-12-08T16:29:55Z"
---
# Fecho do 015-core e IMP-026

Luis aprovou Test e G-CORE e dispensou a repetição manual completa. A sua tentativa pessoal de A1 confirmou o canvas e terminou durante o baseline com a sessão removida. O relatório conserva `INCONCLUSIVE`. A aprovação e a dispensa têm registo próprio. [Aprovação e arquivo](../../../experiments/construction/015-core/test-approval-01/README.md) · [Relatório pessoal](../../../experiments/scenario-2/failures/runs/imp026-20261208T162132Z-4f7f1adc/run/manual-report.json)

A série V-026-A tem três resultados positivos para A1–A6 e D22 com o JAR aprovado. A5 passou 3/3 com o oráculo revisto, na classe de reconvergência IP seguida de reconexão R1↔R2. Os `FAIL` e inconclusivos históricos foram preservados. Os 93 PCAPs técnicos e pessoais foram verificados por SHA-256 e incluídos num único arquivo Git de cerca de 21 MB, com os bytes e caminhos originais. A regressão arquivada de JDK21 teve 1 740 testes sem falhas, erros ou omissões. [Matriz consolidada](../../../experiments/construction/015-core/test-a5-oracle-01/matrix.json) · [A5](../../../experiments/construction/015-core/test-a5-oracle-01/report.md) · [Regressão](../../../experiments/construction/015-core/test-01/regression/maven.log)

Luis confirmou o parecer final favorável de Waheed desta versão. O commit `1889f286258cf4ca2bc641f4d55c50f96ccc0038` foi integrado por fast-forward em `main` local a partir de `bb4bf3a46202f62d71ec535b5a7fb09417a26374`. Conferiram 16 hashes SHA-256 extraídos de `main`, incluindo o JAR, XML, auxiliares, matriz, relatório pessoal e arquivo de capturas. A reconstrução da evidência a partir do Git verificou 46 manifestos completos de checksums. O V-ADD final passou com zero erros. [Parecer comunicado por Luis](../../../experiments/construction/015-core/test-approval-01/approval.json) · [Verificação da integração](../../../experiments/construction/015-core/test-approval-01/integration.json) · [V-ADD](../../../experiments/construction/015-core/test-approval-01/v-add-closure.md)

O bolt `015-core` e a história ficam `complete`. **IMP-026 está DONE**. A TASK-026 permanece em curso até à parte B, V-026-B no `030-core`.
