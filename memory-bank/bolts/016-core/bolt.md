---
id: "016-core"
unit: "006-core"
intent: "001-ott-streaming"
type: "simple-construction-bolt"
status: "complete"
stories: ["003-validar-cenario-complexo-com-duas-origens-e-cinco-clientes"]
created: "2026-11-02T15:02:08Z"
updated: "2026-12-09T14:51:09Z"
started: "2026-12-09T13:26:56Z"
completed: "2026-12-09T14:51:09Z"
current_stage: null
stages_completed: [{"name":"plan","completed":"2026-12-09T13:32:29Z","artifact":"implementation-plan.md"},{"name":"implement","completed":"2026-12-09T13:49:19Z","artifact":"implementation-walkthrough.md"},{"name":"test","completed":"2026-12-09T14:51:09Z","artifact":"test-walkthrough.md"}]
requires_bolts: ["028-video", "030-core"]
enables_bolts: ["031-core"]
requires_units: ["005-video"]
blocks: false
complexity:
  avg_complexity: 2
  avg_uncertainty: 2
  max_dependencies: 3
  testing_scope: 3
execution_agent: "construction"
source_phase: "PHASE-06"
source_tasks: ["TASK-027"]
source_task_order: ["TASK-027"]
implementation_tasks: ["IMP-028"]
size: "M"
validation_ids: ["V-027"]
test_ids: ["V-027"]
external_gates: ["G-CORE"]
adr_ids: ["ADR-008", "ADR-011", "ADR-024"]
requirements: ["CON-001", "INT-001", "INT-002", "NFR-002", "REQ-007", "REQ-012", "REQ-013", "REQ-020"]
architecture_source: "add.md"
---
# Bolt 016-core — Validar quatro streams e cinco clientes

## Fonte normativa e âmbito

Ler [IMP-028](../../../add.md#imp-028) e as ADR aí indicadas antes de qualquer etapa. Este bolt executa **uma** tarefa atómica; o ADD define o que construir, como e porquê. Fonte legada: [TASK-027](../../../docs/tasks/PHASE-06/TASK-027.md).

## História, dependências e gates

- [ ] [003-validar-cenario-complexo-com-duas-origens-e-cinco-clientes](../../intents/001-ott-streaming/units/006-core/stories/003-validar-cenario-complexo-com-duas-origens-e-cinco-clientes.md).
- Dependências: [028-video](../028-video/bolt.md), [030-core](../030-core/bolt.md).
- Unidade: [006-core](../../intents/001-ott-streaming/units/006-core/unit-brief.md).
- Gates: G-CORE.

## Etapas e validação

1. [x] **plan** → [Plan de V-027](implementation-plan.md), aprovado.
2. [x] **implement** → [Implement aprovado](implementation-walkthrough.md).
3. [x] **test** → [Matriz V-027 e fecho administrativo](test-walkthrough.md);
   encerrada sem aprovação dos resultados.

Tipo: [simple-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/simple-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [ ] Mínimo de dois servidores com dois vídeos cada demonstrado no CORE.
- [ ] Cinco clientes e rotas alternativas têm evidência.
- [ ] Falhas e isolamento são descritos com limites.
- [ ] Validação V-027 executada e evidência ligada no progresso.

As recolhas diagnósticas com carimbos de C3.1, C3.2 e C3.4 foram
fechadas e consolidadas em [receção dos logs](../../../experiments/scenario-3/test-receipts-01/report.md).
Em C3.1, a correlação mantém FAIL: cinco perdas de autoridade ocorreram
enquanto frames completos continuavam a chegar pelos dois relays. A ordem
interna da revogação permanece indeterminada; a proposta Java está separada
e não foi aplicada. Os resultados da matriz não mudam: 3 FAIL e 1
INCONCLUSIVE. Test, V-027 e G-CORE continuam pendentes de revisão humana e
parecer de Fillmore.

Por autorização explícita de Luis, o bolt e a etapa Test ficam encerrados
administrativamente. Isto não aprova a matriz, não satisfaz os critérios de
aceitação acima e não fecha TASK-027: a revisão humana, o parecer de Fillmore,
V-027 e G-CORE permanecem pendentes.

## Evidência e fecho

- Testes: V-027, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-028](../../../add.md#imp-028).
- Prova futura: `experiments/construction/016-core/` e relatório local do bolt.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.
