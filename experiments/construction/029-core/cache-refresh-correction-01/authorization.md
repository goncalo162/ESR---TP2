# IMP-025 — autorização da correção da cache UDP

Em 7 de dezembro de 2026, Luis aprovou a [proposta separada](../cache-refresh-correction-proposal-01/README.md) e autorizou exclusivamente estes dois caminhos Java, como exceção ao âmbito do 029-core:

- `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java`
- `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java`

Preservar o negativo na fronteira do TTL. Verificar a renovação bem-sucedida, atrasada e falhada, os controlos de IP e porto e a remoção com resolução em curso. Correr os testes pertinentes e `clean verify` em JDK21. Reapresentar a correção e o JAR normal para revisão antes de qualquer repetição de V-025-B.

O 029-core mantém-se em Implement. V-025-B conserva o resultado reprovado e os critérios atuais. A correção trata a causa observada na ocorrência instrumentada em R. A lacuna canónica de 601 e as faltas W2/W3 continuam sem causa confirmada. O manual de Luis decorre após uma execução válida de V-025-B, antes da aprovação de Test. O fecho exige revisão de Denji e integração.
