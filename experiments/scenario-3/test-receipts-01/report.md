# V-027 — Receção dos logs no coletor

Luis autorizou acrescentar os carimbos de receção apenas ao auxiliar.
O V-027 usa o mesmo JAR, as mesmas janelas, prazos e oráculos. As
recolhas deste diretório são diagnósticas e ficam separadas dos
veredictos históricos.

## Ficheiro e relógios

`run/log-receipts.jsonl` regista `utc_ns`, `mono_ns`, `node` e
`line`. O par de relógios é lido assim que o leitor do subprocesso
recebe uma linha completa, antes de a escrever no log. `line` conserva
o texto original, incluindo espaços e terminador. A ordem no
ficheiro depende da escrita pelos leitores. A análise usa o
monotónico para ordenar a receção no coletor e o UTC para cruzar com
os PCAPs no mesmo domínio de relógio. Os IDs de pedido ligam o
`ACTIVATE` ou a renovação observados num relay ao `ACTIVATE_ACK`
observado no cliente. Cada ponta regista o seu ID local de sessão.

A publicação do log pela JVM, o escoamento do pipe e o agendamento
do leitor podem atrasar a observação. O cruzamento dá instantes de
captura de datagramas e de leitura de linhas. A ordem interna dos
eventos no processo exige outra evidência.

## C3.1 — Cinco clientes e quatro conteúdos

A recolha nova manteve **FAIL**: o baseline não ficou provado em
nenhum dos cinco clientes. Na janela de 60 s observaram-se cinco
episódios de perda de autoridade: C1/A aos **21,023 s** e
**29,030 s**, C3/B aos **27,033 s** e C5/D aos **24,033 s** e
**36,045 s**. Em todos, a amostra passou a `CATALOG_UNAVAILABLE`
com época `NONE` e revisão de grant `NONE`.

Os PCAPs continuaram a mostrar frames completos do mesmo conteúdo
entregues ao cliente pelos dois relays durante cada intervalo — no
primeiro episódio de C1, 10 por R2 e 7 por R3; no de C3, 11 por R2
e 7 por R3 — e as sessões `Neighbor` com R2 e R3 mantiveram-se.
A retoma coincidiu com um novo `ACTIVATE_ACK` com pedido
correspondente no relay, entre **1,2 s** e **3,0 s** depois da
amostra inválida. Linhas de `STREAM_WITHDRAW` e `STREAM_ANNOUNCE`
de R2 e R3 foram lidas à volta das perdas. Os carimbos são tempos
de leitura do coletor: a transição interna que revogou o grant e a
ordem entre a retirada lida e a revogação continuam ambíguas. O
defeito reproduz-se no mesmo domínio do histórico da série revista,
mas atingiu clientes diferentes nesta recolha.

## C3.2 — Cópias e ACKs observados

A nova janela de cinco clientes repetiu a distribuição por ambos os
ramos. Por cliente, foram observadas **432/576/563/385/297 chaves
duplicadas** em C1–C5. As **2 253 chaves por cliente** tinham uma só
cópia no tronco e percurso compatível por conteúdo e instantes de
captura até às duas chegadas. As 436 chaves históricas de C3 continuam
no seu registo original.

A primeira cópia duplicada de C3 foi captada a **14,238 s** do início
da janela. O coletor tinha observado no cliente o ACK de R3, revisão
13, cerca de **80,6 ms** antes, e o ACK de R2, revisão 7, cerca de
**78,9 ms** antes. Os ACKs têm pedidos correspondentes nos respetivos
relays e identificam duas sessões do cliente. Para o mesmo pedido R2
`54df758f-5a1c-4d46-8d73-9192a48ddf76`, o coletor leu o ACK no
cliente cerca de **4,6 ms antes** de ler o `ACTIVATE` no relay.
Este caso demonstra a diferença entre a ordem de leitura dos logs
e a ordem do protocolo. Os dados localizam as duas entregas e os
pedidos envolvidos. A transição responsável por manter os dois
envios continua por estabelecer.

## C3.4 — Paragem de S1 e perda transitória em C4

A recolha nova manteve **FAIL**. Após o fecho físico de S1, C1/A e
C2/A ficaram sem autoridade cerca de **3,004 s** e **3,006 s** depois,
e C3/B a **4,009 s**. O PCAP não contém frames completos de A/B
nos respetivos intervalos sem autoridade. D manteve autoridade.

C4/C perdeu autoridade aos **38,052 s**, com
`CONTEXT_REVOKED` em quatro amostras. Entre a última amostra válida
e a retoma, S2 entregou **10 frames completos no tronco**, com tráfego
de C captado nas duas alternativas à entrada de C4. Os ACKs das
revisões 27 e 28 de R2 foram lidos aproximadamente **729 ms** e
**727 ms antes** da primeira linha inválida. A retirada da geração 57
por R3 foi lida **295 ms depois** dessa linha. O ACK seguinte de R3,
revisão 28, foi lido **3,260 s depois** e tem o pedido correspondente
no relay. A ausência de uma perda da sessão S2 e a presença de frames
de C distinguem este episódio da perda de origem em A/B. Os tempos
de leitura ainda deixam ambígua a transição interna que revogou o
grant e a ordem de aplicação da retirada.

