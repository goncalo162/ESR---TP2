# V-027 — Correlação dos PCAPs, sessões e autoridade

Foram analisadas as capturas e os logs originais de C3.2 R1, das três
repetições de C3.1 e de C3.4 R1. As chaves UDP são
`(UUID, época, sequência, fragmento)`. A associação a cada enlace usa os
quatro campos do tuplo UDP e o conteúdo integral do datagrama. Os eventos
de controlo dentro de cada JVM foram associados a intervalos entre duas
linhas `VIDEO` alinhadas com a timeline. A ordem do log local permite
situar os eventos nesse intervalo. Os logs dos eventos de controlo não
têm carimbo individual, pelo que a comparação entre JVMs usa o
`requestId` para ligar pedido e resposta, sem inferir a hora de execução
de cada transição interna.

## C3.2 — Caminho das 436 chaves duplicadas

Todas as 436 chaves de A tiveram uma cópia em S1→R1, uma em R1→R2,
uma em R1→R3 e duas à entrada de C3, uma de cada relay. Para todas
conferem a ordem dos pontos de captura e os bytes do datagrama. A
ramificação começa à saída de R1. A duplicação para o mesmo destinatário
é observada em R2→C3 e R3→C3. O tronco de S1 manteve uma cópia por chave.

As chaves cobrem as sequências **1338–1377**, entre **38,376 e 42,295 s**
da janela com cinco clientes. O CSV conserva, por chave, os cinco
instantes de captura, as duas amostras de vídeo que os delimitam, as
revisões locais de grant e as linhas de ACK ou erro nesse intervalo.
[436 chaves](data/C3.2-duplicates.csv) · [Controlo correlacionado](data/C3.2-control.json)

No log de C3, as sessões de R2 `a897256b-3268-4910-9b03-91aebf111ea1`
e R3 `591730ab-7630-4e7a-9890-f8ea24f6da0e` ficaram ativas durante a
sobreposição. As linhas **2637–2638** registam, na mesma época, o ACK
de renovação **R3 rev. 6**, com 4 030 ms concedidos, e o ACK de ativação
**R2 rev. 17**, com 4 007 ms concedidos. Os dois ACKs correspondem a
pedidos observados nos respetivos relays. O grant local passa de 4 a 5
no intervalo que contém o início da duplicação. Também se observam ACKs
de R2 nas revisões 18, 19 e 20 durante a sobreposição.

Os ACKs e a passagem de tráfego identificam sobreposição durante a
reconfirmação de R2. C3 não publicou um evento `ROUTE_SWITCH` para A.
Nos logs de R3 não aparece um `DEACTIVATE` da subscrição de A de C3.
O fim da duplicação está próximo do prazo concedido na última renovação
de R3, mas a evidência não contém a transição de remoção do ramo que
permita provar expiração nem explicar por que a poda não foi observada.

## Perdas de autoridade

O ficheiro por episódio guarda as amostras anterior, inválidas e de
retoma, as sessões, os anúncios e retiradas do UUID selecionado, os ACKs
ligados aos pedidos nos relays e os frames completos por enlace.
Foram identificados **18 episódios**. Nas três repetições de C3.1,
os **9 episódios** ocorreram sem `NeighborDown` nos clientes afetados
ou nas sessões do tronco e com frames da origem captados entre as
amostras delimitadoras. Seis tiveram pelo menos uma retirada registada
antes da primeira amostra inválida, dentro desse intervalo. Nos nove
houve uma confirmação observável após a amostra inválida. A autoridade
voltou a ser observada sem mudança de época ou de intenção.

| Ensaio e janela | Perdas observadas, em segundos desde o início da janela |
| --- | --- |
| C3.1 R1, estável | C2/A 35,043 e C3/B 27,037. Ambos passam de ACK observado de R2 a ACK de R3; receberam retiradas de ambos os relays. |
| C3.1 R2, estável | C1/A 35,033 e 47,047; C3/B 33,037; C4/C 32,039; C5/D 33,041. Há retomas com ACK pelo mesmo relay e pelo alternativo. |
| C3.1 R3, estável | C3/B 19,023 e C4/C 10,011. C4 perdeu autoridade enquanto `WAITING_FRAME`; a transição é distinta de uma amostra de espera que ainda conserve autoridade. |
| C3.4 R1, antes do corte | C1/A 51,050; C2/A 27,030; C3/B 51,054; C4/C 11,014 e 42,047. São perdas anteriores à paragem de S1. |
| C3.4 R1, após o corte | C1/A 1,004; C2/A 5,010; C3/B 1,007; C4/C 28,035. C5/D manteve a autoridade nas amostras. |

Em C3.4, **A/B** perderam a origem: S1 terminou com código 137, R1 registou
`NeighborDown(TRANSPORT)` da sessão de S1 na linha **1131**, e os
clientes receberam retiradas de A/B da geração 38 pelos dois relays. As
amostras ficaram sem autoridade até ao fim da janela, com o contador
estabilizado e sem frames completos de A/B nas capturas pós-corte.

A perda em **C** foi transitória e ocorreu com S2 a emitir. À volta da
amostra sem autoridade há nove frames completos de C em S2→R1, dois
recebidos em C4 via R3 e seis via R2. As sessões de C4 com R2 e R3
continuaram ativas. O log local mostra ACK de ativação de R3 **rev. 22**
(linha **1797**), nova publicação da geração **52** por ambos os relays,
`CONTEXT_REVOKED` (linha **1830**), retirada dessa geração por R3
(linha **1831**) e ACK de ativação de R2 **rev. 25** (linha **1833**).
C4 volta a apresentar na mesma época e com a mesma intenção, com o
grant local de 7 para 8. A captura confirma a continuidade da origem
e a entrega pelos dois ramos no intervalo. O registo disponível não
distingue qual transição interna invalidou o contexto e não demonstra
que a paragem de S1 tenha causado essa interrupção em C.
[18 episódios e sessões](data/authority-episodes.json)

## C3.3 — Nova execução com a guarda aprovada

A tentativa histórica manteve-se INCONCLUSIVE. Na nova sessão, a janela
pré-corte de três segundos teve **30 frames completos apenas de R2**, com
autoridade válida em C1. O snapshot mostrou as duas sessões ativas e
caminhos elegíveis `S1–R1–R2–C1` e `S1–R1–R3–C1`, na época observada.
A guarda autorizou o corte de R2. A JVM terminou com código 137.

C1 registou o Down da sessão antiga 5,487 ms após a confirmação do
fecho físico. O ACK de R3, revisão 16, foi registado no log de C1 após
esse Down. O primeiro frame completo pela alternativa foi observado
96,284 ms após o fecho, e o primeiro avanço creditado de `presented`
foi amostrado a 1,923 s. Foram correlacionados **298 frames novos** pelo
caminho alternativo durante os 30 s, com a mesma origem, época e
consumidor. O log de C1 contém um único Play, anterior ao corte.

O oráculo de recuperação passou. O veredicto completo manteve **FAIL**
porque a janela de baseline não cumpriu a condição nos cinco clientes.
A sessão foi removida sem processos residuais, com os hashes da evidência
confirmados.
[Relatório](C3.3-guarded/run/report.json) · [Fecho](C3.3-guarded/integrity.log)

## Proposta separada para a lacuna de observabilidade

Se for preciso identificar a transição que elimina o contexto, a
recolha pode guardar um ficheiro auxiliar com o carimbo UTC e monotónico
de receção de cada evento relevante do log, junto do posto de observação
e da linha original. O primeiro ensaio compararia a janela de duplicação
e a perda de autoridade com ACKs, retiradas e sessões, mantendo os mesmos
oráculos. Caso essa resolução continue insuficiente para distinguir
revogação de grant, expiração ou poda, a instrumentação da aplicação
seria uma proposta separada. A alteração ao auxiliar fica por aprovar.

## Reprodução offline

A análise lê os originais indicados pelos arquivos de V-027 e escreve
os resultados num diretório novo. O coletor de CORE e a aplicação são
independentes deste diagnóstico.

```bash
python3 -B experiments/scenario-3/test-correlation-01/correlate.py \
    --output /tmp/v027-correlation-new
```
