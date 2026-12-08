# IMP-025 — autorização de diagnóstico separado em R

Em 7 de dezembro de 2026, Luis autorizou a recolha de evidência em R
apenas com instrumentação diagnóstica nos seguintes ficheiros:

- `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java`
- `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java`

A autorização segue a [proposta de observação em R](../diagnosis-link-localization-01/relay-observability-proposal.md).
O JAR separado será executado apenas em R. Correlacionar PCAP de ingresso,
receção pelo canal Java, validação, filas e envio por ramo. Só atribuir
causa a uma falta observada na mesma ocorrência. Uma falta que não
reapareça deixa o diagnóstico inconclusivo. Reapresentar os resultados
antes de propor uma correção.

O JAR aprovado e os critérios de V-025-B continuam a ser a base da
validação canónica. Os negativos e resultados parciais existentes ficam
preservados. O 029-core fica em Implement. O manual de Luis será feito
após uma execução válida de V-025-B e antes de aprovar Test.
