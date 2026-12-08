# IMP-025 — investigação da lacuna 601 e da recusa de Play

Conferiram 345 ficheiros das quatro execuções anteriores, o JAR aprovado e
79 hashes de fontes Java/POM. Os dois controlos aqui registados usam esse
JAR com Java 21 em processos novos. São verificações do contrato público
em ambiente controlado. A execução CORE anterior é a fonte dos dados
de W1 e da recusa real.
[Preservação e versão](preservation.json) · [JDK](jdk.log)

## Lacuna 601

| Observação | Resultado |
| --- | --- |
| Ensaio 03, entrada de R | Sequência 600 aos 59,880 s e 602 aos 60,080 s desde o primeiro datagrama capturado. Nenhum fragmento de 601. |
| Diagnóstico 04, saída de S | Sequência 600 aos 59,898 s e 602 aos 60,102 s desde o primeiro datagrama capturado. Nenhum fragmento de 601. |
| Diagnóstico 04, entrada de R | A mesma lacuna e os mesmos bytes das chaves presentes na saída de S. |

O relógio relativo começou no primeiro datagrama de cada captura. O instante
em que S preencheu a cache de destino ficou por observar.
[Tempos e contagens](sequence-601-timing.json) ·
[Comparação S/R](../implement-linux-01/diagnosis-04-comparison.json)

`UdpTransport` dá 60 s de validade ao endereço resolvido e `cachedAddresses`
exclui uma entrada expirada. `preResolveHost` só agenda reposição depois de a
validade acabar, em chamadas de `refreshActiveHosts` que em S são feitas pelo
worker de warm-up separado por um `sleep(100)`. `send` devolve `false` se a
consulta ficar vazia, antes de chamar `DatagramChannel.send`. O controlo local
enviou a sequência 10, esperou a expiração real da cache durante cerca de 60 s,
observou `false` e ausência da sequência 11 no socket recetor, repôs a cache
e recebeu a sequência 12. O controlo reteve deliberadamente o refresh até
observar a expiração. Isso confirma o mecanismo e deixa por provar que
ocorreu no envio de 601 em S.
[Controlo UDP em loopback](udp-cache-loopback.log) ·
[Cache e send](../../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java) ·
[Warm-up de endpoints](../../../../Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java)

`StreamingServer.offerEmitOnOwner` atribui `frameSeq` antes de
`FramePort.admit`. `VideoRuntime.framePort` traduz a admissão na fila local
do forwarder em `ADMITTED` ou `REFUSED`. Uma admissão pode ser seguida por
descarte na revalidação da árvore ou época, fragmentação, fila de saída ou
transporte. As métricas públicas atuais agregam contagens e razões. O PCAP
vê apenas o datagrama enviado. A chave comum que permite localizar a quebra
é `(streamId, serverEpoch, frameSeq)`, acrescentando `fragmentIndex` e
a sessão TCP de destino na saída. O `sessionId` do cabeçalho OTT1 é
`serverEpoch`. A `connectionId` do relay é outro campo.
[Produtor](../../../../Projeto/src/main/java/pt/uminho/esr/ott/server/StreamingServer.java) ·
[Forwarder](../../../../Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java) ·
[Proposta de registo por sequência](instrumentation-proposal.md)

## Recusa de Play em C2

No ensaio 03, C2 recebeu `STREAM_WITHDRAW` de A com geração 40. O Play
respondeu `requested=false` e a seguir foi observado o anúncio de geração
41 da mesma época e ligação R–C2. O log em R não mostrou `ACTIVATE` de C2
para A. A ordem dos logs não mostra se a retirada tinha sido aplicada ao
catálogo interno quando `play` adquiriu o lock.
[Correlação de mensagens e resposta](play-correlation.json)

O contrato de `StreamingClient.play` exige entrada com métrica para uma
nova seleção. O ensaio controlado sob `TRUST_CONFIRMED_CONTEXT` confirmou
três decisões com clientes separados. Entrada ausente ou entrada sem métrica
produzem `requested=false` e zero pedidos à porta. Com entrada elegível,
Play devolve `true` e encaminha um pedido. Nesse caso o controlo foi
rejeitado pela porta configurada para esse fim, separando o retorno de Play
da admissão. Fecho, falha, controlo parado ou geração esgotada também podem
produzir `false` na aplicação. O resultado de C2 em CORE é compatível com
indisponibilidade temporária, sem identificação da condição exata. A
consulta `catalog` na CLI aplica `visibleAt` ao snapshot e `routes`
observa a seleção de routing. Nenhuma consulta revela, no mesmo instante,
o catálogo efetivo dentro do lock de `play`.
[Controlo do catálogo](play-catalog-controlled.log) ·
[StreamingClient](../../../../Projeto/src/main/java/pt/uminho/esr/ott/client/StreamingClient.java) ·
[Publicação em ClientRuntime](../../../../Projeto/src/main/java/pt/uminho/esr/ott/app/ClientRuntime.java)

O diagnóstico 04 registou Play único aceite e frames em C1 e C2 na mesma
época. O auxiliar mantém a espera de elegibilidade dentro de 20 s e a
recusa terminal daquele pedido. Uma observação de rota elegível pode
caducar antes de Play. A correlação de C2 em 03 fica como negativo.
[Controlo CORE positivo parcial](play-correlation.json)

## Reprodução dos controlos fora do CORE

```bash
evidence=experiments/construction/029-core/diagnosis-separate-01
jar=experiments/construction/036-overlay/test-01/artifacts/ott-streaming-1.0-SNAPSHOT.jar
jdk21=/usr/lib/jvm/java-21-openjdk-amd64
"$jdk21/bin/java" -Djava.awt.headless=true -cp "$jar" "$evidence/ContractProbe.java" cache
"$jdk21/bin/java" -Djava.awt.headless=true -cp "$jar" "$evidence/ContractProbe.java" play
```

O modo cache usa apenas sockets UDP efémeros em loopback. A primeira
invocação do auxiliar com porto explícito zero foi rejeitada pelo construtor.
A invocação preservada acima passa um porto local livre diferente de zero.
[Diagnóstico inicial do auxiliar](udp-cache-probe-invalid-bind.log)
