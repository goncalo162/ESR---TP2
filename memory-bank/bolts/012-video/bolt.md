---
id: "012-video"
unit: "005-video"
intent: "001-ott-streaming"
type: "ddd-construction-bolt"
status: "complete"
stories: ["003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa"]
created: "2026-11-02T15:02:08Z"
updated: "2026-11-28T23:40:53Z"
started: "2026-11-28T20:02:45Z"
completed: "2026-11-28T23:40:53Z"
current_stage: null
stages_completed: [{"name": "model", "completed": "2026-11-28T20:12:16Z", "artifact": "ddd-01-domain-model.md"}, {"name": "design", "completed": "2026-11-28T20:16:14Z", "artifact": "ddd-02-technical-design.md"}, {"name": "adr", "completed": "2026-11-28T20:34:05Z", "artifact": "adr-review.md"}, {"name": "implement", "completed": "2026-11-28T22:45:21Z", "artifact": "implementation-walkthrough.md"}, {"name": "test", "completed": "2026-11-28T23:40:53Z", "artifact": "ddd-03-test-report.md"}]
requires_bolts: ["009-arvores", "010-video"]
enables_bolts: ["027-video"]
requires_units: ["004-arvores"]
blocks: false
complexity: {"avg_complexity": 3, "avg_uncertainty": 1, "max_dependencies": 2, "testing_scope": 2}
execution_agent: "construction"
source_phase: "PHASE-05"
source_tasks: ["TASK-021"]
source_task_order: ["TASK-021"]
implementation_tasks: ["IMP-020"]
size: "M"
validation_ids: ["V-021"]
test_ids: ["V-021"]
external_gates: ["explicit-user-authorization-for-test", "human-review", "integration", "manual-test"]
adr_approved_at: "2026-11-28T20:34:05Z"
implementation_authorization: "approved"
implementation_authorized_on: "2026-11-28"
adr_ids: ["ADR-002", "ADR-006", "ADR-016", "ADR-017", "ADR-021", "ADR-022", "ADR-024"]
requirements: ["INT-001", "INT-002", "NFR-001", "NFR-002", "REQ-007", "REQ-010", "REQ-011", "REQ-015", "REQ-021"]
architecture_source: "add.md"
---
# Bolt 012-video — Encaminhar datagramas pela árvore

## Fonte normativa e âmbito

Ler [IMP-020](../../../add.md#imp-020) e as ADR aí indicadas antes de qualquer etapa. Este bolt executa **uma** tarefa atómica; o ADD define o que construir, como e porquê. Fonte legada: [TASK-021](../../../docs/tasks/PHASE-05/TASK-021.md).

## História, dependências e gates

- [x] [003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa](../../intents/001-ott-streaming/units/005-video/stories/003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa.md).
- Dependências: [009-arvores](../009-arvores/bolt.md), [010-video](../010-video/bolt.md).
- Unidade: [005-video](../../intents/001-ott-streaming/units/005-video/unit-brief.md).
- ADR e documentação do âmbito aprovados pelo utilizador em 2026-11-28T20:34:05Z.
  Implement foi aprovado pelo utilizador em 2026-11-28T22:45:21Z. Test foi
  autorizado pelo utilizador em 2026-11-28T22:47:24Z e iniciado neste checkpoint.

## Âmbito formalizado em documentação (2026-11-28T20:25:27Z)

Decisões explícitas do utilizador: Q-C-51 opção 1 (FIFO agregada por sessão
downstream, capacidade total `video.egress.capacity`, drop-oldest global
independentemente de `streamId`, perda cruzada aceite); adicionar o caminho de
dados UDP OTT1 e composição necessária para V-021. Vídeo usa UDP; controlo
continua TCP. **Não alterar `Transport.java`.** O utilizador autorizou
Implement apenas nos três ficheiros de produção enumerados; testes continuam
limitados aos quatro caminhos enumerados e não estão autorizados nesta etapa.

Q-C-52 foi decidida: hostname DNS em background, três tentativas totais por
ciclo (imediata, 500 ms e 1 s, jitter até 10%, teto de 5 s), cooldown por host
de 5 s, sem falha global/fatal. Warmup usa `visibleAt(clock.getAsLong())`,
remove hosts ausentes de todas as rotas visíveis, cancela retries pendentes e
ignora resultados de resoluções obsoletas. Perdas durante warmup não contam
como evidência V-021.

Allowlist de produção autorizada para Implement:

1. `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java` — validação, snapshot, dedup, fan-out, entrega, FIFO e counters.
2. `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java` — novo transporte de dados OTT1 UDP, bind `advertised.host:data.port`, I/O e shutdown.
3. `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java` — composição do transporte/forwarder com routing snapshot e `StreamingServer.FramePort`; lifecycle conjunto.

Testes futuros:

1. `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java` — lógica, autorização, fan-out e drop-oldest cross-stream.
2. `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java` — UDP loopback, limites e fecho.
3. `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java` — wiring e lifecycle.
4. `Projeto/src/test/java/pt/uminho/esr/ott/integration/VideoForwardingIntegrationTest.java` — V-021 end-to-end.

V-021 exige F datagramas no tronco e F em cada sink para F fragmentos, bytes
idênticos e uma cópia por chave; zero entrega/envio para origem não autorizada
ou epoch antiga; saturação C+1 em FIFO C remove exatamente o mais antigo
global (inclusive outra stream), mantém C, admite o novo e atribui o drop à
stream removida; outra saída e controlo TCP progridem dentro dos timeouts; o
shutdown termina sockets/workers dentro do orçamento configurado. Ver
[ADD/IMP-020](../../../add.md#imp-020), [TASK-021](../../../docs/tasks/PHASE-05/TASK-021.md),
[V-021](../../../docs/09-TESTING-STRATEGY.md#v-021--reencaminhar-e-replicar-datagramas-pela-árvore-ativa).

**Fecho:** Implement aprovado em 2026-11-28T22:45:21Z; Test autorizado em
2026-11-28T22:47:24Z e aceite pelo utilizador em 2026-11-28T23:36:35Z.
A seleção IMP-020 passou 66/66 no
JDK 21, incluindo Q-C-52, loopback origem→relay→dois sinks e saturação C+1
com outra saída/TCP. Após autorização específica, `RouteTraceTest` substituiu
a reserva conflitante das portas UDP por observação de syscalls com `strace
5.16`; a classe passou 41/41 e a suíte completa 1612/1612, sem falhas, erros
ou skips. JaCoCo 0.8.12 mediu 89,69% de cobertura de linhas no bundle.
Em 2026-11-28T23:36:35Z, o utilizador instruiu explicitamente aceitar Test/V-021
e fechar o bolt. A revisão independente por Fillmore, reprodução manual e
integração em `main` não ocorreram e não são alegadas; o fecho local procede
pela instrução expressa do utilizador.

## Etapas e validação

1. [x] **model** → `ddd-01-domain-model.md`; modelo original aprovado em 2026-11-28T20:12:16Z e âmbito documental atualizado aprovado em 2026-11-28T20:34:05Z.
2. [x] **design** → `ddd-02-technical-design.md`; proposta inicial aprovada para ADR em 2026-11-28T20:16:14Z e documentação revista aprovada em 2026-11-28T20:34:05Z.
3. [x] **adr** → `adr-review.md`; ADR, Q-C-51 opção 1 e allowlist aprovados em 2026-11-28T20:34:05Z.
4. [x] **implement** → `implementation-walkthrough.md`; checkpoint aprovado pelo utilizador em 2026-11-28T22:45:21Z.
5. [x] **test** → `ddd-03-test-report.md`; iniciado/autorizado em 2026-11-28T22:47:24Z e aceite pelo utilizador em 2026-11-28T23:36:35Z; seleção IMP-020 66/66, `RouteTraceTest` 41/41, suíte completa 1612/1612 e JaCoCo 89,69%; fecho explícito sem alegar reprodução manual, revisão Fillmore ou merge.

Tipo: [ddd-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/ddd-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [x] Envios correspondem apenas ao snapshot ativo.
- [x] Replicação é única por destino em estado estável.
- [x] Counters distinguem descarte, envio e entrega local.
- [x] FIFO egress partilhada por sessão aplica drop-oldest global entre streams com limite total configurado.
- [x] V-021 cobre a composição real UDP origem→relay→dois sinks e os gates de saturação/controle/shutdown.
- [x] Validação V-021 executada e evidência ligada no progresso.

## Evidência e fecho

- Testes: V-021, detalhados no ADD; guardar comandos, ambiente, resultados e limites.
- Outputs e ficheiros: consultar [IMP-020](../../../add.md#imp-020).
- Prova futura: `experiments/construction/012-video/` e relatório local do bolt.
- Rever/atualizar história, TASK pai, docs/13–15 e construction-log; uma parte não conclui o pai.
- A revisão humana atribuída não é presumida. Antes de declarar decisão inviável ou alterar âmbito, aplicar ADD secção 11.

## Test aceite e bolt fechado por instrução explícita — 2026-11-28T23:36:35Z

O utilizador instruiu explicitamente fechar Test, V-021 e este bolt após a
suíte JDK 21 (1612/1612, sem falhas/erros/skips), `RouteTraceTest` (41/41),
seleção IMP-020 (66/66) e JaCoCo 0.8.12 (89,69% de cobertura de linhas do
bundle; gate genérico >80%). O fecho foi autorizado apesar dos gates externos
anteriormente pendentes: não houve revisão independente por Fillmore,
reprodução manual nem merge para `main`; nenhum deles é declarado como feito.
