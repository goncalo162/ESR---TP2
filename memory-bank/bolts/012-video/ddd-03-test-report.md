---
unit: "005-video"
bolt: "012-video"
stage: test
status: accepted
created: "2026-11-28T22:49:26Z"
updated: "2026-11-28T23:40:53Z"
---
# IMP-020 — Test Report

## Autorização e âmbito

Test foi autorizado pelo utilizador em 2026-11-28T22:47:24Z. A execução e as
alterações de teste ficaram limitadas aos quatro caminhos allowlisted para
IMP-020:

- `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java`
- `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java`
- `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java`
- `Projeto/src/test/java/pt/uminho/esr/ott/integration/VideoForwardingIntegrationTest.java`

Na retoma autorizada para completar Q-C-52, foi acrescentado apenas um seam
package-private de resolução injetável em `UdpTransport.java`, ficheiro de
produção já allowlisted. `Transport.java` e testes fora da lista não foram
alterados. Depois, o utilizador autorizou exclusivamente a correção de
`RouteTraceTest.java` com `strace`, seguida da execução dos três cenários e da
suíte completa. Não foram alterados ficheiros de produção. `docs/09-TESTING-STRATEGY.md`,
este relatório e os registos de estado foram atualizados a pedido. Não foi
executada playback local nem validação manual humana.

## Comandos executados

```text
cd Projeto && mvn -q -Dtest=StreamForwarderTest,UdpTransportTest,OttApplicationTest,VideoForwardingIntegrationTest test
cd Projeto && mvn -q -Dtest=StreamForwarderTest test
cd Projeto && mvn -q -Dtest=StreamForwarderTest,UdpTransportTest,VideoForwardingIntegrationTest,OttApplicationTest#m20VideoRuntimeUdpCompositionShutdownTerminatesWithinBudget test
cd Projeto && mvn -q -Dproject.build.directory=/tmp/esr-imp020-target-20261128 -Dtest=StreamForwarderTest#crossStreamSharedFifoDropsOldestAndAttributesLossToRemovedStream test
env JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 PATH=/usr/lib/jvm/java-21-openjdk-amd64/bin:/usr/bin:/bin mvn -B -ntp -f Projeto/pom.xml -Dtest=RouteTraceTest test
env JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 PATH=/usr/lib/jvm/java-21-openjdk-amd64/bin:/usr/bin:/bin mvn -B -ntp -f Projeto/pom.xml test
env JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 PATH=/usr/lib/jvm/java-21-openjdk-amd64/bin:/usr/bin:/bin mvn -B -ntp -f Projeto/pom.xml test '-DargLine=-javaagent:/home/luis/.m2/repository/org/jacoco/org.jacoco.agent/0.8.12/org.jacoco.agent-0.8.12-runtime.jar=destfile=/home/luis/ESR/ESR---TP2/Projeto/target/012-video-jacoco.exec,append=false'
env JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 PATH=/usr/lib/jvm/java-21-openjdk-amd64/bin:/usr/bin:/bin mvn -B -ntp -f Projeto/pom.xml org.jacoco:jacoco-maven-plugin:0.8.12:report -Djacoco.dataFile=/home/luis/ESR/ESR---TP2/Projeto/target/012-video-jacoco.exec
```

Ambiente inicial: Maven 3.6.3, Java 25.0.5.1 default do host, Linux. As
repetições finais usaram JDK 21.0.13.1 explicitamente por `JAVA_HOME`, conforme
requerido pelo projeto. A execução inicial das sete falhas não usou o JDK 21.
O observador de UDP confirmou `strace -- version 5.16`; a prova prévia de
ptrace sobre uma JVM terminou com exit code 0.
JaCoCo 0.8.12 instrumentou o fork de testes sem alteração do POM; as JVMs
filhas dos testes CLI não foram instrumentadas.

## Resultados reais

### Cobertura focada IMP-020 adicionada

Em 2026-11-28T22:53:49Z, o comando Maven focado passou integralmente:

- `StreamForwarderTest`: 5 testes, 0 falhas, 0 erros.
- `UdpTransportTest`: 3 testes, 0 falhas, 0 erros.
- `VideoForwardingIntegrationTest`: 1 teste, 0 falhas, 0 erros.
- `OttApplicationTest#m20VideoRuntimeUdpCompositionShutdownTerminatesWithinBudget`:
  1 teste, 0 falhas, 0 erros.

Testes reais medidos:

- limites de capacidade de egress;
- upstream não autorizado, epoch antiga e duplicado sem fan-out;
- fan-out para dois downstreams e preservação dos bytes OTT1;
- FIFO partilhada entre duas streams com descarte de um item e atribuição do
  contador à stream removida;
- encerramento dos workers do forwarder;
- bind, loopback UDP, limites de datagrama e fecho de `UdpTransport`;
- origem→relay→dois sinks sobre UDP loopback real, com três datagramas
  distintos, bytes inalterados e rejeição de duplicado/origem não autorizada;
- encerramento do `VideoRuntime` de `OttApplication` dentro de 1 segundo.

Em 2026-11-28T22:57:03Z, o teste FIFO foi reforçado e reexecutado
isoladamente: 1 teste, 0 falhas, 0 erros. Verifica a ordem de envio A1, A2,
B2, confirma que o item globalmente mais antigo B1 foi removido, e que o
descarte foi contado apenas para a stream B; assim também confirma a admissão
do novo item B2. Este é um teste de componente, não a execução completa de
V-021. O Maven ainda alterou `Projeto/target/.../inputFiles.lst`; o artefacto
foi restaurado ao estado limpo anterior ao comando e não consta nas alterações.

### Resultados da execução ampla inicial

- A execução inicial de `OttApplicationTest` no Java 25.0.5.1 executou 53 testes:
  46 passaram, 7 falharam, 0 erros, 0 ignorados.
- Os 7 testes que falharam foram casos de aplicação/processo em live:
  `D11aIncompatibleInputRejectsOnlyPeerWhileCliAndDiscoveryRemainUsable`,
  `m06AndM08ActiveErrorIsObservedAndReconnectNeedsNoBootstrap`,
  `m13ClosedStdoutTerminatesInsteadOfBlockingOwner`,
  `m07AbruptPeerDeathLeavesSurvivorsRunningAndRestartReconnects`,
  `m09RealBindFailureRollsBackAndReturnsThree`,
  `m04NeighborsWorksDuringDiscoveryAndQuitClosesBlockedStdin`, e
  `v008FourRolesConvergeAndPeerLeaveDoesNotRestartSurvivors`.
- As falhas registadas terminaram por deadline/processo, não por asserções
  V-021 específicas.
- Comparação concreta das sete falhas: a mesma seleção falhou 7/7 no commit
  baseline `10404edc97a075a97d698cc2c8c032fcd70c3cd3`, também com Java 25 e
  mensagens `process deadline`. No JDK 21 suportado, a seleção passou 7/7 no
  baseline, e a classe atual passou 54/54. A evidência não suporta classificar
  estas falhas como regressão de IMP-020 no runtime suportado; também não
  determina a causa interna do comportamento observado apenas no Java 25.

Detalhe observável de cada deadline Java 25, no worktree atual e no baseline:

| Teste | Evidência do processo no deadline |
|---|---|
| `D11aIncompatibleInputRejectsOnlyPeerWhileCliAndDiscoveryRemainUsable` | Bootstrap continuava `READY`/`STARTED`; falhou em `OttApplicationTest.java:809`. |
| `m06AndM08ActiveErrorIsObservedAndReconnectNeedsNoBootstrap` | Bootstrap continuava `READY`/`STARTED`; falhou em `:560`. |
| `m13ClosedStdoutTerminatesInsteadOfBlockingOwner` | O processo não terminou no limite; não havia outra mensagem explicativa; falhou em `:496`. |
| `m07AbruptPeerDeathLeavesSurvivorsRunningAndRestartReconnects` | N0 `STARTED`, com `READY`, `NeighborUp` e probes observados antes do deadline; falhou em `:537`. |
| `m09RealBindFailureRollsBackAndReturnsThree` | Relay emitiu `Diagnostic[phase=FAILED, reason=TRANSPORT]` e `FATAL IllegalStateException: Neighbor service: TRANSPORT`, mas não saiu no prazo; falhou em `:490`. |
| `m04NeighborsWorksDuringDiscoveryAndQuitClosesBlockedStdin` | Relay emitiu `NEIGHBORS count=0` e `DISCOVERING/TRANSPORT` repetidos antes do deadline; falhou em `:478`. |
| `v008FourRolesConvergeAndPeerLeaveDoesNotRestartSurvivors` | Bootstrap continuava `READY`/`STARTED`; falhou em `:458`. |

### Retoma: Q-C-52, V-021 e suíte completa

Com JDK 21.0.13.1 e Maven 3.6.3, a seleção IMP-020 completa passou: 66 testes,
0 falhas/erros/skips — `StreamForwarderTest` 6/6, `UdpTransportTest` 5/5,
`OttApplicationTest` 54/54 e `VideoForwardingIntegrationTest` 1/1.

Q-C-52 tem dois testes determinísticos com resolver injetado:

- falha DNS produz tentativa imediata, retries após os intervalos configurados,
  mantém o mesmo host em cooldown de 5 s e nem `preResolveHost` nem warmup
  reiniciam/contornam o ciclo;
- ao remover e reativar host com resolução anterior ainda em curso, o resultado
  antigo não satisfaz a nova entrada; é feita uma segunda resolução e não surge
  falha global do transporte.

A integração registou exatamente três datagramas distintos no ingresso do
relay e três em cada sink para o intervalo contabilizado, com as mesmas chaves
OTT1 e bytes originais. Uma cópia repetida foi observada no ingress, deduplicada
e não apareceu nos sinks. Uma origem remota não autorizada e a epoch antiga
enviada pelo endpoint autorizado produziram zero fan-out. Os counters finais
foram `accepted=3`, `sent=6`, `localDelivered=0`, com um descarte em cada razão
`DUPLICATE`, `UNAUTHORIZED_UPSTREAM` e `STALE_EPOCH`. Shutdown do relay e do
forwarder terminou dentro de 1 s.

No teste C+1 com capacidade 2, A1 ficou em envio bloqueado, B1/A2 ocuparam a
FIFO e B2 desalojou B1; a ordem observada foi A1, A2, B2, com o drop contado
apenas para B. Enquanto o envio C1 estava bloqueado, a outra saída avançou e
uma ligação `Transport` TCP recebeu `PROBE_PONG` em até 1 s. Os workers TCP e
forwarder terminaram dentro do orçamento testado.

Diagnóstico das três falhas iniciais: `CliGraph` ligava sockets UDP às portas
`data.port` antes de iniciar os nós, e `UdpTransport` precisa ligar essas
mesmas portas. A correção autorizada removeu essa reserva UDP e executa cada
processo CLI sob `strace -f -qq -yy -e trace=sendto,sendmsg,sendmmsg`, guardando
um trace por processo. `assertNoVideo()` verifica os endereços de destino
`htons(data.port)` em todos os traces, preservando o oráculo sem interferir com
o bind de produção. A pré-verificação falha explicitamente se Linux, `strace`
ou permissão ptrace não estiverem disponíveis; não há skip.

Com JDK 21.0.13.1, a classe `RouteTraceTest` passou 41/41, incluindo
`t14LargeRealCliListingEscapesTitlesYieldsToQuitAndRejectsSecondCursor`,
`t15T16RealCliTcpDiamondAlternativeEofAndNoVideo` e
`t16RealTcpEofDuringPendingTraceTerminatesWithoutWaitingForOrigin`. Os três
cenários que falhavam passaram, e a verificação de ausência de tráfego UDP
usou efetivamente `strace 5.16`.

A suíte completa executou 1612 testes: 1612 passaram, 0 falhas, 0 erros e
0 skips. Resultado Maven: `BUILD SUCCESS`. O resultado técnico foi aceite pelo
utilizador em 2026-11-28T23:36:35Z.

JaCoCo mediu a cobertura de linhas do bundle completo em 89,69% (8105/9037),
acima do critério genérico DDD de >80%.

## V-021

V-021 passou os critérios automatizados e foi aceite pelo utilizador, que em
2026-11-28T23:36:35Z instruiu explicitamente o fecho do Test, V-021 e bolt.
Parte do cenário foi medida sobre UDP
loopback real: três datagramas foram contados no ingress do relay e em cada
um dos dois sinks, com chaves e bytes OTT1 idênticos; o duplicado adicional,
origem não autorizada e epoch antiga não produziram entrega indevida. Foram
validados counters integrados, FIFO C+1, progresso de outra saída, resposta TCP
e shutdown delimitado. A suíte completa agora passa.

Perdas durante warmup DNS não são usadas como evidência. Não foi executada
reprodução manual, revisão independente por Fillmore ou integração/merge em
`main`; nenhum desses resultados é alegado. Estes gates continuam pendentes
para uma entrega mais ampla, mas não bloqueiam este fecho local, que procede
por instrução explícita do utilizador sem converter gates não executados em
resultados PASS.

## Critérios de aceitação

- [x] Snapshot ativo rejeita origem não autorizada, duplicado e epoch obsoleta
  nos testes focados.
- [x] Replicação única por downstream confirmado foi medida em loopback real
  para três fragmentos e dois sinks.
- [x] Counters integrados: aceites, enviados, entrega local e descarte por
  duplicado, upstream não autorizado e epoch antiga foram assertados.
- [x] FIFO C+1 com capacidade 2 removeu o item globalmente mais antigo (B1),
  atribuiu o descarte à stream B e admitiu o item novo B2.
- [x] Outra saída e resposta TCP `PROBE_PONG` progrediram durante a saturação.
- [x] Encerramento do forwarder, `UdpTransport` e `VideoRuntime` foi medido
  em testes focados dentro do orçamento.
- [x] Suíte completa sem falhas: 1612/1612, 0 falhas/erros/skips, JDK 21.0.13.1.
- [x] V-021 automatizada aceite pelo utilizador em 2026-11-28T23:36:35Z.

## Estado

Test e V-021 foram aceites pelo utilizador e o bolt foi fechado por instrução
explícita em 2026-11-28T23:36:35Z. A seleção IMP-020 passou 66/66, a classe
`RouteTraceTest` passou 41/41, a suíte completa passou 1612/1612 e JaCoCo
registou 89,69% de cobertura de linhas no bundle. O fecho não afirma reprodução
manual, revisão independente por Fillmore ou integração em `main`; esses gates
não foram executados.
