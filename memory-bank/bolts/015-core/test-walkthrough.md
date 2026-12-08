---
stage: test
bolt: "015-core"
implementation: "IMP-026"
status: approved
created: "2026-12-08T10:42:08Z"
updated: "2026-12-08T16:27:39Z"
---
# IMP-026 — Test de V-026-A

Luis aprovou Test e G-CORE e dispensou a repetição manual completa. A
tentativa pessoal de A1 confirmou o canvas e fechou a sessão após
interrupção no baseline. O seu `INCONCLUSIVE` fica preservado, assim como
os negativos técnicos. Luis confirmou também o parecer favorável de Waheed.
[Aprovações e arquivo](../../../experiments/construction/015-core/test-approval-01/README.md)

Luis aprovou Implement, incluindo D22, e autorizou o Test em CORE real. A série decorreu das 10:42 às 11:30 UTC de 8 de dezembro de 2026, com 18 tentativas de A1–A6 e três de D22 em sessões novas. Todas usaram o JAR normal aprovado com SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`. **A1–A6 somaram 5 PASS, 5 FAIL e 8 INCONCLUSIVE. D22 passou 3/3. Test continua pendente.** [Implement aprovado](implementation-walkthrough.md) · [Matriz e evidência](../../../experiments/construction/015-core/test-01/matrix.json)

### Série original

| Caso | Ronda 1 | Ronda 2 | Ronda 3 |
| --- | --- | --- | --- |
| A1 | PASS | PASS | INCONCLUSIVE |
| A2 | INCONCLUSIVE | INCONCLUSIVE | INCONCLUSIVE |
| A3 | PASS | FAIL | INCONCLUSIVE |
| A4 | PASS | INCONCLUSIVE | INCONCLUSIVE |
| A5 | FAIL | FAIL | INCONCLUSIVE |
| A6 | FAIL | FAIL | PASS |
| D22 | PASS | PASS | PASS |

### Matriz consolidada

A revisão atual agrega 41 sessões arquivadas. As três sessões do oráculo
revisto de A5 usaram o JAR aprovado e tiveram fecho confirmado. V-026-A
está tecnicamente consolidado. Os resultados negativos e inconclusivos
permanecem na matriz. [Matriz atual](../../../experiments/construction/015-core/test-a5-oracle-01/matrix.json) · [Fecho](../../../experiments/construction/015-core/test-a5-oracle-01/staging-cleanup.json) · [Matriz de 38 sessões](../../../experiments/construction/015-core/test-a5-profile-01/matrix.json)

| Caso | PASS / meta | FAIL | INCONCLUSIVE | Evidência nova |
| --- | --- | --- | --- | --- |
| A1 | 3/3 | 0 | 1 | Aceite por Luis. |
| A2 | 3/3 | 0 | 5 | Aceite por Luis. |
| A3 | 3/3 | 1 | 2 | Aceite por Luis. |
| A4 | 3/3 | 0 | 2 | Aceite por Luis. |
| A5 | 3/3 | 6 | 1 | As três execuções do oráculo revisto classificaram reconvergência IP seguida de reconexão R1↔R2. |
| A6 | 3/3 | 2 | 0 | Aceite por Luis. |
| D22 | 3/3 | 0 | 0 | Aprovação técnica confirmada. |

A2 inclui a repetição de R2 aceite por Luis como 1/3 e as duas novas
repetições de R3. Nas novas provas, o filtro encontrou o socket único
alvo e o tuplo de R2 ficou intacto após o corte. A sessão de R2 manteve
o mesmo `connectionId` nas 30 amostras e R3 regressou com um novo
`connectionId` após o restauro. Os limites
superiores da retoma foram 1 134,23 e 1 134,16 ms. A2-a02 ficou
inconclusivo antes do corte, com 26 frames completos de cada relay na
janela. [A2-a01](../../../experiments/construction/015-core/test-follow-up-01/A2-a01/run/analysis.json) · [A2-a02](../../../experiments/construction/015-core/test-follow-up-01/A2-a02/run/manifest.json) · [A2-a03](../../../experiments/construction/015-core/test-follow-up-01/A2-a03/run/analysis.json)

Luis aceitou A1, A2 e D22 como 3/3 e, após as novas repetições,
aceitou também A3, A4 e A6. Aprovou a seleção do perfil A5 com um único
relay de vídeo para C1 e redundância IP. As três repetições usam o oráculo
e os prazos atuais. [Perfil A5](../../../experiments/construction/015-core/test-completion-01/a5-profile-proposal.md)

#### As três repetições de A5 com um relay de vídeo

Cada corte confirmou os novos próximos saltos IP por R3 nos dois
sentidos. C1 e R2 preservaram as sessões e o tuplo TCP durante a falha
e o restauro. C1 recebeu um frame novo de R2 na mesma época depois da
observação dos dois novos percursos. As sessões R1↔R2 registaram Down
e reconectaram com outro tuplo. O primeiro avanço de `presented`
amostrado pelo oráculo antecedeu a observação da rota revista em cada
repetição. Os três veredictos ficaram `FAIL`. [Resultados por repetição](../../../experiments/construction/015-core/test-a5-profile-01/report.md)

Luis aprovou a revisão do oráculo antes de repetir A5. Os controlos
offline demonstraram as duas classificações e a recusa de prova
insuficiente. Em CORE, cada execução registou as rotas do novo tuplo,
o handshake capturado nos dois lados de R3, os eventos das sessões e
os fragmentos do frame até C1. As três passaram como
`IP_CHANGE_AND_RECONFIRMED_OVERLAY`. O primeiro avanço de `presented`
continua registado à parte. Os três `FAIL` do perfil sob o oráculo
anterior permanecem na matriz. [Contrato](../../../experiments/construction/015-core/test-a5-oracle-proposal-01/proposal.md) · [Prova do oráculo revisto](../../../experiments/construction/015-core/test-a5-oracle-01/report.md)

#### Últimas repetições de A3, A4 e A6

- **A3.** A primeira tentativa parou antes do corte, com as duas sessões `ACTIVE` e C1 sem autoridade (`CATALOG_UNAVAILABLE`). A segunda passou. Os logs dos `NeighborDown` chegaram aos 3 405,73 ms (R2) e 3 425,96 ms (R3). A primeira amostra sem autoridade e sem vizinhos ativos chegou aos 4 004,27 ms. C1 ficou com `presented=721` nesse estado e C2 registou mais 292 apresentações na janela. [Inconclusivo](../../../experiments/construction/015-core/test-completion-01/A3-a01/run/manifest.json) · [PASS](../../../experiments/construction/015-core/test-completion-01/A3-a02/run/analysis.json)
- **A4.** Apenas R3 entregou frames completos nos 3 s prévios (25). O bloqueio descartou 4 930 datagramas. C1 recebeu zero datagramas e manteve a mesma sessão TCP com RTT fresco nas 60 amostras. C2 registou mais 582 apresentações. [PASS](../../../experiments/construction/015-core/test-completion-01/A4-a01/run/analysis.json)
- **A6.** A referência com autoridade de C2 tinha `presented=698` antes do Stop. Na primeira amostra após o Stop com a mesma stream, época e consumidor, o contador passou a 699. C2 apresentou mais 281 frames na janela e C1 recebeu zero datagramas. [PASS](../../../experiments/construction/015-core/test-completion-01/A6-a01/run/analysis.json)

## D22 em CORE real

Luis aprovou tecnicamente D22 nas três repetições desta série. Esta aprovação fica registada com a prova do subensaio. O manual completo de V-026-A fica para depois da nova evidência técnica.

As três repetições registaram uma resposta positiva ao único Play, saída normal de BOOT, a morte intencional de cada relay com saída 137 e aprendizagem nos dois extremos antes da segunda morte. As colunas de aprendizagem medem `NeighborDown` até `DiscoveryAccepted` no relógio da própria JVM. Os intervalos de reparação e retoma medem a observação desde a segunda morte. A reparação tem `NeighborUp` nos dois extremos e o mesmo tuplo TCP visto em sentidos inversos. A retoma tem um frame OTT completo recebido diretamente de S e avanço de `frames` e `presented` com a stream, a época e o consumidor originais.

| Repetição | Primeira perda / sobrevivente | Aprendizagem em S / C1 | Ligação TCP direta | Retoma sem novo Play |
| --- | --- | --- | --- | --- |
| [D22-r01](../../../experiments/construction/015-core/test-01/D22-r01/run/manifest.json) | R2 / R3 | 77,95 / 19,00 ms | 0,058–1,110 s | 1,058–2,096 s |
| [D22-r02](../../../experiments/construction/015-core/test-01/D22-r02/run/manifest.json) | R3 / R2 | 28,97 / 44,53 ms | 0,085–1,127 s | 2,087–3,159 s |
| [D22-r03](../../../experiments/construction/015-core/test-01/D22-r03/run/manifest.json) | R2 / R3 | 18,72 / 21,77 ms | 0,036–1,073 s | 1,036–2,075 s |

## Execução e limites

O auxiliar percorreu A1–A6 e D22 em cada ronda. As oito tentativas inconclusivas pararam antes de aplicar a falha. As 21 sessões foram removidas, sem processos próprios residuais, e os 21 arquivos passaram a verificação de SHA-256. Os relatórios de cleanup de cada coletor ficaram sem ocorrências. Cada tentativa conserva manifesto, eventos, contadores, logs, capturas e parecer. As janelas, prazos, oráculos, topologia e código Java aprovados serviram a série inteira. [Auxiliar da série](../../../experiments/construction/015-core/test-01/run-series.py) · [Registo de fecho por repetição](../../../experiments/construction/015-core/test-01/series-progress.json)

## Nova evidência em A2 e cronologia de A5

Luis autorizou corrigir a leitura de `ss` em A2 e melhorar a cronologia de A5. A correção de A2 passou os controlos com as duas saídas reais de `ss`. O primeiro ensaio revisto parou antes do corte numa precondição. O segundo passou com o corte efetivamente aplicado, o socket alternativo intacto, a mesma sessão alternativa nas 30 amostras e uma nova sessão do relay cortado após reposição. Ambos fecharam com confirmação. O caso A5 passou a registar intervalos de observação IP e overlay, validados em ambiente controlado. A matriz original mantém os seus resultados. [Prova A2 e proposta por caso](../../../experiments/construction/015-core/test-a2-01/follow-up.md)

Luis aceitou a repetição revista de A2 como 1/3 e autorizou nova recolha
em CORE antes do manual. A1 e A4 guardam o `connectionId` e a janela de
tráfego usada para autorizar o corte. A3 regista a perda de autoridade e
cada `NeighborDown` da sessão original separadamente. A6 guarda a
referência de C2 e só aplica Stop se puder compará-la com o vídeo após o
evento. A5 usa as observações temporais já implementadas. [Auxiliar da nova série](../../../experiments/construction/015-core/test-follow-up-01/run-followup.py)

A5-a01 validou a nova recolha em CORE. Após o corte para R3, a primeira
rota modificada foi observada entre 1 000,34 e 1 004,38 ms de R1 para R3
e entre 1 004,42 e 1 008,25 ms no sentido inverso. A sessão de R3 manteve-se
nas 30 amostras. A apresentação avançou numa amostra aos 5,34 ms, anterior
ao primeiro frame completo pós-corte (R3, 179,65 ms). Depois também chegaram
frames de R2. A cronologia distingue esses marcos e o oráculo conserva
`FAIL` porque a atribuição exclusiva à reconvergência IP não foi demonstrada.
[Eventos](../../../experiments/construction/015-core/test-follow-up-01/A5-a01/run/events.json) · [Análise](../../../experiments/construction/015-core/test-follow-up-01/A5-a01/run/analysis.json)

A1-a01 identificou 23 frames completos apenas de R3 nos 3 s da janela
e guardou o `connectionId` ativo. A JVM de R3 saiu com 137, C1 recebeu
289 frames completos via R2 na janela de falha e retomou a apresentação
com a mesma identidade. R3 regressou numa nova sessão. A1 tem agora três
resultados técnicos positivos e um inconclusivo preservado.
[A1-a01](../../../experiments/construction/015-core/test-follow-up-01/A1-a01/run/analysis.json)

A3-a01 registou a chegada aos logs do `NeighborDown` da sessão original
de R2 aos 3 440,01 ms e de R3 aos 3 443,01 ms após o corte. A primeira
amostra sem autoridade e sem vizinhos ativos chegou aos 4 005,87 ms.
São instantes de observação distintos. A apresentação de C1 ficou fixa
em 712 após entrar em `UNAVAILABLE` e C2 registou mais 292 apresentações
na janela. A3-a01 passou o mesmo oráculo que marcou A3-r02 `FAIL`.
[A3-a01](../../../experiments/construction/015-core/test-follow-up-01/A3-a01/run/analysis.json)

A4-a01 autorizou o bloqueio com 25 frames completos apenas de R3 na
janela de 3 s e a sessão ativa de R3 identificada. A regra descartou
4 939 datagramas. Na janela medida, C1 recebeu zero datagramas e o seu
contador de apresentação ficou fixo entre a primeira e a última amostra.
A sessão TCP e o RTT fresco permaneceram nas 60 amostras e C2 apresentou
mais 592 frames. [A4-a01](../../../experiments/construction/015-core/test-follow-up-01/A4-a01/run/analysis.json)

A6-a01 comprovou C2 em `PLAYING`, com autoridade e `presented=703`
antes do Stop de C1. A primeira amostra comparável depois do Stop tinha
`presented=713` e a mesma stream, época e consumidor. C2 registou mais
290 apresentações, sem amostras `UNAVAILABLE` na janela, e C1 recebeu
zero UDP. O coletor terminou com `PASS` e fecho normal das JVMs. O processo
externo de arquivo deixou de estar ativo antes de guardar o resultado.
Na continuação, o arquivo do volume passou a verificação de hashes e a
consulta externa confirmou ausência da sessão e dos processos do ensaio.
[A6-a01](../../../experiments/construction/015-core/test-follow-up-01/A6-a01/run/analysis.json) · [Fecho observado na continuação](../../../experiments/construction/015-core/test-follow-up-01/A6-a01/close-observed.json)

## Negativos da série original

Em A2-r01 e A5-r03, o vídeo progrediu durante a janela inicial. Na amostra seguinte ao `TRACE_ERROR NO_ROUTE`, C1 tinha as mesmas duas sessões TCP `ACTIVE` e estava em `UNAVAILABLE` com `authorityValid=false` e `clientDetail=CATALOG_UNAVAILABLE`. O coletor interrompeu ambos os casos antes do corte. O diagnóstico da aplicação identifica o estado observado nesse instante. A causa da perda de autoridade fica por determinar. [Log C1 de A2-r01](../../../experiments/construction/015-core/test-01/A2-r01/run/logs/C1.log) · [Log C1 de A5-r03](../../../experiments/construction/015-core/test-01/A5-r03/run/logs/C1.log)

A2-r02 e A2-r03 chegaram ao localizador do socket de corte. O `ss` registou o socket da JVM de C1 até R3 (porto `5600`) na primeira e até R2 (porto `5200`) na segunda. Os endereços IPv4 mapeados aparecem como `[::ffff:10.0.5.1]:5600`. A expressão regular do auxiliar devolve zero endpoints para estas linhas porque espera `IPv4:porto` sem `]`. O corte ficou por aplicar. Uma revisão do auxiliar pode normalizar IPv4 mapeado para comparar os endpoints, mantendo a exigência de PID, endereços, portos e correspondência única. A prova de uma correção deve também conferir o filtro que elimina o socket exato e a preservação da outra sessão. [ss de A2-r02](../../../experiments/construction/015-core/test-01/A2-r02/run/preflight/0031-C1-ss.log) · [ss de A2-r03](../../../experiments/construction/015-core/test-01/A2-r03/run/preflight/0031-C1-ss.log)

A3-r02 atingiu `UNAVAILABLE` cerca de 1 s após o corte. Nas primeiras três amostras nesse estado ainda constavam os dois vizinhos ativos em C1. A partir de cerca de 4 s, C1 ficou sem vizinhos e com o contador `presented` fixo em 723 até ao fim da janela. C2 registou mais 274 apresentações. O oráculo devolveu `FAIL` porque exige ausência de vizinhos em todas as amostras `UNAVAILABLE`. [A3-r02](../../../experiments/construction/015-core/test-01/A3-r02/run/analysis.json) · [Contadores](../../../experiments/construction/015-core/test-01/A3-r02/run/counter-snapshots.json)

A4-r02, A1-r03, A3-r03 e A4-r03 tiveram frames completos de R2 e R3 nos 3 s anteriores ao corte previsto. O coletor interrompeu cada caso antes de aplicar a falha porque não conseguiu identificar um único relay de entrega na janela aprovada. [A4-r02](../../../experiments/construction/015-core/test-01/A4-r02/run/manifest.json) · [A1-r03](../../../experiments/construction/015-core/test-01/A1-r03/run/manifest.json) · [A3-r03](../../../experiments/construction/015-core/test-01/A3-r03/run/manifest.json) · [A4-r03](../../../experiments/construction/015-core/test-01/A4-r03/run/manifest.json)

A5-r01 e A5-r02 mudaram o percurso IP e mantiveram a sessão com o relay afetado nas amostras de C1. Nas duas janelas entraram frames completos de R3 e R2 e C1 continuou a apresentar vídeo. O primeiro avanço de `presented` antecedeu a primeira amostra da rota IP revista. A cronologia e os dois relays de entrada deixaram a classificação por demonstrar e o oráculo devolveu `FAIL` nos dois casos. [A5-r01](../../../experiments/construction/015-core/test-01/A5-r01/run/analysis.json) · [A5-r02](../../../experiments/construction/015-core/test-01/A5-r02/run/analysis.json)

A6-r01 confirmou Stop em C1 e zero datagramas no seu PCAP durante a janela. A referência imediatamente anterior ao Stop já mostrava C2 em `UNAVAILABLE`, sem época confirmada. C2 registou mais 282 apresentações, recuperou a época e preservou o consumidor. O oráculo devolveu `FAIL` porque a prova exigia comparar a progressão com a autoridade anterior ao Stop. [A6-r01](../../../experiments/construction/015-core/test-01/A6-r01/run/analysis.json) · [Contadores](../../../experiments/construction/015-core/test-01/A6-r01/run/counter-snapshots.json)

A6-r02 confirmou Stop, zero UDP em C1 e mais 290 apresentações em C2 na janela de corte com a mesma identidade. A primeira amostra da janela inicial de C2 tinha `CONTEXT_REVOKED`, `authorityValid=false` e `epoch=NONE`. O oráculo devolveu `FAIL` porque a comparação da progressão inicial exige a época da primeira amostra. A continuidade observada após Stop fica como prova parcial. [A6-r02](../../../experiments/construction/015-core/test-01/A6-r02/run/analysis.json) · [Contadores](../../../experiments/construction/015-core/test-01/A6-r02/run/counter-snapshots.json)

A6-r03 passou o oráculo de Stop e progressão com a mesma identidade em C2. C1 recebeu zero datagramas na janela e C2 apresentou mais 256 frames. C2 registou `UNAVAILABLE` em quatro das 30 amostras dessa janela. O resultado prova progressão com a mesma identidade e deixa visíveis essas interrupções de autoridade. [A6-r03](../../../experiments/construction/015-core/test-01/A6-r03/run/analysis.json) · [Contadores](../../../experiments/construction/015-core/test-01/A6-r03/run/counter-snapshots.json)

## Repetição pessoal

O roteiro pessoal identifica os oráculos de vídeo, controlo e fecho em cada condição. Em D22, distingue aprendizagem, reparação TCP e retoma do vídeo. Luis fará o manual antes de aprovar Test. G-CORE, revisão de Waheed e integração continuam pendentes para fecho. [Manual de Luis](../../../experiments/construction/015-core/test-01/manual.md)

## Verificações complementares

`mvn -B -Dstyle.color=never clean verify` com JDK 21.0.13.1 passou 1 740 testes, sem falhas, erros ou omissões, numa cópia isolada das fontes e do POM. Os hashes conferiram com a árvore de trabalho. O artefacto aprovado continuou a ser o único JAR da série CORE. Passaram ainda 16 controlos de A1–A6 e 13 de D22 em execução offline. Os negativos históricos foram preservados. [Maven](../../../experiments/construction/015-core/test-01/regression/maven.log) · [Hashes das fontes e POM](../../../experiments/construction/015-core/test-01/regression/sources.sha256) · [Offline A1–A6](../../../experiments/construction/015-core/test-01/offline-a1-a6.log) · [Offline D22](../../../experiments/construction/015-core/test-01/offline-d22.log)

Foram removidas as 21 cópias de staging da série depois de confirmar a paragem do contentor e verificar os hashes dos originais e dos arquivos. Os logs da janela CORE foram guardados no diretório de evidência de cada sessão. [Registo da remoção](../../../experiments/construction/015-core/test-01/staging-cleanup.json)
