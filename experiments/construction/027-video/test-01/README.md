# IMP-021 — Test técnico e manual preparado

Implement aprovado; Test em curso. O [relatório](../../../../memory-bank/bolts/027-video/ddd-03-test-report.md)
e o [manual pessoal](../../../../memory-bank/bolts/027-video/manual-humano.md)
distinguem consolidação técnica, repetição humana e aprovação.

- [Entrada preservada](entry-state.json): 73 hashes Java/POM e 190 evidências anteriores.
- [Artefacto fixado](fixed-artifact.json), [SHA-256](SHA256SUMS): JAR copiado da
  regressão de Implement, sem rebuild e sem mudança de bytes aprovados.
- [V-022 consolidado](V-022-consolidated.json), [matriz F01–F20](F01-F20-matrix.md):
  20 famílias, 40 testes, nomes/XML de origem e subconjunto do manual.
- Regressão JDK21 já executada em Implement: 1652/0/0/0, 28 XML; 1612 históricos
  e40 novos. Fontes iguais por hash, sem nova execução redundante de Maven.
- [Ensaio automático do roteiro](../test-manual-runs/20261201T121537Z-cf0f7420/report.json):
  sete etapas, exit0, operador Codex, sem confirmação humana ou aprovação Test.
- [Controlo do lançador Java21](source-launcher-control/result.json) e
  [negativos do verificador](verifier-controls/result.json): rejeitar exit0 com
  falha/sem PASS, PASS contraditório com FAIL e execução humana sem terminal.

Dois negativos do lançador JShell foram preservados, sem os atribuir à produção:
[primeiro](../test-manual-runs/20261130T192748Z-ab0edbd9/report.json) e
[segundo](../test-manual-runs/20261130T192848Z-e20ee60b/report.json). Ambos falham
a resolver a classe auxiliar `$JShell$…$Scenario` antes de executar os vetores;
a causa interna do JShell não foi estabelecida. Logs, scripts completos e
versões dos auxiliares ficam em `manual-tools-initial/` e
`manual-tools-jshell-second/`. A alternativa usa o compilador de fontes Java21,
sem modificar o JAR, as fontes aprovadas ou os testes.

Expiração depende do chamador/tick explícito. Não se alega integração
App/player/scheduler, transporte UDP, JPEG descodificado ou vídeo apresentado.
O R17 inicial histórico continua sem causa estabelecida; estes resultados não
explicam esse negativo. LOCAL-01 e os seus originais/ensaios mantêm-se preservados.

Manual pessoal, aprovação Test, revisão Waheed e integração pendentes. Sem
fecho, commits, push ou início de outro IMP.
