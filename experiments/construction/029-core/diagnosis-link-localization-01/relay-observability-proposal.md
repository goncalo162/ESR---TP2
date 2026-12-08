# Proposta separada — localizar faltas dentro de R

Proposta para aprovação prévia. A execução canónica encontrou 1190/0 em SR
e ausente em ambas as saídas, 1297 inteiro em SR/RC1 sem ocorrência em RC2,
e 1788/2–8 ausente em RC2. Os logs mostram sessões estáveis e renovações
com ACK, mas deixam por observar a receção no socket e a decisão de
forwarding de cada fragmento. A periodicidade dos PCAPs justifica observar
as consultas de cache de S e C2 separadamente. Nenhuma causa está atribuída.
[Evidência](README.md)

Acrescentar apenas diagnóstico opt-in no JAR separado usado em R, limitado
a `StreamForwarder.java` e `UdpTransport.java`. Tratar a instrumentação
autorizada anteriormente em S como evidência arquivada de outro ensaio.
As decisões seriam ligadas por stream, época, sequência, índice, nó e
sessão TCP local. A gravação teria filtro para a stream A, uma amostra de
controlo junto do início dos ramos e intervalos curtos em torno dos
horizontes de 60/120/180 s e da primeira utilização de RC2. As sequências
podem variar de uma execução para outra. A ausência de recorrência ou
perda de eventos daria resultado inconclusivo.

- Em `UdpTransport`, observar entrega do datagrama pelo canal de receção,
  destino no envio, decisão da mesma consulta de cache usada pelo envio,
  retorno do canal e horizonte de cache observado para S/C1/C2.
- Em `StreamForwarder`, observar o resultado da validação de origem com
  a consulta já usada por `matches`, a confirmação e as validades
  consultadas para encaminhar, a admissão e expulsão na fila de cada
  ramo, o resultado da revalidação no worker e o resultado do envio.
  Registar o alvo efetivo do descarte. Uma consulta de cache na receção
  só é atribuída a uma chave quando a consulta observada é a invocação
  correspondente dentro daquela validação.

Reutilizar os PCAPs SR/RC1/RC2 num ensaio diagnóstico separado. A
captura precede o socket, pelo que um pacote em SR só fica confirmado
como recebido pela JVM se houver o evento do canal. Um datagrama
recebido e rejeitado antes das filas distingue a via comum de eventos
por ramo. Um datagrama na fila seguido de decisão de cache, lease,
expulsão ou envio identifica a fronteira seguinte. Os eventos devem
ter limites explícitos e uma calibração monotónica própria. Não
alterar a semântica de routing, cache ou filas para produzir o diagnóstico.

A proposta não inclui corrigir a aplicação, instrumentar Play ou alterar
os oráculos. Qualquer correção comportamental deve ser apresentada depois
de um negativo causal e com o respetivo âmbito. V-025-B permanece com
o JAR aprovado e o roteiro atual.
