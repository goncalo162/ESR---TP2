---
id: "036-overlay"
unit: "002-overlay"
intent: "001-ott-streaming"
type: "ddd-construction-bolt"
status: "planned"
stories: ["008-aprender-candidatos-apos-perda-de-redundancia"]
created: "2026-12-03T11:08:53Z"
started: null
completed: null
current_stage: null
stages_completed: []
requires_bolts: ["035-overlay-extra"]
enables_bolts: []
requires_units: ["001-base-validada"]
blocks: false
complexity:
  avg_complexity: 2
  avg_uncertainty: 2
  max_dependencies: 2
  testing_scope: 3
execution_agent: "construction"
source_phase: "PHASE-02"
source_tasks: ["TASK-035"]
source_task_order: ["TASK-035"]
implementation_tasks: ["IMP-036"]
size: "M"
validation_ids: ["V-035"]
test_ids: ["V-035"]
external_gates: ["G-EXTRA-ADR"]
gate_status: {"G-EXTRA-ADR":"pending review of the revised learning timing before Implement"}
adr_ids: ["ADR-034", "ADR-035"]
requirements: ["REQ-025"]
architecture_source: "add.md"
extra: true
---
# Bolt 036-overlay — Aprendizagem tardia de candidatos à reparação

Corrigir quando a descoberta preenche a cache de reparação. A decisão que generaliza a especificação é a transição de pelo menos dois para um único vizinho direto `ACTIVE` após perda confirmada da sessão corrente, em qualquer topologia. O papel do vizinho sobrevivente é indiferente. Um nó que arranca com um vizinho continua sem candidatos novos. [IMP-036](../../../add.md#imp-036) · [Unidade](../../intents/001-ott-streaming/units/002-overlay/unit-brief.md) · [Especificação de origem](../../intents/001-ott-streaming/units/002-overlay/aprendizagem-tardia-de-candidatos-a-reparacao.md) · [História](../../intents/001-ott-streaming/units/002-overlay/stories/008-aprender-candidatos-apos-perda-de-redundancia.md) · [TASK-035](../../../docs/tasks/PHASE-02/TASK-035.md)

## Etapas

1. [ ] **model** → `ddd-01-domain-model.md`. Definir as transições a partir da vista local `ACTIVE`, incluindo arranque, perda, reconexão, isolamento e shutdown. Delimitar as causas elegíveis e a janela de aprendizagem e refresh.
2. [ ] **design** → `ddd-02-technical-design.md`. Definir a associação da consulta nova à sessão corrente e à perda observada, a resposta do sobrevivente e a revalidação entre resolução e dial. Fixar os oráculos determinísticos e TCP.
3. [ ] **adr** → `adr-review.md`. Rever a substituição da aprendizagem prévia às falhas na ADR-035 e o contrato temporal do IMP-034. O Q-C-20 e a admissão cooperativa do IMP-035 são os contratos de reparação aplicáveis. Registar a aprovação do âmbito e da revisão antes de Implement.
4. [ ] **implement** → `implementation-walkthrough.md`. Integrar a elegibilidade no gestor e na descoberta existentes, proteger o início do dial e adaptar os testes diretamente afetados.
5. [ ] **test** → `ddd-03-test-report.md`. Executar V-035, regressões V-033/V-034 e regressão Java 21. Registar a evidência antes da revisão, integração e fecho.

## Critérios de aceitação

- [ ] Antes de uma perda confirmada que deixe exatamente um vizinho direto ACTIVE, o nó não aprende candidatos a novas adjacências, mesmo quando arranca com apenas um vizinho.
- [ ] Após a perda elegível, apenas o vizinho ACTIVE sobrevivente pode fornecer candidatos, através de uma consulta nova e correlacionada. Aprender o candidato não inicia reparação.
- [ ] Quando perde o último vizinho ACTIVE, o nó pode usar o candidato válido pelo IMP-035. Informação ausente, expirada, conflitante ou obsoleta não provoca dial inválido, incluindo expiração durante a resolução.
- [ ] V-035 demonstra os dois grafos com bootstrap parado, aprendizagem entre as mortes, reparação única em isolamento e sessões saudáveis preservadas. Preservar as garantias dos V-033 e V-034, os limites e o protocolo existente.

## Âmbito e dependências

A base direta é o [035-overlay-extra](../035-overlay-extra/bolt.md), que já depende de [034-overlay-extra](../034-overlay-extra/bolt.md). Este seguimento foi planeado depois do fecho da PHASE-02. Os trabalhos concluídos de routing e das fases posteriores conservam as suas dependências históricas.

- `NeighborManager` fornece a perda confirmada da sessão corrente e a vista `ACTIVE`, no owner serial. `NeighborDiscovery` usa a consulta `DISCOVERY_QUERY` (18) e a resposta `DISCOVERY_SNAPSHOT` (19) existentes. O vizinho sobrevivente pode responder independentemente da sua própria elegibilidade para aprender. Anuncia a partir das suas sessões diretas confirmadas, mesmo quando a sua cache está vazia.
- `CandidateCache` mantém identidade, proveniência, gerações, conflitos, 128 IDs e quatro fontes por ID, TTL monotónico de 60 s desde o início da consulta e retenção até ao TTL após perder a fonte. `OverlayRecovery` continua a selecionar em zero `ACTIVE` e a usar `REPAIR_HELLO` (20) / `HELLO_OK` (6). A guarda de validade antes do dial protege o intervalo entre seleção e callback de resolução. Preservar quotas, filas, backoff, reconexão configurada, um único TCP por par e sessões saudáveis.
- A alteração de produção prevista limita-se a `NeighborManager.java` e `NeighborDiscovery.java`. Os testes diretamente afetados e o contrato temporal documentado acompanham a alteração. Bootstrap, codec, formatos, configuração, routing, vídeo, monitorização e refatorações gerais ficam fora do âmbito.

## V-035 planeado

| Caso | Prova |
|---|---|
| Grau local | Casos em zero, um e vários vizinhos no arranque, perda que ainda deixa dois ou mais, e perda que deixa exatamente um. Confirmar que `NeighborDown` antigo e sessões a negociar não contam. Incluir uma topologia diferente do losango. |
| S–R1/R2–C | C começa sem S na cache. Com bootstrap parado, matar um relay e provar a aprendizagem pela sessão sobrevivente, com `queryStartedNanos` posterior à perda e sem dial C–S. Matar o último relay dentro do TTL. Observar `RepairStarted` em C com a prova do sobrevivente e uma única aresta C–S. Repetir trocando os relays. |
| Assimetria | Em S–R1–R2/R3–C, C aprende R1 depois da primeira morte e tenta R1–C depois da segunda. R1 pode responder sem aprendizagem recíproca e conserva `S–R1` com os mesmos `connectionId` locais. |
| Limites e corridas | Sem resposta válida entre as mortes, sem adjacência ao alvo, no limite do TTL, em conflito e perante resposta de sessão, token, consulta ou geração obsoletos, confirmar ausência de dial inválido. Expirar o candidato antes de concluir a resolução, sem depender de um tick já executado. Preservar D07e, tentativas limitadas, shutdown e sessões saudáveis. |
| Regressão | Migrar apenas as pré-condições de aprendizagem precoce dos V-033/V-034. Exercitar também admissão unilateral, saídas simultâneas, reconexão configurada e preservação dos contratos de transporte e bootstrap. |

**Estado.** Planeado, com as cinco etapas por iniciar. A duração da janela, o tratamento do regresso da redundância e os motivos de perda elegíveis são decisões de Model/Design. A criação do bolt regista o trabalho e a clarificação do gatilho, sem declarar aprovada a revisão da ADR ou executada qualquer etapa.
