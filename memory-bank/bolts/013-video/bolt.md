---
id: "013-video"
unit: "005-video"
intent: "001-ott-streaming"
type: "simple-construction-bolt"
status: "complete"
stories: ["005-apresentar-catalogo-e-video-numa-janela-swing"]
created: "2026-11-02T15:02:08Z"
updated: "2026-12-01T15:16:14Z"
started: "2026-12-01T12:42:55Z"
completed: "2026-12-01T15:16:14Z"
current_stage: null
stages_completed: [{"name": "plan", "completed": "2026-12-01T12:55:27Z", "artifact": "implementation-plan.md"}, {"name": "implement", "completed": "2026-12-01T14:39:29Z", "artifact": "implementation-walkthrough.md"}, {"name": "test", "completed": "2026-12-01T15:08:21Z", "artifact": "test-walkthrough.md"}]
requires_bolts: ["009-arvores", "027-video"]
enables_bolts: ["028-video"]
requires_units: ["004-arvores"]
blocks: false
complexity:
  avg_complexity: 2
  avg_uncertainty: 2
  max_dependencies: 3
  testing_scope: 2
execution_agent: "construction"
source_phase: "PHASE-05"
source_tasks: ["TASK-023"]
source_task_order: ["TASK-023"]
implementation_tasks: ["IMP-022"]
size: "M"
validation_ids: ["V-023"]
test_ids: ["V-023"]
external_gates: ["G-GUI"]
adr_ids: ["ADR-006", "ADR-024"]
requirements: ["INT-001", "INT-002", "REQ-015", "REQ-016", "REQ-018"]
architecture_source: "add.md"
---
# Bolt 013-video — Apresentar catálogo e vídeo Swing

## Fonte normativa e âmbito

Ler [IMP-022](../../../add.md#imp-022) e as ADR aí indicadas antes de qualquer etapa. Este bolt executa **uma** tarefa atómica; o ADD define o que construir, como e porquê. Fonte legada: [TASK-023](../../../docs/tasks/PHASE-05/TASK-023.md).

## História, dependências e gates

- [x] [005-apresentar-catalogo-e-video-numa-janela-swing](../../intents/001-ott-streaming/units/005-video/stories/005-apresentar-catalogo-e-video-numa-janela-swing.md).
- Dependências: [009-arvores](../009-arvores/bolt.md), [027-video](../027-video/bolt.md).
- Unidade: [005-video](../../intents/001-ott-streaming/units/005-video/unit-brief.md).
- Gates: G-GUI.

## Etapas e validação

1. [x] **plan** → `implementation-plan.md`; validar a etapa contra IMP-022 e as ADR do ADD.
2. [x] **implement** → `implementation-walkthrough.md`; validar a etapa contra IMP-022 e as ADR do ADD.
3. [x] **test** → `test-walkthrough.md`; validar a etapa contra IMP-022 e as ADR do ADD.

Tipo: [simple-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/simple-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [x] Janela reproduz frames de conteúdo identificável.
- [x] Seleção e stop respeitam uma subscrição local.
- [x] Rede e descodificação não bloqueiam EDT.
- [x] Validação V-023 executada e evidência ligada no progresso.

## Evidência e fecho

- Testes: V-023, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-022](../../../add.md#imp-022).
- Prova futura: `experiments/construction/013-video/` e relatório local do bolt.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.

## Plan preparado para revisão — 2026-12-01T12:49:07Z

[implementation-plan.md](implementation-plan.md), Q-C-55/56 por aprovar. Três caminhos
preservados; fronteira autónoma/portas versus composição App apresentada antes
de código. Limites/EDT/decode/ownership/shutdown e U01–U20/V-023 planeados;
sem presumir notificações/ACK/contexto reais ou scheduler já ligado.
G-GUI existente exige janela real, sem sucesso visual headless. Apenas inspeção
de fontes, nenhum Java/POM alterado, Maven/testes/GUI ou Implement executados.

status=in-progress, current_stage=plan, stages_completed=[], completed=null.
Plan não aprovado; história005 planned, TASK-023 IN PROGRESS, unidade/fase em
progresso. Regressão JDK21/manual gráfico aplicável antes de aprovar Test,
revisão final Fillmore/integração para DONE; sem gates externos novos.
IMP-021/evidências, remoções da demo e R17 inicial sem causa preservados.
Sem commits/push/outro IMP. [Evidência](../../../experiments/construction/013-video/plan-01/README.md).

## Plan/Q-C-55 A/Q-C-56 aprovados; Implement para revisão — 2026-12-01T13:32:43Z

[Walkthrough](implementation-walkthrough.md), somente StreamingClient/VideoPlayer/VideoPlayerTest.
Portas explícitas de subscrição/retirada confirmada, correlação e JPEG/EDT/worker
limitados; sem App/UDP/assembler/tick integrado. UNWIRED recusado. U01–U19:
31 testes; clean verify JDK21 final1683/0/0/0,29XML. U20/manual gráfico real/
G-GUI não executados e V-023 consolidado pendente. Primeiros negativos e
regressão anterior preservados; nenhuma remoção histórica ou alteração externa.

current_stage=implement, stages_completed=[plan], completed=null. Implement
não aprovado; história005 planned, TASK-023/unidade/fase in-progress. Sem
Test/fecho/commits/push/outro IMP. G-GUI/manual humano antes de aprovar Test,
Fillmore/integração obrigatórios para DONE; sem gates externos adicionais.
R17 inicial sem causa e evidências/negativos de IMP-021 preservados.

## Implement continua pendente; correção Q-C-56/U12/U17 para revisão — 2026-12-01T14:32:45Z

[Walkthrough](implementation-walkthrough.md), [negativo](../../../experiments/construction/013-video/implement-cleanup-01/negative-01/result.json) e
[regressão atual](../../../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json):34 testes do presenter/1686 totais JDK21,
29XML, sem falhas/erros/skips. IOException de leitura com cleanup inesperado
RuntimeException/Error agora produz FAILED, primária e secundária verificáveis,
sem novo decode. Controlo com cleanup bem-sucedido permanece recuperável.
31 testes anteriores intactos; sem novos caminhos/alteração de portas ou quotas.
current_stage=implement, stages_completed=[plan], completed=null. Implement não
aprovado; U20/G-GUI/manual gráfico humano/V-023 consolidado/Test/Fillmore/
integração pendentes. Sem fecho/commits/push/outro IMP ou gates novos.
Originais/negativos/R17 sem causa e composição App futura preservados.

## Implement aprovado; Test técnico e manual gráfico preparados — 2026-12-01T14:53:34Z

[Test](test-walkthrough.md), [manual pessoal](manual-grafico.md) e [V-023 consolidado no estado atual](../../../experiments/construction/013-video/test-01/V-023-consolidated.json).
U01–U19/34 testes PASS; U20/G-GUI pessoal pendente. Mesmos74 inputs e JAR
da regressão aceite1686/0/0/0,29XML, sem rebuild. Quatro binários completos
com hashes aprovados disponíveis. Ensaio automático do roteiro passou fontes/
amostras/seleção/stop/cleanup, mas não houve janela real nem manual humano.
Portas controladas identificadas; UNWIRED recusado. Sem App/UDP/assembler/tick
integrado; builder de Frame só fixture em memória, sem ingress/scheduler.

current_stage=test, stages_completed=[plan,implement], completed=null. Test
não aprovado; Fillmore/integração para DONE, sem novo gate externo. Sem
fecho/commits/push/outro IMP; negativos e R17 inicial sem causa preservados.

## Test aprovado; fecho preparado para revisão — 2026-12-01T15:08:21Z

[Test](test-walkthrough.md), [execução pessoal de Luis](../../../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json),
[confirmação posterior separada](../../../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json)
e [preparação do fecho](closure-review.md). Sete etapas confirmadas, janela
real e quatro vídeos vistos segundo confirmação explícita do utilizador;
V-023/U20/G-GUI/Test aprovados. U01–U19:34 PASS, regressão JDK21 aceite1686/0/0/0,
29XML; fontes74/JAR e evidências inalterados, sem novo build.

Critérios acima validados na biblioteca e portas controladas aprovadas; não
provam subscrição/streaming operacional na App. UNWIRED recusa; composição
App/UDP/assembler/tick reservada a IMP-023. Negativos/R17 sem causa preservados.
status=in-progress, current_stage=test, stages_completed=[plan,implement,test],
completed=null; história005 planned e TASK-023/unidade/fase em progresso.
Fillmore e integração pendentes para DONE. Sem fecho/commits/push/outro IMP;
nenhum gate externo adicional. Secções anteriores são checkpoints históricos.

## IMP-022 — DONE após revisão e integração local (2026-12-01T15:16:14Z)

[Fecho](../../../memory-bank/bolts/013-video/closure-walkthrough.md), [Fillmore confirmado pelo utilizador](../../../experiments/construction/013-video/closure-01/review-confirmation.json)
e [integração local da versão](../../../experiments/construction/013-video/integration-01/integration-proof.json),commit `a193014eb70c191dd8e2929ac33f68d7c0029062`.
Test/V-023/U20/G-GUI e manual gráfico pessoal Luis de sete etapas aprovados;
confirmação posterior dos quatro vídeos separada, originais/capturas/hashes e
negativos preservados.34 testes do presenter,regressão JDK21 aceite1686/0/0/0,
29XML,sem novo build após a aceitação;74 fontes/POM e JAR iguais por hash.

Cascata oficial exit0:013-video/história005 complete,implemented=true,
current_stage=null; TASK-023 DONE.24 bolts complete,0 in-progress,11 planned.
Unidade005/PHASE-05 em progresso,PHASE-06/07 TODO;028-video/IMP-023 apenas
planned e desbloqueado pelas dependências,sem iniciar outro IMP.
Integração funcional App/UDP/assembler/tick fica IMP-023;prova com portas
controladas,UNWIRED recusa. R17 inicial sem causa conhecida. Sem push nem
novos gates externos; remoções da demo e históricos mantidos.
