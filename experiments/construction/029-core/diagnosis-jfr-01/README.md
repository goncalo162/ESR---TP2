# IMP-025 — diagnóstico JFR da sequência 601

A exceção de três ficheiros foi registada antes da edição. As fontes
instrumentadas foram preparadas numa cópia isolada. O JAR diagnóstico
substitui apenas as classes compiladas dessas três famílias numa cópia
do JAR aprovado. A comparação por entrada do arquivo confirmou 35 classes
autorizadas diferentes e 391 entradas de conteúdo idênticas.
[Autorização](authorization.md) · [Delta aplicado à cópia](source601-jfr.patch) · [Hashes](artifact.json)

## Controlos JDK21 antes de CORE

- Passaram os 19 testes de `StreamingServerTest`, `StreamForwarderTest`
  e `UdpTransportTest` com as três fontes diagnósticas. Os testes correram
  num módulo Maven de trabalho separado. [Resultado](jdk21-focused.log)
- No controlo com recording ativo, as duas partes de 600 e 602 chegaram
  ao socket recetor. A sequência 601 foi admitida localmente após os 60 s
  de validade da cache. As duas partes receberam `CACHE_EXPIRED` na
  própria pesquisa usada pelo envio, com zero chamadas a
  `DatagramChannel.send`. O controlo aguardou a expiração antes de
  disparar deliberadamente esse envio e só depois repôs a cache.
  A sequência 603 foi recusada pelo forwarder fechado e a sequência 605
  foi entregue fora do filtro de registo. O recording desligado teve
  zero eventos próprios. Os controlos de forwarder/transporte são
  loopback e recorrem a uma confirmação de rota fornecida pelo auxiliar.
  [Validação dos eventos](control-verification.json) ·
  [Controlo ativo](control-enabled.log) · [Controlo desligado](control-disabled.log)

## Separação entre as execuções

O wrapper de diagnóstico carrega o JAR instrumentado e ativa o JFR só
na JVM de S. BOOT, R, C1 e C2 usam o JAR aprovado. A sessão de diagnóstico
compara PCAP S-out com R-in e não integra a série W1/W2/W3. O coletor
canónico usa o JAR aprovado em todos os papéis, com os mesmos oráculos,
janelas, prazos, topologia, perfis e limites.
[Wrapper de S](java-source-only.sh) · [Configuração JFR](source601.jfc)

## CORE com JFR — inconclusivo para a lacuna 601

O JFR correlacionou a atribuição, a admissão e os sete fragmentos enviados
de 601. Cada fragmento teve uma chamada bem-sucedida ao canal UDP. Os sete
fragmentos tinham os mesmos bytes em S-out e R-in. O mesmo controlo de
identidade foi feito para 598–604. A sequência 601 foi enviada com
`CACHE_FRESH`. Na escala monotónica de S, a primeira consulta de 601
ocorreu cerca de 23,6 ms após a reposição da cache, que ocorreu cerca de
40,7 ms após o vencimento anterior. A lacuna histórica ficou por reproduzir.
[Resumo](core-summary.json) · [Correlação por sequência](core-correlation.json)

O recording teve 270 eventos e não mostrou `jdk.DataLoss`. A comparação
entre as marcas UTC/monotónicas do JFR e as amostras do coletor teve
dispersão de 8,677 ms, acima dos 5 ms usados para a validação temporal.
A conclusão fica limitada à identidade e presença dos datagramas e à
ordem dos eventos no relógio de S. A diferença entre as duas fontes
de relógio ficou registada.
[Recording original](imp025-jfr-core-02/source601.jfr) · [Fecho](session-02/close-observed.json)

A primeira consulta após arrancar o contentor encontrou a porta gRPC
do CORE ainda sem listener. A prova arrancou numa pasta nova depois de
a consulta devolver uma lista de sessões válida. O primeiro retorno
ficou preservado. [Retorno antes de prontidão](sessions-before.json) ·
[Consulta pronta](sessions-ready.json)

## W1/W2/W3 com o JAR aprovado — FAIL

`imp025-technical-04` completou as três janelas de 60 s com o JAR
aprovado nas cinco JVMs. O analisador registou 23 erros. Nenhuma captura
reportou drops de kernel ou interface. Os datagramas alinhados e as
divergências foram:

| Janela | SR / RC1 / RC2 | Divergência |
| --- | --- | --- |
| W1 | 4 647 / 4 647 / 0 | A sequência 601 falta integralmente em SR e RC1. |
| W2 | 4 753 / 4 752 / 4 743 | O fragmento 0 de 1190 falta nos dois ramos. A sequência 1297 falta integralmente em RC2. |
| W3 | 4 624 / 0 / 4 617 | Os fragmentos 2–8 de 1788 faltam em RC2. |

C2 apresentou mais 599 frames em W3 após Stop de C1. RC1 não apresentou
tráfego de vídeo em W3. Após o último Stop, as três capturas ficaram sem
datagramas de vídeo desde o marcador observado até aos cutoffs, com pelo
menos 17 s de cobertura. Os resultados de Stop e continuidade visual
são parciais. A igualdade por chave e a continuidade de sequências
reprovaram V-025-B nesta repetição.
[Manifesto e contadores](../../../scenario-1/runs/imp025-technical-04/manifest.json) ·
[Análise completa](../../../scenario-1/runs/imp025-technical-04/analysis.json) ·
[Diferenças e tempos de Stop](normal-04-summary.json) · [JAR por processo](normal-04-java-argv.log)

O reaparecimento da sequência ausente no JAR aprovado sem JFR preserva o
negativo. A gravação separada, onde 601 passou, deixa a causa por
estabelecer. As faltas nos ramos não foram atribuídas à cache de S.
A primeira recusa de Play permanece por explicar. O ensaio novo registou
um Play aceite por cliente e não usou instrumentação em Play.

As duas sessões foram removidas e os processos de aplicação, captura e
GUI terminaram. O contentor voltou ao estado `exited`. Os negativos
anteriores e os resultados novos ficam separados. `metrics.csv` conserva
só o cabeçalho. Implement, G-CORE e Test permanecem pendentes. O manual
pessoal precede a aprovação de Test. Revisão Denji e integração precedem
o fecho.
[Sessões finais](final-core-sessions.json) · [Processos após fecho](final-core-processes.json)
