---
stage: closure
bolt: "027-video"
completed: "2026-12-01T12:34:39Z"
---
# IMP-021 / 027-video — DONE

Fecho e commits autorizados explicitamente pelo utilizador, após aprovação de
Test/V-022 e do manual pessoal de Luis. O utilizador confirmou também:
«Waheed reviu e aprovou esta versão». [Registo da revisão](../../../experiments/construction/027-video/closure-01/review-confirmation.json).
Não se inventa uma revisão registada no GitHub; a fonte é essa confirmação.

A versão revista foi efetivamente integrada na branch local main por merge
fast-forward, num worktree temporário, antes da cascata de conclusão:
`09e72f3d23b168c934ad6c9359eb612e435b9ee5`.
[Prova da integração](../../../experiments/construction/027-video/integration-01/integration-proof.json):
73 hashes Java/POM conferidos na main e JAR fixado idêntico. O worktree foi
removido e Denji manteve-se ativa. Não houve push.

## Resultado da cascata

O script original `node .specsmd/aidlc/scripts/bolt-complete.cjs 027-video`
executou com exit0: bolt in-progress→complete, uma história planned→complete,
implemented=true, zero erros. TASK-022 DONE. A unidade005 permaneceu em
progresso, com dois bolts não concluídos; o intent e PHASE-05 não foram fechados.
[Saída completa](../../../experiments/construction/027-video/closure-01/bolt-complete-02.log).
Total atual:23 bolts complete,0 in-progress,12 planned. Nenhum outro IMP iniciado.
013-video apenas recebeu blocks=false derivado das dependências concluídas;
continua planned, sem started/current_stage/stages_completed novos.

## Evidência aceite e preservada

- [Test](ddd-03-test-report.md): V-022/F01–F20,20 famílias/40 testes; regressão
  JDK21 clean verify1652/0/0/0,28XML. São1612 históricos mais40 novos. Fontes
  iguais por hash, sem build/testes Java repetidos depois da aceitação.
- [Manual pessoal Luis](../../../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json):
  sete etapas confirmadas, exit0; SHA-256
  `d1c14fd527a070f5e23cddcf741fe9ad25582e4fdd4a2c3dfd46ce66397a7103`.
  [Aceitação posterior](../../../experiments/construction/027-video/test-acceptance-01/acceptance.json)
  separada dos reports originais, que continuam intactos.
- JAR fixado de670789bytes, SHA-256
  `76c61122deef69387e4fcd111d33957ed1139146d0212a7295b48afd71620b96`;
  [manifesto das73 fontes/POM e proveniência](../../../experiments/construction/027-video/test-01/fixed-artifact.json).
- Produção FrameAssembler.java:
  `8b6208dda05714cf12b15a541d895a1ac37f1c7cb1e5ee153938a11b696f9ad7`.
  FrameAssemblerTest.java:
  `5a0d2e853a9eee4c05923c73d04827ce97a0109e0e0ee5a0f36704c0d12681de`.
- LOCAL-01: patch documental exclusivo de oito caminhos autorizado, V-ADD na
  árvore real e validador inalterado; originais e negativos preservados. Os
  dois templates locais ignorados não foram forçados para Git; o patch exato
  e os seus originais estão na evidência versionada.

## Incidentes de ferramenta e limites

A primeira execução da cascata parou antes de alterar metadados: faltava
`fs-extra` no ambiente Node. [Negativo original](../../../experiments/construction/027-video/closure-01/bolt-complete.log)
preservado. A execução seguinte usou fs-extra11.3.4/js-yaml4.1.1 em diretório
temporário, obtidos da cache npm offline, sem scripts de instalação. Produção,
POM, script specsmd e validador inalterados. O YAML gerado foi preservado e
serializado no formato JSON/YAML já aceite pelo validador, mantendo os valores
da cascata. Não se alterou o framework para o fazer passar.

Whitespace dos logs/XML/inputs brutos foi preservado em Git, sem o confundir
com código/documentação escritos: estes passaram verificação separada.
[Decisão e ocorrências](../../../experiments/construction/027-video/commit-01/whitespace-decision.json).

FrameAssembler continua biblioteca autónoma: contexto confiado, relógio/sink
controlados, advanceTime/nextDeadline. O chamador deve efetuar ticks mesmo sem
datagramas. Não se entregou integração App/player/scheduler, reprodução de vídeo
ou nova composição de streaming. A integração em main é integração de versão
no repositório, distinta dessa composição funcional futura. Limites de payload
não garantem consumo total da JVM.

O negativo histórico R17 inicial continua sem causa estabelecida. Integração
com métricas controladas e regressão verde não demonstram essa causa. Negativos
JShell, históricos e remoções da demo permanecem preservados.

Sem push, novo IMP ou gates externos adicionais. PHASE-06/07 e pendências
anteriores de TASK-020 não são concluídas por este fecho.
