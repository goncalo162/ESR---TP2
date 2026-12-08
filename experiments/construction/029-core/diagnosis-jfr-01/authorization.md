# IMP-025 — autorização de instrumentação JFR

Em 7 de dezembro de 2026, Luis autorizou a exceção de âmbito exclusivamente
para instrumentar os três ficheiros de produção seguintes num JAR diagnóstico
separado:

- `Projeto/src/main/java/pt/uminho/esr/ott/server/StreamingServer.java`
- `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java`
- `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java`

A autorização segue a [proposta apresentada](../diagnosis-separate-01/instrumentation-proposal.md).
O evento de UDP deve observar a própria consulta de cache que determina o
envio. A exceção conserva comportamento e limites e exige validar os
controlos em JDK21 antes de CORE. A instrumentação de Play continua sujeita
a decisão separada.

Os três ficheiros serão editados numa cópia de diagnóstico com a mesma base
do JAR aprovado. O delta, os hashes e o JAR diagnóstico serão arquivados em
separado. A série W1/W2/W3 de V-025-B usa o JAR aprovado e os oráculos, janelas
e prazos atuais. Implement, G-CORE e Test continuam pendentes. O manual
pessoal precede a aprovação de Test. Revisão Denji e integração precedem
o fecho.
