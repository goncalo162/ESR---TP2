---
id: "015-core"
unit: "006-core"
intent: "001-ott-streaming"
type: "simple-construction-bolt"
status: "planned"
stories: ["002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos"]
created: "2026-11-02T15:02:08Z"
updated: "2026-11-02T15:36:48Z"
started: null
completed: null
current_stage: null
stages_completed: []
requires_bolts: ["028-video", "029-core"]
enables_bolts: ["030-core"]
requires_units: ["005-video"]
blocks: false
complexity:
  avg_complexity: 2
  avg_uncertainty: 2
  max_dependencies: 3
  testing_scope: 3
execution_agent: "construction"
source_phase: "PHASE-06"
source_tasks: ["TASK-026"]
source_task_order: ["TASK-026"]
implementation_tasks: ["IMP-026"]
size: "M"
validation_ids: ["V-026"]
test_ids: ["V-026-A"]
external_gates: ["G-CORE"]
adr_ids: ["ADR-008", "ADR-011", "ADR-024", "ADR-025"]
requirements: ["CON-001", "CON-008", "INT-001", "INT-002", "NFR-003", "REQ-006", "REQ-009", "REQ-014", "REQ-020"]
architecture_source: "add.md"
---
# Bolt 015-core — Validar falhas TCP e limitação UDP

## Fonte normativa e âmbito

Ler [IMP-026](../../../add.md#imp-026) e as ADR aí indicadas antes de qualquer etapa. Este bolt executa **uma** tarefa atómica; o ADD define o que construir, como e porquê. Fonte legada: [TASK-026](../../../docs/tasks/PHASE-06/TASK-026.md).

## História, dependências e gates

- [ ] [002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos](../../intents/001-ott-streaming/units/006-core/stories/002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos.md).
- Dependências: [028-video](../028-video/bolt.md), [029-core](../029-core/bolt.md).
- Unidade: [006-core](../../intents/001-ott-streaming/units/006-core/unit-brief.md).
- Gates: G-CORE.

## Etapas e validação

1. [ ] **plan** → `implementation-plan.md`; validar a etapa contra IMP-026 e as ADR do ADD.
2. [ ] **implement** → `implementation-walkthrough.md`; validar a etapa contra IMP-026 e as ADR do ADD.
3. [ ] **test** → `test-walkthrough.md`; validar a etapa contra IMP-026 e as ADR do ADD.

Tipo: [simple-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/simple-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [ ] Morte de processo e quebra TCP recuperam por alternativa até à mesma origem, quando existe; partição fica UNAVAILABLE.
- [ ] Bloqueio apenas UDP com sondas TCP saudáveis é registado como limitação, sem exigir recuperação ou troca de parent.
- [ ] Ensaios têm deadline e cronologia; recuperação IP é distinguida da recuperação aplicacional.

## Evidência e fecho

- Testes: V-026-A, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-026](../../../add.md#imp-026).
- Prova futura: `experiments/construction/015-core/` e relatório local do bolt.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.

## Proposta de ensaio adicional V-035 no CORE

Ampliação proposta de IMP-026 para um **ensaio técnico separado da apresentação**.
Acrescentar a V-026-A uma extensão CORE de V-035/D22 e explicitar a dependência da
versão integrada com IMP-036. A proposta usa os perfis e a evidência nos caminhos
`experiments/scenario-2/config/` e `experiments/scenario-2/failures/`. Reutiliza o
JAR, o XML e a observabilidade existentes. A integração desta ampliação no ADD e
nos índices fica pendente de aprovação. Os ensaios originais de V-026-A mantêm-se.
[IMP-026](../../../add.md#imp-026) · [V-035 aceite](../036-overlay/ddd-03-test-report.md)

Reutilizar `cenario2.xml` com BOOT e S no Servidor, R2/R3 em Router2/Router3 e C1
no Cliente1. Router1 continua como trânsito IP. O processo C2 fica fora deste
perfil específico para que o anúncio do relay sobrevivente exponha só o destino
esperado. Configurar S–R2–C1 / S–R3–C1, sem vizinhança inicial S–C1, e verificar
alcançabilidade IP entre S e C1 com os routers CORE em funcionamento.

1. Estabilizar os dois ramos, iniciar Play uma vez em C1 e guardar stream, época,
   consumidor, movimento na janela gráfica, progressão dos contadores e sessões
   iniciais. Terminar BOOT com `quit` e confirmar que o respetivo listener fechou.
2. Matar a JVM relay do ramo escolhido pelo PID e perfil conferidos, preservando
   o router IP. Confirmar o `NeighborDown` corrente, apenas o outro relay ACTIVE
   e aceitação nova em ambos os extremos, S em C1 e C1 em S. Correlacionar
   `DiscoveryAccepted` com `lostConnectionId`, `queryId`, `SourceKey`, geração e
   instante da consulta posterior ao Down. Dar até 12 s para observar a barreira.
   Lista vazia ou ausência de aceitação do alvo impedem a segunda morte. Antes
   dela, não pode haver reparação S↔C1.
3. Matar a segunda JVM com a prova ainda dentro do TTL original de 60 s. Verificar
   último Down, `RepairStarted` em isolamento com a mesma proveniência e uma
   única aresta S↔C1 ACTIVE. Confirmar que BOOT está parado, os routers IP
   continuam vivos e S/C1 mantêm PID e instância.
4. Sem novo Play, verificar imagem em movimento, `authorityValid=true`,
   `PLAYING`, mesma stream, época e consumidor e aumento de `frames` e
   `presented` após a confirmação da aresta. Reportar separadamente a reparação
   de overlay e a retoma gráfica, incluindo o instante do primeiro avanço
   observado e a precisão da amostragem.
5. Repetir três vezes em Test, com sessão limpa. Janela proposta de 30 s após a
   segunda morte para observar convergência e retoma, com amostragem prevista a
   cada segundo. Reportar a meta inicial de recuperação de 10 s do ADD à parte
   do resultado nessa janela e preservar falhas.

O ensaio técnico continua por executar. Na apresentação, estes eventos só são
observados nos logs existentes se ocorrerem durante a operação normal.
