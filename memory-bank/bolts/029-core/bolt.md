---
id: "029-core"
unit: "006-core"
intent: "001-ott-streaming"
type: "simple-construction-bolt"
status: "in-progress"
stories: ["005-medir-partilha-no-cenario-de-quatro-nos"]
created: "2026-11-02T15:36:48Z"
updated: "2026-12-05T16:37:16Z"
started: "2026-12-05T15:41:31Z"
completed: null
current_stage: "implement"
stages_completed: [{"name":"plan","completed":"2026-12-05T16:09:26Z","artifact":"implementation-plan.md"}]
requires_bolts: ["014-core", "028-video"]
enables_bolts: ["015-core"]
requires_units: ["005-video"]
blocks: false
complexity:
  avg_complexity: 2
  avg_uncertainty: 2
  max_dependencies: 3
  testing_scope: 3
execution_agent: "construction"
source_phase: "PHASE-06"
source_tasks: ["TASK-025"]
source_task_order: ["TASK-025"]
implementation_tasks: ["IMP-025"]
size: "M"
validation_ids: ["V-025"]
test_ids: ["V-025-B"]
external_gates: ["G-CORE"]
adr_ids: ["ADR-001", "ADR-008", "ADR-011", "ADR-024"]
requirements: ["CON-001", "INT-001", "INT-002", "NFR-004", "REQ-011", "REQ-020", "REQ-023"]
architecture_source: "add.md"
---
# Bolt 029-core — Medir partilha no cenário de quatro nós

## Fonte normativa e âmbito

Ler [IMP-025](../../../add.md#imp-025) e as ADR aí indicadas antes de qualquer etapa. Este bolt executa **uma** tarefa atómica; o ADD define o que construir, como e porquê. Fonte legada: [TASK-025](../../../docs/tasks/PHASE-06/TASK-025.md).

## História, dependências e gates

- [ ] [005-medir-partilha-no-cenario-de-quatro-nos](../../intents/001-ott-streaming/units/006-core/stories/005-medir-partilha-no-cenario-de-quatro-nos.md).
- Dependências: [014-core](../014-core/bolt.md), [028-video](../028-video/bolt.md).
- Unidade: [006-core](../../intents/001-ott-streaming/units/006-core/unit-brief.md).
- Gates: G-CORE.

## Etapas e validação

1. [x] **plan** → `implementation-plan.md`; validar a etapa contra IMP-025 e as ADR do ADD.
2. [ ] **implement** → `implementation-walkthrough.md`; validar a etapa contra IMP-025 e as ADR do ADD.
3. [ ] **test** → `test-walkthrough.md`; validar a etapa contra IMP-025 e as ADR do ADD.

Tipo: [simple-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/simple-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [ ] Duas saídas recebem a mesma stream com uma cópia por chave no tronco estável sem perda configurada.
- [ ] Parar um consumidor preserva o outro; depois do último stop a poda remove vídeo no prazo medido.
- [ ] Capturas e contadores correspondem a ligações lógicas e manifestos identificam a versão/condições.

## Evidência e fecho

- Testes: V-025-B, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-025](../../../add.md#imp-025).
- Prova futura: `experiments/construction/029-core/` e relatório local do bolt.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.

## Checkpoint Plan — proposta,por aprovar

[Plano](implementation-plan.md):base8f88fd2a,dependências014/028 concluídas.
V-025-B por executar:três PCAPs canónicos emR,correlação por chave/bytes,
W1/W2/W3 fixas,Stops/poda medida,perdas de captura e cleanup físicos.
LOCAL01/02 propõem media de origem equivalente porhash e contadores PCAP+video,
sem contadores internos por peer inventados. Plan não aprovado;stages_completed
permanece vazio. G-CORE desta parte,manual,Denji e integração pendentes.
Sem sessão,Implement,Java/topologia/infraestrutura,staging,commits ou push.

## Plan aprovado;apenas Implement autorizado

Utilizador aprovou LOCAL01/02,3repetições,60s e meta operacional7s (não SLA).
Implement em curso;prova CORE interrompida antes do arranque por falta do socket
Docker/runtime temporário. Preparação offline continua;sem instalações ou
infraestrutura alterada. Test,G-CORE,manual humano,Denji e integração pendentes.

## Checkpoint Implement — para revisão,sem Test

[Walkthrough](implementation-walkthrough.md).49 testes offline do analisador/
coletor passaram;negativos01–03 preservados. Sem testes históricos enfraquecidos.
metrics.csv só tem cabeçalho,sem medições inventadas. A prova CORE afetada foi
interrompida:docker ps não liga ao socket e o runtime temporário anterior falta.
Nenhuma sessão/JVM/captura real,instalação ou infraestrutura alterada. Ferramentas
e manual preparados;integração real por validar. G-CORE,V-025-B,manual humano,
Test,Denji e integração pendentes. ApenasPlan emstages_completed;sem fecho.
