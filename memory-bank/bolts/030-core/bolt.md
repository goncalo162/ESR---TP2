---
id: "030-core"
unit: "006-core"
intent: "001-ott-streaming"
type: "simple-construction-bolt"
status: "complete"
stories: ["006-medir-adaptacao-por-rtt-e-estabilidade"]
created: "2026-11-02T15:36:48Z"
updated: "2026-12-09T13:21:33Z"
started: "2026-12-08T16:50:05Z"
completed: "2026-12-09T13:21:33Z"
current_stage: null
stages_completed: [{"name":"plan","completed":"2026-12-08T16:52:30Z","artifact":"implementation-plan.md"},{"name":"implement","completed":"2026-12-09T13:21:33Z","artifact":"implementation-walkthrough.md"},{"name":"test","completed":"2026-12-09T13:21:33Z","artifact":"test-walkthrough.md"}]
requires_bolts: ["015-core", "028-video"]
enables_bolts: ["016-core"]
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
implementation_tasks: ["IMP-027"]
size: "M"
validation_ids: ["V-026"]
test_ids: ["V-026-B"]
external_gates: ["G-CORE"]
adr_ids: ["ADR-008", "ADR-011", "ADR-024", "ADR-025"]
requirements: ["CON-001", "CON-008", "INT-001", "INT-002", "NFR-003", "REQ-006", "REQ-009", "REQ-014", "REQ-020"]
architecture_source: "add.md"
---
# Bolt 030-core — Medir adaptação por RTT e estabilidade

## Fonte normativa e âmbito

Ler [IMP-027](../../../add.md#imp-027) e as ADR aí indicadas antes de qualquer etapa. Este bolt executa **uma** tarefa atómica; o ADD define o que construir, como e porquê. Fonte legada: [TASK-026](../../../docs/tasks/PHASE-06/TASK-026.md).

## História, dependências e gates

- [x] [006-medir-adaptacao-por-rtt-e-estabilidade](../../intents/001-ott-streaming/units/006-core/stories/006-medir-adaptacao-por-rtt-e-estabilidade.md).
- Dependências: [015-core](../015-core/bolt.md), [028-video](../028-video/bolt.md).
- Unidade: [006-core](../../intents/001-ott-streaming/units/006-core/unit-brief.md).
- Gates: G-CORE.

## Etapas e validação

1. [x] **plan** → `implementation-plan.md` (2026-12-08T16:52:30Z); validar a etapa contra IMP-027 e as ADR do ADD.
2. [x] **implement** → [relatório de Implement](implementation-walkthrough.md), integrado pelo PR #8.
3. [x] **test** → [registo de Test](test-walkthrough.md), aceite para fecho por confirmação de Luis.

Tipo: [simple-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/simple-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

Os critérios abaixo aguardam evidência por condição para verificação documental.

- [ ] Inverter atraso sustentado altera parent só após melhoria/observações/permanência válidas.
- [ ] Ruído junto do limiar não provoca oscilação; falha TCP ignora histerese.
- [ ] Três repetições mostram custos, motivo e interrupção, com limites/metas avaliados sem resultados inventados.

## Evidência e fecho

- Testes: V-026-B, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-027](../../../add.md#imp-027).
- Arquivo previsto: `experiments/construction/030-core/`.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.

## Preparação do ensaio técnico de atraso

Nota para o futuro Plan de IMP-027. A alteração de atraso pertence a V-026-B,
numa sessão de ensaio separada do roteiro da apresentação. Usar a sessão em execução de `cenario2.xml`
e um perfil com duas alternativas para a mesma stream, S–R2–C1 e S–R3–C1.
Antes de escolher o ponto de injeção, mapear ambos os caminhos IP de ida e volta.
Candidatos no XML são Router1 `eth1` ↔ Router2 `eth1` em `10.0.2.0/24` e
Router1 `eth2` ↔ Router3 `eth1` em `10.0.3.0/24`. Validar a direção e a exclusividade
com `ip route get` e observação do tráfego. A alternativa pode atravessar um link
partilhado. Nesse caso, procurar uma perna que afete apenas o ramo visado dentro
do mesmo XML, ou registar a limitação antes de propor outra bancada.
[XML do cenário 2](../../../CORE/topologies/cenario2.xml)

1. Fixar uma condição A onde R2 seja o parent confirmado. Registar atraso por
   direção, valores medidos e UUID da stream. Usar a opção `Configure` do link
   na sessão CORE em execução. Confirmar a unidade mostrada pelo formulário e
   manter perda, largura de banda e jitter. Como ponto de partida do ensaio,
   experimentar 25 ms por sentido de degradação adicional no ramo de R2,
   calibrar em sessão de treino e fixar o valor para as repetições. Comprovar
   o efeito real e guardar a reposição dos valores originais. [Editor de links do CORE](https://coreemu.github.io/core/tutorials/tutorial1.html#editing-a-link)
2. Com a stream a tocar e sem reiniciar JVM, aplicar a condição B de forma a
   favorecer R3. Confirmar `ACTIVE` e sondas saudáveis. Os defaults a reconferir
   no perfil são sonda de 1 s, timeout de 1 s, melhoria 20%, três observações
   distintas e permanência mínima de 5 s no caminho confirmado. Esperar as
   observações e o ACK, sem escolher o atraso para derrubar a sessão. Se houver
   `NeighborDown`, a amostra é de recuperação, não um sucesso de adaptação.
3. Observar `metrics` nos terminais de R2/R3 para as suas sessões com S, e em C1
   para as suas sessões com os relays. `METRIC.ewmaMicros` é o RTT suavizado
   daquele vizinho. `METRIC.costMicros` é custo local e pode ser diferente do
   RTT. Em C1, `routes` / `ROUTE_CANDIDATE.costMicros` mostra custo acumulado por
   candidato e respetivo caminho. A projeção `ROUTE selected` é uma seleção
   de catálogo (`snapshotOnly=true`), por isso a troca efetiva exige
   `ROUTE_SWITCH phase=SUCCESS`, correlacionada com STARTED pelo `operation`,
   parent/revisão anterior e novo. FAILURE ou só STARTED não significam troca.
   `trace <UUID>` e `video` complementam a observação do percurso e dos frames.
4. Medir atraso aplicado → efeito no RTT → mudança de custo → início/confirmação,
   com instantes de observação definidos, continuidade visual e intervalo entre
   os frames observados. Repor condição A após o ensaio. V-026-B conserva três
   repetições, fases estáveis, ruído perto do limiar e caso de falha TCP separado.

Os comandos da App e o editor de links existentes são suficientes para preparar
este ensaio. O plano descreve a execução prevista.

## Fecho — 9 de dezembro

Luis confirmou que os testes passaram, informou que os logs ficaram fora
do Git e autorizou o fecho. **030-core está completo e IMP-027 está DONE.**
O arquivo de V-026-B e o parecer final de Waheed ficam por documentar.
[Registo de fecho](closure-walkthrough.md)
