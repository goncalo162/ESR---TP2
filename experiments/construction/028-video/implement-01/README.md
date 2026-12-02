# IMP-023 — Implement para revisão

Plan/Q-C-57 B/Q-C-58/ADR-036 aprovados e incorporados antes de Java.
[Walkthrough](../../../../memory-bank/bolts/028-video/implementation-walkthrough.md), [matriz I01–I24](I01-I24-matrix.md),
[oráculos/XML](I01-I24-results.json), [processos TCP/UDP reais](process-evidence.json).
Nono caminho exclusivo Q-C-59: [autorização](q-c-59-proposal/authorization.json),
[patch exato](q-c-59-proposal/resolution.patch), negativo e SourceLoopLifecycleTest.

[Último clean verify JDK21](regression-03/result.json):1709/0/0/0,33XML,
1686 históricos+23 novos,79 fontes/POM; JAR747311bytes SHA-256
`054226a9553546b1a49054e75c2899f8bca572b04f89d75fe252c7f78045a6d4`. Arquivo completo imediato de XML/JAR, sem novas execuções
após esta consolidação. Isto é verificação de Implement, não aprovação de Test.

Negativos preservados: catálogo visível sem métrica, cleanup EOF/loop, exceção
secundária do callback, warmup inicial, fixtures de recuperação/media.base e
compatibilidade Snapshot/saída limitada (regression-01:1708/3/0/0).
Regressão02:1708/0/0/0; depois foi acrescentado o casoMAX, foco aprovado e
regressão03 completa1709/0/0/0. Metadados Maven gerados guardados/restaurados,
sem alterar fontes de produção/testes além do âmbito ou enfraquecer validador.

[Preservação/âmbito](verification.json), [V-ADD final](v-add-final.md).
I23/G-GUI e ensaio humano dos quatro binários completos aprovados pela composição
real continuam pendentes; fixtures não os substituem. [LOCAL-01/TASK-020](local-01-reconciliation.json)
abertas, sem manual/revisão Denji presumidos. Waheed/integração para DONE;
sem Test,fecho,commits,push,outro IMP ou gates externos novos. R17 sem causa conhecida.
