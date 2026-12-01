---
id: "027-video"
unit: "005-video"
intent: "001-ott-streaming"
type: "ddd-construction-bolt"
status: "complete"
stories: ["004-reconstituir-frames-com-buffers-e-prazo-limitados"]
created: "2026-11-02T15:36:48Z"
updated: "2026-12-01T12:34:39Z"
started: "2026-11-30T16:16:23Z"
completed: "2026-12-01T12:34:39Z"
current_stage: null
stages_completed: [{"name": "model", "completed": "2026-11-30T16:32:38Z", "artifact": "ddd-01-domain-model.md"}, {"name": "design", "completed": "2026-11-30T18:22:54Z", "artifact": "ddd-02-technical-design.md"}, {"name": "adr", "completed": "2026-11-30T18:33:23Z", "artifact": "adr-review.md"}, {"name": "implement", "completed": "2026-11-30T19:23:43Z", "artifact": "implementation-walkthrough.md"}, {"name": "test", "completed": "2026-12-01T12:24:07Z", "artifact": "ddd-03-test-report.md"}]
requires_bolts: ["009-arvores", "012-video"]
enables_bolts: ["013-video"]
requires_units: ["004-arvores"]
blocks: false
complexity: {"avg_complexity": 3, "avg_uncertainty": 1, "max_dependencies": 2, "testing_scope": 2}
execution_agent: "construction"
source_phase: "PHASE-05"
source_tasks: ["TASK-022"]
source_task_order: ["TASK-022"]
implementation_tasks: ["IMP-021"]
size: "M"
validation_ids: ["V-022"]
test_ids: ["V-022"]
external_gates: []
adr_ids: ["ADR-002", "ADR-006", "ADR-016", "ADR-018", "ADR-024"]
requirements: ["INT-001", "INT-002", "NFR-001", "NFR-003", "REQ-015", "REQ-018", "REQ-021"]
architecture_source: "add.md"
---
# Bolt 027-video — Reconstituir frames com prazo

## Fonte normativa e âmbito

Ler [IMP-021](../../../add.md#imp-021) e as ADR aí indicadas antes de qualquer etapa. Este bolt executa **uma** tarefa atómica; o ADD define o que construir, como e porquê. Fonte legada: [TASK-022](../../../docs/tasks/PHASE-05/TASK-022.md).

## História, dependências e gates

- [x] [004-reconstituir-frames-com-buffers-e-prazo-limitados](../../intents/001-ott-streaming/units/005-video/stories/004-reconstituir-frames-com-buffers-e-prazo-limitados.md).
- Dependências: [009-arvores](../009-arvores/bolt.md), [012-video](../012-video/bolt.md).
- Unidade: [005-video](../../intents/001-ott-streaming/units/005-video/unit-brief.md).
- Gates: nenhum adicional.

## Etapas e validação

1. [x] **model** → `ddd-01-domain-model.md`; validar a etapa contra IMP-021 e as ADR do ADD.
2. [x] **design** → `ddd-02-technical-design.md`; validar a etapa contra IMP-021 e as ADR do ADD.
3. [x] **adr** → `adr-review.md`; validar a etapa contra IMP-021 e as ADR do ADD.
4. [x] **implement** → `implementation-walkthrough.md`; validar a etapa contra IMP-021 e as ADR do ADD.
5. [x] **test** → `ddd-03-test-report.md`; validar a etapa contra IMP-021 e as ADR do ADD.

Tipo: [ddd-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/ddd-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [x] Reordenação não corrompe frames completos.
- [x] Perda e overflow têm fim e razão observáveis.
- [x] Não existe espera ilimitada por um fragmento.
- [x] Validação V-022 executada e evidência ligada no progresso.

## Evidência e fecho

- Testes: V-022, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-021](../../../add.md#imp-021).
- Prova futura: `experiments/construction/027-video/` e relatório local do bolt.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.

## Model preparado para revisão — 2026-11-30T16:24:02Z

[Modelo](ddd-01-domain-model.md) de janela de receção, montagens, ordenação,
coerência, validade e isolamento, incluindo propostas Q-C-53/54. Dois caminhos
do ADD mantidos; sem APIs reais presumidas ou fonte lido/analisado/alterado.
F01–F20/V-022 planeados/não executados. V-ADD interrompido antes da validação
estrutural por parse de id da história008, inalterada; não aprovado (LOCAL-01).
[Evidência documental](../../../experiments/construction/027-video/model-01/README.md).
current_stage=model, stages_completed=[], completed=null; Model por aprovar.
História004 planned; TASK-022 IN PROGRESS só em Model. Sem Design/ADR/Implement,
Java/Maven/testes, commits/push ou outro IMP. Fecho: testes/regressão JDK21,
manual humano aplicável antes de aprovar Test, revisão Waheed e integração.
Sem gates externos adicionais; preservar negativos/demo removida/R17 sem causa.

## Model/Q-C-53/54 aprovados; Design para revisão — 2026-11-30T16:41:23Z

[Design](ddd-02-technical-design.md) com M→D→O, desempates, ring512/MAX, contexto,
tick/próximo prazo, recusa e reentrância. Apenas dois caminhos futuros; sem
APIs reais presumidas ou fontes Java lidos/analisados/alterados. current_stage=design,
só Model em stages_completed; Design por aprovar, história004 planned,
completed=null. F01–F20/V-022 não executados; sem Implement/commits/push/outroIMP.
blocks=false derivado das dependências009/012 complete; nenhuma dependência
alterada. LOCAL-01 e negativos preservados; correção documental apresentada,
sem aplicação/validador alterado ou aprovação V-ADD real. Regressão JDK21,
manual aplicável antes de Test, Waheed e integração mantidos; sem novos gates.

## Design aprovado; ADR preparada e LOCAL-01 resolvido — 2026-11-30T18:28:46Z

[Revisão](adr-review.md) A01–A06 sobre APIs reais para aprovação. Sem impedimento
identificado para biblioteca nos dois caminhos; sem integração/scheduler/App/
player presumidos. Cópias reais, contexto, tempo/reentrância e memória conferidos.
Só Model/Design em stages_completed; current_stage=adr, história004 planned,
completed=null. Código/POM/testes inalterados; F01–F20/V-022 por executar.
Patch documental de oito paths aplicado por autorização explícita, originais/
ensaios preservados e V-ADD real0 erros antes de resolver LOCAL-01. Nenhum
validador enfraquecido, sem force-add de documentos locais. Sem Implement,
commits/push/outro IMP. Regressão JDK21/manual aplicável/Waheed/integração mantidos.

## ADR A01–A06 aprovada; Implement para revisão — 2026-11-30T18:54:26Z

[Walkthrough](implementation-walkthrough.md), dois caminhos Java novos. Biblioteca com
contexto confiado, tempo/nextDeadline, ring512/MAX e sink explícito, sem ligar
App/player/scheduler. F01–F20 executados:40/40; regressão clean verify JDK21
1652/0/0/0,28 XML. Histórico1612 inalterado; nenhuma remoção de teste/asserção/
prazo ou correção externa. Metadados Maven gerados preservados e repostos aos
bytes de entrada; não são mudanças de código. CODESTYLE.md consultado.

current_stage=implement, só Model/Design/ADR em stages_completed. Implement
por aprovar; V-022 consolidado/Test, manual aplicável, Waheed e integração
pendentes. completed=null, sem fecho/commits/push/outro IMP/gates novos.
LOCAL-01/negativos/remoção da demo e R17 inicial sem causa estabelecida preservados.

## Implement aprovado; Test técnico consolidado — 2026-12-01T12:19:41Z

[Relatório Test](ddd-03-test-report.md), [manual pessoal](manual-humano.md) e
[V-022/F01–F20](../../../experiments/construction/027-video/test-01/V-022-consolidated.json):20 famílias/40 testes.
Fontes/POM73 e JAR idênticos por hash à regressão JDK21 aceite1652/0/0/0,
28XML; sem rebuild. Ensaio automático sete etapas exit0 e controlos negativos
do verificador preservados. Falhas JShell auxiliares guardadas separadamente;
nenhuma alteração ao código/testes aprovados ou integração App/player/scheduler.

current_stage=test, stages_completed=[model,design,adr,implement], completed=null.
Manual pessoal do utilizador pendente; Test não aprovado. Waheed/integração
para DONE, sem fecho/commits/push/outro IMP. LOCAL-01, remoções da demo e R17
inicial sem causa estabelecida preservados; nenhum novo gate externo.

## Test aprovado; preparação de fecho para revisão — 2026-12-01T12:24:07Z

[Aceitação](../../../experiments/construction/027-video/test-acceptance-01/acceptance.json) explícita do utilizador inclui V-022/F01–F20 e
manual pessoal de Luis: sete etapas confirmadas, exit0, no JAR fixado76c61122…620b96.
Relatório e hashes originais preservados. [Preparação de fecho](closure-review.md)
para revisão, sem a executar. Todas as cinco etapas aceites; status=in-progress,
current_stage=test, completed=null. História ainda não complete/implemented=true.

DONE depende da revisão final de Waheed e da integração da versão revista,
ambas pendentes; external_gates=[] sem novos gates. Não se alega integração
App/player/scheduler; R17 inicial continua sem causa estabelecida. Sem fecho,
commits, push ou início de outro IMP nesta autorização.

## Fecho autorizado e executado — 2026-12-01T12:34:39Z

[Fecho](closure-walkthrough.md): cinco etapas aprovadas, manual de Luis sete etapas,
revisão final de Waheed explicitamente confirmada pelo utilizador e integração
local efetiva da versão revista em main: `09e72f3d23b168c934ad6c9359eb612e435b9ee5`.
Cascata specsmd executada com sucesso: bolt/história complete, implemented=true;
TASK-022 DONE. Unidade005 e PHASE-05 mantêm-se em progresso, sem outro IMP iniciado.
Sem push; R17 inicial sem causa e ausência de integração App/player/scheduler
mantidos. Negativos/originais preservados; nenhum novo gate externo.
