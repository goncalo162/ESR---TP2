# IMP-025 — diagnóstico JFR separado em R

A autorização foi registada antes da edição. O JAR diagnóstico foi
construído numa cópia isolada do JAR aprovado. A comparação por entrada
do arquivo confirmou alterações apenas nas classes compiladas de
`StreamForwarder.java` e `UdpTransport.java`. BOOT, S, C1 e C2 usaram
o JAR aprovado durante a sessão. O JAR diagnóstico e o JFR foram
ativados exclusivamente na JVM de R.
[Autorização](authorization.md) · [Delta aplicado à cópia](relay-jfr.patch) · [Hashes](artifact.json)

## Controlos antes de CORE

Passaram 11 testes focados de `StreamForwarderTest` e `UdpTransportTest`
em JDK21, num módulo Maven de trabalho separado. O controlo adicional
usou sockets UDP reais em loopback e uma confirmação de routing
fornecida pelo auxiliar. Observou os seguintes percursos:

- 10 e 13 chegaram à JVM e ambos os fragmentos seguiram nos dois ramos.
- 11 entrou na JVM e saiu para C1. Em C2, a fila admitiu os fragmentos,
  mas a consulta de cache do envio devolveu `ABSENT` e o canal não foi chamado.
- 12 entrou na JVM após a expiração real da entrada de S. A consulta
  feita na validação do upstream devolveu `EXPIRED`, o forwarder registou
  `UNAUTHORIZED_UPSTREAM` e nenhum ramo admitiu os fragmentos.
- Com a propriedade de diagnóstico desligada, o recording registou zero
  eventos próprios e o controlo terminou normalmente.

[Verificação dos controlos](control-verification.json) · [Testes JDK21](jdk21-focused.log)

## Critério de correlação

A gravação está limitada a 16 MiB. A amostragem usa a stream A, os
primeiros 750 ms de cada início observado e intervalos de ±1,25 s em
torno de 60/120/180 s após a primeira receção e 60 s após ativar o
primeiro caminho para C2. O coletor conserva W1/W2/W3 e os PCAPs de
ingresso e saída atuais. Esta execução tem âmbito de diagnóstico.
[Configuração JFR](relay.jfc) · [Wrapper de R](java-relay-only.sh) · [Argumentos efetivos](core-java-argv.log)

O correlator junta os eventos e os PCAPs por stream, época, sequência,
fragmento e ramo. Associa a sessão TCP local registada em R e confirma
o estado da mesma consulta de cache através do contexto do datagrama na
thread efetiva do ingresso ou da saída. As amostras emparelhadas de UTC
e relógio monotónico são verificadas independentemente do instante em
que cada evento JFR foi gravado. As chaves de controlo demonstram a
correspondência de bytes entre SR e a saída e o resultado de envio.
Uma chave sem cadeia causal única fica classificada como inconclusiva.
[Correlator](correlate-relay.py)

## Resultado em CORE

`imp025-relay-core-01` completou W1, W2 e W3. O recording incluiu 13 012
eventos, sem `jdk.DataLoss` observado. A dispersão entre as amostras
de relógio de R e do coletor ficou em 1,31 ms. Os três PCAPs reportaram
zero drops de kernel e interface. Oito chaves de controlo, distribuídas
pelas janelas e ramos ativos, ficaram associadas ao envio registado e
a bytes idênticos no ingresso e na saída.
[Manifesto e hashes](imp025-relay-core-01/manifest.json) ·
[Gravação original](imp025-relay-core-01/relay.jfr) · [Correlação](core-correlation.json)

### Causa observada apenas nesta ocorrência de 601

Em W1, os sete fragmentos de 601 estavam no PCAP de ingresso SR e
foram recebidos pelo canal da JVM de R. Os eventos para as mesmas
chaves mostram a confirmação de S e o ramo de C1 ainda visíveis. A
consulta feita por `matches` ao validar o upstream devolveu `EXPIRED`
para o endereço de S em todos os fragmentos. A cache estava expirada
havia 34,7–39,8 ms e foi reposta 17,2–22,3 ms após essas consultas.
O forwarder registou `UNAUTHORIZED_UPSTREAM`, antes de admitir os
fragmentos numa fila de saída. Nenhum chegou ao PCAP RC1. As validades
observadas para o upstream e C1 ainda dispunham de cerca de 5,88 s e
3,88 s, respetivamente.
[Resolução por fragmento](core-correlation.json) ·
[Horizontes e validades calculados](core-summary.json)

Na ocorrência canónica anterior, 601 já faltava no PCAP SR. O novo
resultado localiza a falta desta sessão em R e preserva a causa da
ocorrência canónica anterior por estabelecer.
[Negativo canónico anterior](../../../scenario-1/runs/imp025-technical-04/analysis.json)

### Faltas sem causa estabelecida

- **W2, 1192.** A sequência inteira faltou em SR nesta execução. A
  observação em R deixa a causa por estabelecer.
- **W3, 1887.** Os doze fragmentos constam de SR e faltam em RC2. O
  intervalo começa aos 190,397 s desde o primeiro datagrama capturado
  em SR e fica fora da amostragem JFR. A receção pela JVM e o resultado
  do envio para essa sequência ficaram por observar.

As faltas históricas 1190/0, 1297 e 1788/2–8 não foram reproduzidas
com a mesma chave e percurso nesta investigação. W2/W3 continuam
inconclusivas quanto à causa das faltas anteriores nos ramos.
[Análise da corrida diagnóstica](imp025-relay-core-01/analysis.json) ·
[Casos inconclusivos](core-summary.json)

A sessão foi removida e as JVMs e os capturadores terminaram. O
contentor regressou ao estado `exited`. Os negativos anteriores
continuam arquivados em separado.
[Fecho da sessão](session-01/close-observed.json) ·
[Preservação das execuções anteriores](prior-evidence-verified.json)

O 029-core fica em Implement. V-025-B mantém o JAR aprovado, os
critérios atuais e o resultado canónico reprovado. G-CORE e Test
continuam pendentes. Luis fará o manual após uma execução válida de
V-025-B e antes de aprovar Test. Esta recolha termina na reapresentação
do diagnóstico.
