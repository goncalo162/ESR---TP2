---
id: "015-core"
unit: "006-core"
intent: "001-ott-streaming"
type: "simple-construction-bolt"
status: "complete"
stories: ["002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos"]
created: "2026-11-02T15:02:08Z"
updated: "2026-12-08T16:29:55Z"
started: "2026-12-08T00:37:14Z"
completed: "2026-12-08T16:29:55Z"
current_stage: null
stages_completed: [{"name":"plan","completed":"2026-12-08T00:44:31Z","artifact":"implementation-plan.md"},{"name":"implement","completed":"2026-12-08T10:42:08Z","artifact":"implementation-walkthrough.md"},{"name":"test","completed":"2026-12-08T16:26:30Z","artifact":"test-walkthrough.md"}]
requires_bolts: ["028-video", "029-core", "036-overlay"]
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

- [x] [002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos](../../intents/001-ott-streaming/units/006-core/stories/002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos.md).
- Dependências: [028-video](../028-video/bolt.md), [029-core](../029-core/bolt.md) e [036-overlay](../036-overlay/bolt.md), integrado para o subensaio V-035/D22.
- Unidade: [006-core](../../intents/001-ott-streaming/units/006-core/unit-brief.md).
- Gates: G-CORE.

## Etapas e validação

1. [x] **plan** → `implementation-plan.md`; validar a etapa contra IMP-026 e as ADR do ADD.
2. [x] **implement** → `implementation-walkthrough.md`; validar a etapa contra IMP-026 e as ADR do ADD.
3. [x] **test** → `test-walkthrough.md`; validar a etapa contra IMP-026 e as ADR do ADD.

Tipo: [simple-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/simple-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [x] Morte de processo e quebra TCP recuperam por alternativa até à mesma origem, quando existe; partição fica UNAVAILABLE.
- [x] Bloqueio apenas UDP com sondas TCP saudáveis é registado como limitação, sem exigir recuperação ou troca de parent.
- [x] Ensaios têm deadline e cronologia; recuperação IP é distinguida da recuperação aplicacional.
- [x] Subensaio V-035/D22 no CORE prova aprendizagem nos dois extremos antes da segunda morte, uma ligação direta em isolamento e retoma do vídeo com a mesma intenção e época.

## Evidência e fecho

- Testes: V-026-A, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-026](../../../add.md#imp-026).
- Prova futura: `experiments/construction/015-core/` e relatório local do bolt.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.

<a id="proposta-de-ensaio-adicional-v-035-no-core"></a>
## Subensaio V-035/D22 no CORE

Ampliação aprovada de IMP-026 para um **ensaio técnico separado da apresentação**.
V-026-A inclui a extensão CORE de V-035/D22 e depende da versão
integrada com IMP-036. A extensão usa os perfis e a evidência nos caminhos
`experiments/scenario-2/config/` e `experiments/scenario-2/failures/`. Reutiliza o
JAR, o XML e a observabilidade existentes. Os ensaios originais de V-026-A mantêm-se.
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

O ensaio técnico passou nas três repetições e Luis confirmou a aprovação
técnica. O manual completo fica para depois da nova evidência de V-026-A.
Na apresentação, os logs registam os eventos que ocorrerem durante a
operação normal. [Prova de Test](test-walkthrough.md#d22-em-core-real)

## Plan para revisão — 8 de dezembro

O Plan propõe o mapeamento dos seis nós, os seis casos de V-026-A, as
janelas e os oráculos. A extensão V-035/D22 fica para aprovação separada.
O ambiente gráfico e o volume precisam de preparação antes da sessão real.
O checkpoint mantém este bolt em Plan até à aprovação. V-026-A, manual e
G-CORE aguardam execução. Revisão final prevista de Waheed e integração.
[Plan](implementation-plan.md)

## Plan aprovado — Implement em curso

Luis aprovou A1–A6, as janelas e as três repetições por condição.
Implement inclui o preflight real do volume, do JDK21 gráfico e dos
percursos IP. O checkpoint de Implement precede Test. A proposta
V-035/D22 permanece separada e sujeita a autorização própria.

## Implement para revisão

Perfis, coletor de A1–A6 e roteiro humano preparados. O preflight
confirmou percursos IP, volume e JDK21 gráfico em sessão CORE. Os
negativos de arranque e medição ficam preservados no walkthrough.
A6 teve um ensaio técnico de fumo positivo. V-026-A consolidado,
G-CORE e o manual ainda aguardam Test.
[Implement e evidência](implementation-walkthrough.md)

## A1–A6 aprovados e subensaio autorizado

Luis aprovou Implement de A1–A6 e o âmbito do subensaio V-035/D22.
Implement da extensão fica para revisão própria antes de Test. Em Test
executa-se a série completa em CORE real. G-CORE, manual, revisão de Waheed
e integração mantêm-se pendentes.

## Implement da extensão para revisão

Perfil, preflight e oráculos de V-035/D22 preparados. A fase completa
da extensão aguarda Test, assim como a série completa A1–A6. O bolt
fica em Implement para a revisão pedida.
[Implement](implementation-walkthrough.md) · [Subensaio](../../../experiments/scenario-2/failures/d22.md)

## Implement aprovado e Test aberto

Luis aprovou Implement, incluindo D22, e autorizou as 18 repetições
de A1–A6 e as três de D22 em CORE real. A aprovação de Test aguarda
o manual pessoal. G-CORE, revisão de Waheed e integração permanecem
pendentes para fecho.

## Série técnica executada

A1–A6 registaram 5 PASS, 5 FAIL e 8 INCONCLUSIVE em 18 tentativas.
D22 passou as três repetições. As 21 sessões CORE fecharam com confirmação.
V-026-A e Test continuam pendentes de resolução dos resultados negativos
e da repetição pessoal. G-CORE, revisão de Waheed e integração continuam
pendentes. [Relatório de Test](test-walkthrough.md)

## Revisão técnica de A2 e A5

Uma repetição nova de A2 passou no CORE após corrigir a leitura de IPv4
mapeado. A5 tem observações separadas de IP e overlay com carimbo temporal.
O manual completo segue a nova evidência técnica restante. Test continua
pendente. [Resultados e propostas por caso](../../../experiments/construction/015-core/test-a2-01/follow-up.md)

## Série técnica complementar

A1 e A2 ficaram em 3/3 de resultados técnicos positivos. A3, A4 e A6
ficaram em 2/3. Em A5, a cronologia foi confirmada em CORE e a classificação
continua sem prova suficiente. Os negativos originais e novos foram
preservados. D22 mantém a aprovação técnica de 3/3. Test e o manual
completo continuam pendentes, bem como G-CORE, Waheed e integração.
[Matriz consolidada](../../../experiments/construction/015-core/test-follow-up-01/matrix.json)

Luis aceitou A1, A2, A3, A4, A6 e D22 como 3/3. Aprovou o perfil
isolado de A5 e a sua seleção nos auxiliares para três repetições com os
critérios atuais. V-026-A, Test, o manual, G-CORE, Waheed e integração
continuam pendentes. [Matriz anterior](../../../experiments/construction/015-core/test-completion-01/matrix.json) · [Perfil A5 aprovado](../../../experiments/construction/015-core/test-completion-01/a5-profile-proposal.md)

O perfil aprovado de A5 foi executado três vezes. Cada repetição mostrou
desvio IP, entrega de R2 e continuidade da sessão C1↔R2. R1↔R2 reconectou
e a ordem exigida pelo oráculo ficou sem prova. A5 continua com 0/3 PASS.
V-026-A, Test, o manual, G-CORE, Waheed e integração ficam pendentes.
[Resultados A5](../../../experiments/construction/015-core/test-a5-profile-01/report.md)

A revisão aprovada do oráculo separa a preservação de R1↔R2 da
reconexão. A5 passou 3/3 no CORE como `IP_CHANGE_AND_RECONFIRMED_OVERLAY`.
Os três `FAIL` anteriores permanecem no histórico. V-026-A está
tecnicamente consolidado e o bolt continua em Test, com o manual pessoal,
G-CORE, Waheed e integração pendentes.
[Resultados](../../../experiments/construction/015-core/test-a5-oracle-01/report.md)

Luis aprovou Test e G-CORE, dispensou a repetição manual completa e
confirmou o parecer favorável de Waheed. A integração da versão revista
precede o registo de fecho. [Aprovações e arquivo](../../../experiments/construction/015-core/test-approval-01/README.md)

## Fecho

A versão revista foi integrada em `main` local, com os hashes conferidos.
IMP-026 fica DONE e o bolt fica `complete`. TASK-026 aguarda a parte B
no 030-core. [Relatório de fecho](closure-walkthrough.md)
