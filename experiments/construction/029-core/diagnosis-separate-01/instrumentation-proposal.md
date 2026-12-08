# Proposta de instrumentação de diagnóstico — IMP-025

Proposta para aprovação prévia. O JAR atual e os seus oráculos continuam a
ser a base de V-025-B. A gravação teria um JAR diagnóstico com hashes
próprios, numa sessão à parte. Os perfis, a topologia, as janelas, os
prazos e os limites das filas continuariam a ser os aprovados.

## Lacuna 601 — três ficheiros de produção

Instrumentar apenas as classes abaixo com eventos JFR privados, ativos
por configuração de gravação e pela propriedade
`-Dott.diagnostic.source601=true` explícita em S.
Filtrar A e sequências 598–604, incluindo fragmento e destino `R` quando
existirem. Para a cache, restringir os eventos ao endereço de R
`10.0.0.1:5301`. O evento contém o instante monotónico, o UUID de
stream, `serverEpoch` e `frameSeq`. Nos eventos por datagrama, acrescentar
`fragmentIndex`, `fragmentCount`, número de bytes, nó de destino e
`connectionId`. Usar a hora UTC do JFR e uma amostra UTC/monotónica da JVM
para conferir a janela de observação com o PCAP. Correlacionar por identidade
mesmo se os eventos de threads diferentes forem gravados fora de ordem.

| Ficheiro proposto | Ponto e dados |
| --- | --- |
| [StreamingServer.java](../../../../Projeto/src/main/java/pt/uminho/esr/ott/server/StreamingServer.java) | Em `offerEmitOnOwner`, registar `ASSIGNED` depois de atribuir `frameSeq` e antes de `FramePort.admit`. Registar a resposta `ADMITTED`, `REFUSED`, `UNAVAILABLE` ou falha pelo mesmo identificador. Incluir tamanho e timestamp de média, sem copiar JPEG. |
| [StreamForwarder.java](../../../../Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java) | Em `injectLocalFrame` e `processLocalFrame`, distinguir admissão local, recusa por cap/lifecycle e revalidação que descarta a emissão. Registar fragmentação e decisões por pacote no caminho para `EgressQueue`. Para `QUEUE_FULL` e poda, registar a chave do item descartado, incluindo o item expulso. No worker de saída distinguir `STALE_DOWNSTREAM`, início de envio e retorno do sender. |
| [UdpTransport.java](../../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java) | Em `send`, usar a mesma consulta de cache já usada pela lógica de envio. Registar se o endereço estava presente e válido, expirado, ausente ou ainda em resolução, com o horizonte observado. Registar a chamada de `DatagramChannel.send` e o retorno real, zero, incompleto ou exceção. Para R, registar publicação do novo endereço e validade pelo resolver, com timestamp capturado nessa publicação. |

No worker de saída e no transporte, recuperar os campos do cabeçalho
OTT1 já validado com leitura limitada do cabeçalho. Distinguir posição do
fragmento e quantidade, sem nova descodificação JPEG, cópia de payload,
tentativa UDP, DNS no worker de envio ou alteração de cache. Gravar eventos
curtos com a API de JFR do JDK21, sem I/O de aplicação nos workers, escrita
na consola, dependências, filas ou threads da aplicação adicionais. A
gravação JFR terá ficheiro próprio e limite de 16 MiB. Habilitar a
observação de `jdk.DataLoss`. Uma gravação truncada, com perda ou sem os
controlos 600 e 602 completos será inconclusiva.

Na leitura, exigir correspondência entre atribuição e admissão, entre
fragmentos e eventos de envio e entre o datagrama da sessão esperada e o
PCAP S-out/R-in. `ADMITTED` seguido de `CACHE_EXPIRED` para todos os
fragmentos ausentes, sem chamada a `DatagramChannel.send` e com renovação observada,
sustentaria a hipótese de cache para aquela ocorrência. `ADMITTED` com
descarte no forwarder localiza a falta antes de UDP. Retorno de envio
completo sem datagrama exige investigar a observação ou o caminho abaixo
de Java. Ausência de um evento isolado nunca identifica uma causa.

Antes do CORE, verificar no JDK21 o registo de um percurso positivo,
de uma recusa local e de um retorno sem envio no controlo de cache.
Conferir identidade de fragmentos, limites, desligamento do diagnóstico,
hashes do JAR e dos PCAPs. Uma alteração de comportamento exigirá uma
proposta distinta após diagnóstico.

## Play — proposta separada e condicional

Se a recusa reaparecer e for necessário provar a condição precisa, a
ampliação adicional é apenas
[StreamingClient.java](../../../../Projeto/src/main/java/pt/uminho/esr/ott/client/StreamingClient.java),
numa gravação distinta em C2. Em `play`, capturar no lock existente a
revisão de catálogo, entrada e métrica para A, geração, estado de seleção,
fecho, falha e controlo. Emitir um evento por pedido explícito, com o ramo
efetivo, o resultado e o token de seleção apenas quando criado ou reutilizado.
Na correlação, usar a ordem do único comando e resposta, o instante
monotónico e o UUID da stream. Se houver pedido de controlo, conservar
o seu `operationId` e o token existente em `driveControl`. Capturar valores sob lock e
gravar fora dele. O controlo deve distinguir recusa por catálogo de um
Play aceite que ainda aguarda autorização. A revisão não altera o contrato
de catálogo, os pedidos de ativação, nem o orçamento de 20 s.

As duas propostas são independentes. A causa exata da recusa anterior de C2
e a causa da lacuna histórica permanecem por estabelecer. V-025-B continua
a exigir as três janelas W1/W2/W3, partilha de tronco, continuidade de C2
após Stop de C1 e poda após o último Stop. Implement, G-CORE e Test
continuam pendentes. O manual pessoal precede aprovação de Test. Revisão
Denji e integração precedem o fecho.
