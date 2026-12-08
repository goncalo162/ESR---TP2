---
id: "029-core"
unit: "006-core"
intent: "001-ott-streaming"
type: "simple-construction-bolt"
status: "complete"
stories: ["005-medir-partilha-no-cenario-de-quatro-nos"]
created: "2026-11-02T15:36:48Z"
updated: "2026-12-08T00:29:49Z"
started: "2026-12-05T15:41:31Z"
completed: "2026-12-08T00:29:49Z"
current_stage: null
stages_completed: [{"name":"plan","completed":"2026-12-05T16:09:26Z","artifact":"implementation-plan.md"},{"name":"implement","completed":"2026-12-08T00:11:45Z","artifact":"implementation-walkthrough.md"},{"name":"test","completed":"2026-12-08T00:23:28Z","artifact":"test-walkthrough.md"}]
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

- [x] [005-medir-partilha-no-cenario-de-quatro-nos](../../intents/001-ott-streaming/units/006-core/stories/005-medir-partilha-no-cenario-de-quatro-nos.md).
- Dependências: [014-core](../014-core/bolt.md), [028-video](../028-video/bolt.md).
- Unidade: [006-core](../../intents/001-ott-streaming/units/006-core/unit-brief.md).
- Gates: G-CORE.

## Etapas e validação

1. [x] **plan** → `implementation-plan.md`; validar a etapa contra IMP-025 e as ADR do ADD.
2. [x] **implement** → `implementation-walkthrough.md`; validar a etapa contra IMP-025 e as ADR do ADD.
3. [x] **test** → `test-walkthrough.md`; validar a etapa contra IMP-025 e as ADR do ADD.

Tipo: [simple-construction-bolt](../../../.specsmd/aidlc/templates/construction/bolt-types/simple-construction-bolt.md). Não gerar relatórios de execução só por criar este ficheiro. Testes são incrementais e a etapa Test consolida a prova.

## Critérios de aceitação

- [x] Duas saídas recebem a mesma stream com uma cópia por chave no tronco estável sem perda configurada.
- [x] Parar um consumidor preserva o outro; depois do último stop a poda remove vídeo no prazo medido.
- [x] Capturas e contadores correspondem a ligações lógicas e manifestos identificam a versão/condições.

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

## Retoma de Implement em CORE real — 7 de dezembro

O Linux disponibilizou o contentor e o runtime gráficos existentes. Foram
preservadas três execuções técnicas negativas. O coletor foi corrigido
na leitura de `routes`, nos marcadores das janelas e na verificação de
elegibilidade antes de Play. Passaram 52 testes offline. A falta da
sequência 601 em W1 e a recusa de Play em C2 na terceira execução ficam
registadas. Um diagnóstico separado reproduziu a lacuna 601 na saída
de S e na entrada de R. V-025-B e G-CORE desta parte continuam pendentes.
[Retoma e evidência](implementation-walkthrough.md)

## Exceção de âmbito de diagnóstico — 7 de dezembro

Luis autorizou instrumentação JFR exclusivamente em `StreamingServer.java`,
`StreamForwarder.java` e `UdpTransport.java`, num JAR diagnóstico isolado.
Os controlos JDK21 precedem o diagnóstico em CORE. V-025-B usa o JAR
aprovado. Implement permanece aberto.
[Autorização registada](../../../experiments/construction/029-core/diagnosis-jfr-01/authorization.md)

O diagnóstico em CORE ficou inconclusivo porque 601 foi enviado e
capturado em S e R. O ensaio canónico com o JAR aprovado completou
W1/W2/W3 e terminou com FAIL. A instrumentação de Play continua sujeita
a decisão separada.
[Resultados e negativos](../../../experiments/construction/029-core/diagnosis-jfr-01/README.md)

## Decisão de estado — 7 de dezembro

O 029-core fica em **Implement**. V-025-B reprovou em
`imp025-technical-04`, a repetição W1/W2/W3 com o JAR aprovado. O analisador
registou 23 erros de continuidade ou igualdade por chave. A apresentação
de vídeo por C2 após Stop de C1 e o silêncio após o último Stop são
resultados parciais. O diagnóstico JFR em S continua inconclusivo para
a lacuna 601. Os negativos, os resultados parciais e a correlação ficam
preservados.
[Análise canónica](../../../experiments/scenario-1/runs/imp025-technical-04/analysis.json) ·
[Correlação das execuções](../../../experiments/construction/029-core/diagnosis-link-localization-01/README.md)

A proposta de diagnóstico em R aguarda decisão. Qualquer instrumentação
Java em R pertence a uma investigação separada e exige autorização
própria. G-CORE e Test continuam pendentes. Luis fará o manual antes de
aprovar Test. Revisão Denji e integração precedem o fecho.
[Proposta pendente](../../../experiments/construction/029-core/diagnosis-link-localization-01/relay-observability-proposal.md)

## Autorização de diagnóstico separado em R — 7 de dezembro

Luis autorizou apenas instrumentação diagnóstica em `StreamForwarder.java`
e `UdpTransport.java` num JAR separado. O diagnóstico fica fora de
V-025-B. A investigação termina com a reapresentação da evidência.
Implement continua pendente.
[Autorização](../../../experiments/construction/029-core/diagnosis-relay-jfr-01/authorization.md)

Na sessão diagnóstica em R, 601 chegou ao PCAP SR e à JVM. Os sete
fragmentos foram descartados antes da fila para C1 após a consulta
de cache do upstream devolver `EXPIRED`. A conclusão aplica-se à
ocorrência instrumentada. A falta canónica anterior e as faltas
em W2/W3 mantêm causas por estabelecer. V-025-B permanece reprovado
na última repetição canónica.
[Diagnóstico para reapresentação](../../../experiments/construction/029-core/diagnosis-relay-jfr-01/README.md)

## Proposta separada de correção da cache UDP — 7 de dezembro

Luis aceitou o diagnóstico da ocorrência instrumentada em R. A proposta
antecipa a renovação dos endereços dos hosts ativos no TTL da cache UDP
e mantém a validação do IP e do porto do upstream. Identifica os dois
caminhos e a reprodução da fronteira do TTL. A correção aguarda aprovação.
V-025-B mantém o resultado reprovado. G-CORE e Test continuam pendentes.
[Proposta de correção](../../../experiments/construction/029-core/cache-refresh-correction-proposal-01/README.md)

Em 7 de dezembro, Luis aprovou a correção e autorizou a exceção de âmbito
exclusivamente para `UdpTransport.java` e `UdpTransportTest.java`.
O JAR normal da correção será reapresentado antes de repetir V-025-B.
[Autorização registada antes da edição](../../../experiments/construction/029-core/cache-refresh-correction-01/authorization.md)

O negativo na fronteira do TTL foi reproduzido e arquivado. A correção
passou 16 testes focados e a regressão `clean verify` JDK21 passou com
1740 testes. O JAR normal segue para revisão antes de W1/W2/W3.
[Resultados, delta e JAR](../../../experiments/construction/029-core/cache-refresh-correction-01/README.md)

## Série técnica com o JAR revisto — 7 de dezembro

Luis aprovou a correção e o JAR normal para repetir V-025-B. As três
repetições passaram W1/W2/W3 com os critérios atuais. O resultado fica
para revisão em Implement. O manual humano de Luis precede a aprovação
de Test. G-CORE, revisão de Denji e integração continuam pendentes para
o fecho. A lacuna canónica de 601 e as faltas W2/W3 anteriores continuam
sem causa confirmada.
[Série técnica e evidência](../../../experiments/construction/029-core/verify-cache-core-01/README.md)

## Implement aprovado e Test aberto — 8 de dezembro

Luis aprovou Implement e a série técnica V-025-B. A etapa Test está em
curso com o mesmo JAR revisto, à espera do ensaio pessoal e das
confirmações de G-CORE e Test. Revisão final de Denji e integração
permanecem pendentes para fecho.
[Relatório de Test](test-walkthrough.md)

## Test, V-025-B e G-CORE aprovados — 8 de dezembro

Luis aprovou o ensaio pessoal, com sete respostas, análise de capturas
e prova posterior de remoção da sessão. O 029-core fica em curso.
DONE depende do parecer de Denji e da integração da versão revista.
[Relatório de Test](test-walkthrough.md) · [Pacote para Denji](closure-review.md)

## Fecho — 8 de dezembro

Luis confirmou o parecer final de Denji. A versão revista foi integrada
e conferida em `main` local. IMP-025 e TASK-025 ficam DONE.
[Fecho e evidência](closure-walkthrough.md)
