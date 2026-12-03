---
unit: "002-overlay"
bolt: "036-overlay"
stage: "implement"
status: "accepted"
created: "2026-12-03T12:42:48Z"
---
# IMP-036 — Implement aprovado após Q-C-65

O utilizador aprovou Implement, incluindo Q-C-65. A consolidação V-035 e o
mapa atualizado estão referenciados no [relatório Test](ddd-03-test-report.md).
A revisão pessoal de Test permanece pendente. O relatório abaixo regista o
checkpoint anterior.

## Estado atual — 2026-12-03T12:54:52Z

Q-C-65 autorizada explicitamente, registada antes de Java e aplicada exatamente
como o patch proposto. Âmbito agora9caminhos Java (2produção/7testes); só
OttApplicationTest.java mudou nesta iteração. Produção, restantes6classes e POM
preservados porhash. O detalhe abaixo do primeiro relatório é histórico.

| Verificação JDK21 | Testes/falhas/erros/ignorados | Resultado |
| --- | --- | --- |
| D11a focado |1/0/0/0| BUILD SUCCESS |
| Classe OttApplicationTest |54/0/0/0| BUILD SUCCESS |
| clean verify |1736/0/0/0| BUILD SUCCESS,33XML |

[Evidência nova](../../../experiments/construction/036-overlay/implement-q-c-65-01/README.md).
Entrada/autorizações registadas antes de aplicar; difflib confirma igualdade
byte-a-byte do diff com resolution.patch aprovado. Dois oráculos negativos foram
acrescentados, mantendo os oráculos funcionais/deadlines, todos os outros testes e
os mesmos1736casos da regressão negativa. Não se adicionou produção ou perda
artificial para satisfazer a espera. D11a no novo contrato exige que o HELLO
rejeitado antes de ACTIVE não autorize aprendizagem; isto **não explica** as
falhas históricas de D11a/R17 ou a recusa Play, cujas causas continuam desconhecidas.

JAR de Implement: `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`, 760988bytes, proveniente deste
clean verify aprovado automaticamente. [Artefacto fixado](../../../experiments/construction/036-overlay/implement-q-c-65-01/regression-01/artifacts/ott-streaming-1.0-SNAPSHOT.jar).
Os79hashes fonte/POM e fontes usadas estão arquivados com o JAR, sem substituir
os manifestos/JARs anteriores. Incrementais e clean guardam logs/XML novos.

Implement permanece pendente de revisão; sem avanço a Test/manual/fecho. V-035
consolidado, manual humano antes de aprovar Test, revisão final/integração
continuam pendentes. G-EXTRA-ADR satisfeito e LOCAL-01 resolvida. Sem commits/push.

## Histórico — Implement-01, antes da autorização Q-C-65


A autorização A01–A08/ADR-037/Q-C-63/64 foi incorporada no ADD, Design, docs/07
e índices **antes de Java**, em12:23:11Z. G-EXTRA-ADR satisfeito nessa ordem;
[V-ADD pré-Java](../../../experiments/construction/036-overlay/implement-01/v-add-before-Java.md)
com0 erros. LOCAL-01 continua validada/resolvida. O checkpoint atual continua
**Implement**, não aprovado; Test e manual não foram iniciados.

## Resultado e âmbito

Foram alterados apenas os **2 caminhos de produção e6 testes aprovados**:
NeighborManager/NeighborDiscovery, NeighborDiscoveryTest/NeighborManagerTest/
OverlayRecoveryTest e as migrações em OverlayNodeMonitoringTest,
routing/RecoveryTest, integration/MultiStreamIntegrationTest. CandidateCache,
OverlayRecovery de produção, App, transporte, wire, configuração e POM intactos.

NeighborManager captura a perda da Session corrente e a vista antes/depois no
owner existente. Só uma perda confirmada ≥2→1 instala LearningContext com a
SourceKey perdida/sobrevivente. Up não abre crédito; redundância, isolamento,
substituição, shutdown/drain fecham. A autorização é aplicada depois de publicar
a vista e antes de recovery/observadores. NodeLeave remoto é elegível;
shutdown e callbacks antigos/negociação sem ACTIVE não são perdas elegíveis.

NeighborDiscovery conserva Peer, watermark e limitadores entre janelas. Cada
Query captura a identidade do contexto e inicia estritamente após a perda;
empate aguarda tick. Consulta antiga/autorização fechada não consome a consulta
atual. Valida o snapshot inteiro, processa filtros da cache e avança watermark
mesmo se todos forem filtrados. Cancelamento só lógico conserva tickets físicos.
Refresh5s, global250ms, timeout2s, cooldown30s e TTL60s desde queryStart mantidos.
Responder a QUERY continua independente da autorização local para aprender.

A guarda imediatamente após DNS e antes de `network.connect` chama o predicado
real `recovery.eligible` com o instante atual, sem depender de tick. Mantém
prova/prazo/endpoint originais, isolamento e contexto. Recusa a tentativa pelo
lifecycle existente; não abre budget nem liberta uma reserva física ainda viva.
As guardas anteriores a HELLO e à promoção ACTIVE continuam intactas.

DiscoveryAccepted é evento local aditivo, imutável, emitido **depois** dos commits
cache/watermark/query. Contém SourceKey/query/perda/tempos/geração e≤63 IDs únicos
ASCII≤32. Só inclui AVAILABLE com prova da SourceKey/geração/queryStart aceites;
lista vazia não comprova aprendizagem. O tamanho máximo incluindo o prefixo real
App node/instance cabe em4096. Encaminhamento até à console existente observado
nas JVMs, sem mudar a App, threads, filas ou tratamento fatal de observer.

## Migrações e justificações

- Os rigs controlados passam a confirmar uma adjacência temporária e a perdê-la
  antes da primeira query. `Fixture.enableLearning` preserva os eventos brutos e
  afirma exatamente1Up/1Down da preparação. `ups/downs` excluem **apenas** os
  connectionIds explicitamente registados dessa preparação; continuam a contar
  todos os eventos funcionais e quaisquer Down inesperados da sessão sob teste.
- D07e configurado e reparado mantêm token/query/geração antigos contra query nova,
  asserções, TTL, identidade e conexão. Não se limpam eventos para esconder falhas.
- Os losangos TCP/monitor/routing aprendem **entre** mortes. No assimétrico foi
  retirada a expectativa incompatível de cache recíproca em R1 (3→2 não aprende),
  conforme Q-C-64 aprovada. C aprende R1; a admissão unilateral final e S–R1 com
  a mesma Session permanecem exigidas. Nenhum teste histórico foi removido.
- As JVMs TCP/UDP capturam cursor antes da primeira morte e só prosseguem após
  DiscoveryAccepted com targetS1/S2, fonteR2/R4 observada em Up na mesma instância,
  lostConnectionId observado em Down depois do cursor, início pós-perda e tempos
  válidos. Ausência, lista vazia, evento velho ou correlação errada não avançam.
  Barreira usa15s já usado no ensaio, conjunta para os dois clientes; mantém
  Timeout120s e todos os prazos existentes. Vídeo e sleep não servem de prova.

## Resultados atuais e negativos preservados

| Ensaio | Testes/falhas/erros/ignorados | Resultado |
| --- | --- | --- |
| negative-01 antes de produção |2/2/0/0| Nega arranque1 sem perda e DNS→connect após expiração sem tick. |
| focused-01 após correção |2/0/0/0| Os mesmos dois oráculos passam. |
| pertinent-01 |114/0/3/0| Negativo de preparação dos novos vetores/rigs, preservado. |
| pertinent-02,6classes autorizadas |168/0/0/0| Inclui TCP/JVM/UDP e três migrações. |
| pertinent-03,3classes locais após novos controlos |117/0/0/0| Inclui todos os papéis, perdas3→2→1, shutdown/observer. |
| regression-01, clean verify JDK21 |**1736/1/0/0**| **BUILD FAILURE**, único D11a em OttApplicationTest fora do âmbito. |

[Manifesto de entrada](../../../experiments/construction/036-overlay/implement-01/entry-state.json),
[resultados completos](../../../experiments/construction/036-overlay/implement-01/regression-01/result.json),
[79 hashes fonte/POM](../../../experiments/construction/036-overlay/implement-01/regression-01/source-POM-sha256.json),
[33XML](../../../experiments/construction/036-overlay/implement-01/regression-01/surefire-reports),
[logs JVMs/fixtures](../../../experiments/construction/036-overlay/implement-01/process-run-manifest.json).
A diferença face1721 é **15 testes novos,0 removidos**:10Discovery,3Manager,
1Recovery e1controlo da barreira JVM. As seis classes autorizadas passam na
regressão final, incluindo30Discovery/58Manager/30Recovery/11Monitor/40routing/
3integração,172 testes. O build parou em test; **não produziu JAR novo**.

O pertinent-01 preserva3 erros de fixture: M08 saltava o relógio por mais de meia
volta antes de criar Peer; corrigido posicionando relógio antes das sessões do
vetor de wrap. M09 incluía o próprio sender, logo era snapshot inválido, não
filtro da cache; corrigido para entradas self/configurada válidas no wire.
D16 reparado ainda não preparava a perda; passou a usar a mesma preparação
explícita. Não houve mudança de produção para obter verde nesses três casos.
O teste adicional de snapshot inválido confirma rejeição atómica sem watermark.

## Impedimento Q-C-65 — proposta antes de qualquer alteração fora do âmbito

[Patch exclusivo não aplicado](../../../experiments/construction/036-overlay/implement-01/q-c-65-proposal/resolution.patch)
e [diagnóstico](../../../experiments/construction/036-overlay/implement-01/q-c-65-proposal/README.md).
D11a aguarda DISCOVERY_CACHE_REJECTION em nós que só têm1ACTIVE inicial e um
HELLO rejeitado antes de ACTIVE; não houve ≥2→1. XML no timeout confirma os dois
outros termos da conjunção, sem cache rejection/Down. Logs finais de cleanup
estão separados da fotografia no timeout. A migração precisa de um **nono
caminho Java só de teste**, OttApplicationTest.java, não autorizado nesta etapa.

Proposta mantém todos os oráculos funcionais/prazos e troca apenas a expectativa
pré-perda por ausência de aprendizagem. `git apply --check` passou; fonte real
permanece igual ao original. Não se aplicou o patch, não se repetiu simplesmente
a regressão e não se atribui a esta causa o D11a histórico, R17 ou a recusa Play.

## Próximo checkpoint

Resolver Q-C-65 por aprovação explícita antes de tocar nesse teste. Depois,
verificações focadas/classe/regressão em diretórios novos e reapresentar Implement.
V-035/D01–D24 tem [mapa de prova de implementação](../../../experiments/construction/036-overlay/implement-01/oracle-map.md),
**não** consolidação/aceitação Test. Manual humano, revisão técnica final e
integração continuam obrigatórios para fecho; não presumir revisor ou aprovação.
R17 e recusa original permanecem sem causa exata estabelecida. Sem manual,
fecho, commits, push, outro IMP ou gates externos novos nesta autorização.
