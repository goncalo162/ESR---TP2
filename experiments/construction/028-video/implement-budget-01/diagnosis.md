# I24 / Q-C-58 — fronteira de orçamento zero

Implement pendente; correção solicitada dentro do âmbito existente. Apenas
ClientRuntime.java, OttApplication.java e ClientRuntimeTest.java mudaram nesta
iteração. Não se alterou StreamingClient, o seu contrato de orçamento positivo,
nem a exceção exclusiva Q-C-59 em StreamingServer.

## Negativo preservado

[Ensaio original](negative-01.log), [fontes/XML e resultado](negative-01/result.json):
6 testes, 5 falhas, 0 erros/skips. Os dois casos de consulta zero e o caso de
orçamento consumido no join lançam IllegalArgumentException: Positive budget
required, na chamada de ClientRuntime ao presenter. Nos dois casos de falha do
cliente, RuntimeException/Error saem da espera da App antes de sinalizar os
outros recursos. O controlo de timeout sem exceção passa. As fontes anteriores
à instrumentação e o walkthrough original estão em original-inputs.

A causa fica localizada no adaptador: calculava o saldo zero e passava-o a
StreamingClient.awaitTermination, que exige estritamente um valor positivo.
A App também dependia do retorno normal dessa espera para sinalizar overlay e
vídeo. Este diagnóstico não estabelece a causa do negativo histórico R17.

## Correção

ClientRuntime só invoca a espera do presenter com saldo positivo do mesmo
prazo. Com zero consulta o estado: coordenador fisicamente terminado,
shutdownComplete do presenter (inclui o seu worker real), slots/fila vazios e
assembler sem contexto/montagens/reservas. Nem cancelamento nem o marcador
workerTerminated isolado bastam. Não se chama join(0), não há espera com zero,
clamp para um nanossegundo ou novo orçamento.

A porta de espera controlável do teste substitui apenas o join e o relógio de
espera; não inventa o estado físico da Thread. Um latch mantém o coordenador
real vivo; consumir 50 ns no relógio controlado deixa o saldo exatamente zero.
A retirada da intenção continua dependente do owner e do recibo confirmado.

A App ancora o orçamento no primeiro pedido de shutdown, limita cada espera
pelo menor prazo entre esse orçamento e o pedido do chamador, e usa a API
ShutdownBudget já existente. O helper efetivamente usado pela App captura
falhas RuntimeException/Error e tenta a paragem de overlay e vídeo
independentemente, em finally, mesmo quando o cliente falha/esgota o tempo.
Cada espera seguinte usa apenas o saldo do mesmo orçamento. A primeira falha
fica estável, com uma secundária distinta num canal limitado; não se altera o
Throwable original, nem se provoca autosupressão. A conclusão exige o retorno
de prova física de cada recurso; uma exceção na espera conserva resultado false.

## Oráculos novos

- Zero com recursos reais pendentes: false, sem join e sem exceção/falha nova.
- Zero após a retirada confirmada e os dois workers terminarem: true.
- Prazo positivo de 50 ns consumido na espera do coordenador: false, sem orçamento
  adicional para o presenter e sem fabricar retirada.
- Timeout do cliente: sinalização/consulta de overlay e vídeo recebem zero.
- Falha primária já publicada + exceção na espera + Error no cleanup de overlay:
  vídeo ainda sinalizado, primária preservada e secundária verificável.
- Error na espera do cliente + RuntimeException no cleanup: mesma preservação.
- Duas chamadas com o orçamento original: 45 ns na primeira entrada do cliente,
  zero na segunda; sem reiniciar prazo ou deixar de sinalizar os recursos.

[Patch aplicado](resolution.patch), [primeiros seis oráculos verdes](focused-01/result.json)
e [testes pertinentes](pertinent-01/result.json): 92/0/0/0 em seis classes,
incluindo TCP/UDP real, retirada/partilha/recuperação e cleanup de fontes.
A [regressão completa atual](regression-01/result.json) fixa as fontes, XML e JAR.
As evidências anteriores permanecem separadas e não são substituídas.

I23/G-GUI humano, TASK-020/LOCAL-01, aprovação de Implement/Test, revisão final
Waheed e integração continuam pendentes. Sem fecho, commits, push ou outro IMP.

## Nova falha independente na regressão

O clean verify completo executou 1716 testes: **1 falha,0 erros/skips,33XML**.
Os sete oráculos novos de I24 passaram, assim como os 19 anteriores da mesma
classe. O teste histórico StreamForwarderTest, linha119, observou sent=0 onde
esperava1, depois de aguardar senderCount. Nenhum JAR novo foi produzido:
a execução parou em test, antes de package. O artefacto anterior é preservado
e não representa as fontes corrigidas.

[Diagnóstico controlado](forwarder-diagnostic-01/result.json) executado uma vez,
sem alterar produção nem o teste histórico: bloqueia o retorno do callback
após incrementar senderCount. Confirma senderCount=1,accepted=1,sent=0; após
libertar o callback, sent=1 e failure vazio. O código de produção incrementa
sent apenas depois de sender.send retornar true. O teste pode sair do loop
antes desse commit. Não existe trace do escalonamento da falha original;
a janela fica demonstrada, sem alegar essa observação adicional inexistente.

[Proposta exclusiva](forwarder-proposal/resolution.patch), git apply --check=0:
a condição espera também metrics.sent, preservando todas as asserções,50×10ms
e o timeout de15s. StreamForwarderTest.java está fora dos nove caminhos do ADD;
o patch não foi aplicado e requer autorização. Não houve repetição da suite
apenas para obter verde, nem correção adicional em produção. A regressão atual
permanece vermelha. A matriz atual reflete a falha histórica de I09.
