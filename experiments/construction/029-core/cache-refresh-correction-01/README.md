# IMP-025 — correção da cache UDP para revisão

Luis aprovou a renovação antecipada e a exceção foi registada antes da edição. O delta Java está limitado a `UdpTransport.java` e `UdpTransportTest.java`. A correção usa o resolver existente para os hosts ativos, a partir de um segundo antes do TTL de 60 s. Cada resultado publica um conjunto imutável de endereços com o respetivo prazo. Uma renovação atrasada ou falhada conserva a validade original e o ingresso volta a rejeitar o upstream no prazo exato até haver nova resolução bem-sucedida. A validação de IP e porto do forwarder continua a ser aplicada. [Autorização](authorization.md) · [Delta Java](correction.patch)

## Fronteira do TTL e controlos

No negativo em JDK21, a única mudança em produção foi a injeção do relógio da cache. O forwarder aceitou o fragmento em `t=60 s − 1 ns`. Em `t=60 s` rejeitou o fragmento seguinte com `UNAUTHORIZED_UPSTREAM`. Na mesma tentativa, `renewed=false`, `resolveCalls=1` e `queuedSends=0`. O estado de routing foi mantido e o teste usou o codec OTT1 real, a entrada pública do forwarder e um sender controlado. [Log negativo](negative/maven.log) · [XML negativo](negative/surefire/TEST-pt.uminho.esr.ott.transport.UdpTransportTest.xml) · [Delta da reprodução](negative/clock-and-reproducer.patch)

| Caso | Resultado com a correção |
| --- | --- |
| Renovação antes do prazo | C1 recebeu os bytes do fragmento na fronteira do TTL original. O novo TTL expirou 60 s após a publicação. |
| Renovação bloqueada | O resultado original foi usado até `60 s − 1 ns`. Em `60 s` o forwarder rejeitou a origem. A publicação tardia restabeleceu o encaminhamento. As revisões repetidas não duplicaram a resolução. |
| Falha de renovação | O erro do host ficou visível sem falha global. A entrada conservou o prazo original e foi rejeitada quando este expirou. O retry bem-sucedido restabeleceu a entrega. |
| IP e porto | O IP retirado do conjunto resolvido foi rejeitado com o porto correto. O IP correto com o porto errado também foi rejeitado. |
| Remoção durante renovação | O resultado da resolução em curso foi ignorado mesmo quando o host voltou a ser ativo antes de ela terminar. Só a resolução da nova entrada a publicou. |

`UdpTransportTest`, `StreamForwarderTest` e `VideoForwardingIntegrationTest` passaram com 16 testes. `clean verify` em JDK21 passou com 1740 testes, zero falhas, erros ou ignorados, em 33 XML. São os 1736 testes históricos mais quatro casos em `UdpTransportTest`. O build isolado conservou o JAR aprovado no caminho usado anteriormente. [Testes focados](focused/maven.log) · [Regressão](verify/maven.log) · [JDK e Maven](jdk21-maven-version.log)

## JAR normal para revisão

O JAR foi produzido pelo `clean verify`, sem a instrumentação JFR de diagnóstico. A comparação do conteúdo com o JAR aprovado confirmou alterações apenas em quatro entradas de classes de `UdpTransport`, incluindo o novo record privado. Os 254 hashes dos inputs conferem entre a cópia do build e a árvore de trabalho. Foram reconferidos os dois JARs anteriores e os hashes de 612 ficheiros de sete execuções arquivadas. [Manifesto do build](artifact.json) · [Hashes dos inputs](build-inputs-sha256.json) · [Auditoria de preservação](prior-evidence-verified.json)

JAR normal com SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`. [Descarregar o JAR](verify/ott-streaming.jar) · [Ficheiro SHA-256](verify/ott-streaming.jar.sha256)

## Estado da validação CORE

O 029-core fica em **Implement**, para revisão da correção e do JAR. V-025-B permanece **reprovado**. G-CORE e Test continuam pendentes. A correção trata a causa observada na ocorrência instrumentada em R. A lacuna canónica de 601 e as faltas W2/W3 continuam sem causa confirmada. A série W1/W2/W3 aguarda a revisão da versão corrigida, com os critérios atuais. Luis fará o manual após uma execução válida de V-025-B e antes de aprovar Test. O fecho exige revisão de Denji e integração. [Protocolo de medição](../../../scenario-1/measurement-plan.md) · [Negativo canónico](../../../scenario-1/runs/imp025-technical-04/analysis.json)
