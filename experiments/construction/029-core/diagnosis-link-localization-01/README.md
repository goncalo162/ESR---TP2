# IMP-025 — localização das faltas nos PCAPs arquivados

Foram analisadas as duas execuções originais. A execução canónica
`imp025-technical-04` usou o JAR aprovado e fez W1/W2/W3. A execução
`imp025-jfr-core-02` instrumentou S numa sessão e época diferentes. Os
checksums das duas execuções conferiram. A extração do JFR e a correlação
original desse diagnóstico foram repetidas offline e produziram os
mesmos bytes. O resultado desta análise está separado dos originais.
[Correlação reproduzível](correlate-existing.py) · [Dados e linhas de referência](correlation.json)

## Sequência 601 em W1

Em `imp025-technical-04`, a sequência 600 termina em SR às
`19:46:15.819897 UTC` e 602 começa às `19:46:16.023441 UTC`. A sequência
601 falta integralmente em SR e no ramo ativo RC1. O intervalo é de
59,901 a 60,104 s desde o primeiro datagrama capturado em SR. O ensaio
canónico localiza a falta até ao ponto de captura no ingresso de R.
A execução de diagnóstico anterior sem JFR também observou a ausência
já na saída de S. Estes dados deixam em aberto a atribuição, admissão,
descarte e decisão de envio de 601 na ocorrência negativa.
[PCAP e análise canónica](../../../scenario-1/runs/imp025-technical-04/analysis.json) ·
[Comparação anterior S-out/R-in](../implement-linux-01/diagnosis-04-comparison.json)

Em `imp025-jfr-core-02`, 601 foi atribuído e admitido. A mesma ligação
de saída de S para R que consta do log de S foi usada nos sete envios.
Houve sete decisões `CACHE_FRESH` e sete retornos de envio bem-sucedidos.
Os sete fragmentos coincidem em bytes em S-out e R-in. A consulta de 601
ocorreu cerca de 23,6 ms após publicar a nova entrada de cache, segundo
o relógio monotónico de S. O diagnóstico continua inconclusivo para a
causa da lacuna anterior, porque a falta não se reproduziu nesta sessão.
A comparação global de relógios JFR/coletor também excedeu 5 ms.
[JFR, PCAPs e correlação original](../diagnosis-jfr-01/core-correlation.json) ·
[Cronologia da cache em S](../diagnosis-jfr-01/core-summary.json)

## Faltas nos ramos em W2 e W3

SR é a captura de ingresso em R. RC1 e RC2 são capturas nas interfaces
de saída de R. As chaves foram comparadas com os bytes OTT1 originais,
na mesma stream e época. Todos os fragmentos observados em ramo para
estas três sequências correspondem em bytes ao ingresso e aparecem uma
vez. A tabela delimita o ponto observado de cada falta.

| Fase e chave | SR | RC1 | RC2 | Localização sustentada |
| --- | --- | --- | --- | --- |
| W2, 1190 | 0–7 | 1–7 | 1–7 | Fragmento 0 presente no ingresso e ausente nas duas saídas. O padrão é compatível com uma decisão ou perda comum em R antes da replicação. A captura de ingresso não observa entrega ao socket nem permite excluir decisões independentes nas duas saídas. |
| W2, 1297 | 0–8 | 0–8 | nenhum | R encaminhou a sequência inteira para C1. A falta localiza-se no percurso de R para RC2 antes ou no ponto de captura de saída. Os dados não implicam perda do frame inteiro em S, no ingresso de R ou após a NIC de C2. |
| W3, 1788 | 0–8 | podado | 0–1 | Os fragmentos 2–8 desapareceram entre o ingresso de R e a saída para C2. Os fragmentos 0–1 já saíram para C2. Só C2 estava ativo, pelo que estes dados não distinguem uma decisão comum em R de uma decisão específica do ramo. |

O primeiro fragmento de 1190 foi capturado em SR aos 120,101 s desde
o primeiro datagrama nesse observador. O de 1788 apareceu aos 180,104 s.
O primeiro fragmento de 1297 chegou a SR cerca de 60,003 s após o
primeiro datagrama observado em RC2. São referências aos PCAPs e não
a instantes de publicação de endereços. A periodicidade é compatível
com uma hipótese de cache de 60 s. O código de R usa a cache de S na
validação do upstream no ingresso e usa a cache do destinatário no
envio. A expiração de uma entrada pode, por esses caminhos diferentes,
afetar todos os ramos ou só um. Os logs canónicos não registam qual
consulta, fila ou decisão de forwarding ocorreu para as chaves em falta.
[Validação do ingresso](../../../../Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java) ·
[Validade de cache e envio UDP](../../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java)

## Sessões, renovações e descartes

R registou uma sessão TCP observada para cada um de S, C1 e C2 durante
as janelas. Os eventos `NeighborDown` foram registados no fecho.
Os logs não contêm `ROUTE_SWITCH` nem mensagens de controlo `ERROR`
durante o ensaio. A associação por `requestId`, subscrição, revisão,
stream e época ligou cada pedido a um ACK observado no outro extremo:

| Relação | Pedidos observados | Revisões no fio | Resultado da associação |
| --- | --- | --- | --- |
| R→S | 1 ativação e 109 renovações | 0–109 | 110 ACKs correspondentes |
| C1→R | 1 ativação e 71 renovações | 0–71 | 72 ACKs correspondentes |
| C2→R | 1 ativação e 73 renovações | 0–73 | 74 ACKs correspondentes |

Os IDs de conexão foram verificados por extremo. O identificador de
conexão no emissor e no recetor é local a cada lado. Os logs em R junto
das consultas que enquadram as faltas incluem, por exemplo, o ACK
R→S da revisão 30 em torno de 601, o ACK R→S da revisão 60 em torno de
1190, a renovação C2→R 30 em torno de 1297 e o ACK R→S da revisão 90
em torno de 1788. O JSON preserva as linhas e os ACKs correspondentes.
As consultas têm instante monotónico observável. As linhas de
receção de controlo não têm timestamps próprios. Essa vizinhança no
log sustenta atividade de renovação e deixa por provar a validade
exata de um lease no instante de um fragmento.
[Renovações por vizinhança no log](correlation.json) ·
[Log de R](../../../scenario-1/runs/imp025-technical-04/logs/R.log)

Após a primeira amostra válida, as 148 amostras `video` de C1 e
147 de C2 mantiveram autoridade válida, mesma época, consumidor e
`grantRevision=1`, com `refused=0`. A revisão de grant local identifica
o contexto e pode manter-se durante renovações com o mesmo caminho e
sessão. Estes contadores de cliente não medem descartes no forwarder de
R. Os três `tcpdump` reportaram zero drops de kernel e o delta de
drops nas direções canónicas das interfaces de R foi zero. Os
originais não contêm descartes do socket UDP, da fila de saída ou do
forwarder atribuíveis a cada chave. Por isso, não é possível ligar
estas faltas a `UNAUTHORIZED_UPSTREAM`, `NO_ROUTE`, `STALE_DOWNSTREAM`,
`QUEUE_FULL` ou `SEND_FAILED` com estes ficheiros.
[Amostras e contadores](../../../scenario-1/runs/imp025-technical-04/manifest.json) ·
[Identidade do grant](../../../../Projeto/src/main/java/pt/uminho/esr/ott/routing/RoutingService.java) ·
[Contador de recusas do cliente](../../../../Projeto/src/main/java/pt/uminho/esr/ott/app/ClientRuntime.java)

## Estado

Implement, G-CORE e Test permanecem pendentes. V-025-B conserva o JAR
aprovado, a série W1/W2/W3, os três observadores, os oráculos, as janelas
e os prazos atuais. O manual pessoal precede aprovação de Test. Revisão
Denji e integração precedem o fecho. A [proposta separada de diagnóstico em R](relay-observability-proposal.md)
documenta a evidência necessária para resolver a fronteira restante.
