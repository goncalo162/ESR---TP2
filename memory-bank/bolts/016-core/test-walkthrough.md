---
stage: test
bolt: "016-core"
implementation: "IMP-028"
status: complete
created: "2026-12-09T13:49:19Z"
updated: "2026-12-09T14:51:09Z"
---
# IMP-028 — Test de V-027 no CORE

Por autorização explícita de Luis, a etapa Test foi encerrada
administrativamente em 9 de dezembro, sem aprovação dos resultados. A
matriz mantém **3 FAIL e 1 INCONCLUSIVE**; V-027 e G-CORE não estão
aceites, e a revisão humana e o parecer de Fillmore continuam pendentes.
TASK-027 permanece em curso.

Luis aprovou Implement e autorizou as doze repetições técnicas, três por
condição, com o JAR normal de SHA-256
`e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`.
A aceitação de Test e de G-CORE aguarda a revisão da evidência e do
manual pessoal. O fecho administrativo não constitui aprovação; o parecer
de Fillmore e a integração continuam pendentes.

Durante a série, Luis reduziu a execução técnica a **uma repetição por
condição**. Mantêm-se o JAR, as janelas e os oráculos. As repetições já
executadas acima desse número ficam preservadas separadamente.

## Tentativa inicial preservada

A sessão CORE da tentativa inicial de C3.1 abriu 25 equipamentos, passou
as verificações de IP e Swing e fechou com os processos e portos
libertados. O coletor devolveu FAIL em C1. O evento de admissão guardou
`epoch=Optional[…]` nas rotas e `VIDEO` apresentou a mesma UUID sem
o invólucro. O Play foi aceite e houve avanço até 127 frames
apresentados. A comparação textual do auxiliar explica por que o
ensaio parou antes de admitir C2–C5.

O auxiliar passou a extrair a UUID de `Optional[UUID]` e a manter
`Optional.empty` como ausência. O controlo offline cobre os dois
formatos. A correção preserva a comparação de época, os critérios,
as janelas, os prazos e o JAR aprovado. A tentativa anterior fica
fora da série corrigida e conserva o seu veredicto original.
[Negativo](../../../experiments/scenario-3/test-01/C3.1-pre-series-epoch-negative.log) · [Controlo do parser](../../../experiments/scenario-3/test-01/epoch-control.log)

## Matriz técnica de V-027

| Caso | Resultado | Evidência da repetição considerada |
| --- | --- | --- |
| C3.1 — Cinco clientes e quatro conteúdos | **FAIL** | Os cinco clientes apresentaram vídeo. Na janela comum de 60 s, C2 e C3 tiveram amostras `UNAVAILABLE` sem autoridade, e C1 teve uma amostra `WAITING` com autoridade. A condição estável não se verificou. [Relatório](../../../experiments/scenario-3/test-01/runs/C3.1-r1/run/report.json) |
| C3.2 — Partilha no tronco | **FAIL** | O tronco teve uma cópia por chave nas duas janelas (4 787 e 4 676 chaves). Na primeira ficaram 14 chaves por explicar em C1. Na janela de cinco clientes ficaram sete em C3 e sete em C5. Em C3 observaram-se 436 chaves duplicadas, cada uma recebida de R2 e R3. [Relatório](../../../experiments/scenario-3/test-01/runs/C3.2-r1/run/report.json) |
| C3.3 — Morte de um relay | **INCONCLUSIVE** | C1 apresentou vídeo com autoridade e tinha sessões ativas com R2 e R3. A janela pré-corte continha frames completos dos dois relays e o snapshot não confirmou os dois caminhos elegíveis. O auxiliar preservou a guarda e nenhum relay foi parado. [Relatório](../../../experiments/scenario-3/test-01/runs/C3.3-r1/run/report.json) |
| C3.4 — Paragem de S1 | **FAIL** | S1 terminou com código 137. A/B perderam autoridade e os contadores estabilizaram. Após o corte, os dois clientes de S2 receberam frames completos novos e apresentaram vídeo nos três terços da janela. D cumpriu o oráculo. C teve uma amostra `UNAVAILABLE` sem autoridade aos 28,035 s, pelo que a continuidade exigida falhou. Também houve amostras fora da condição aprovada na janela pré-corte. [Relatório](../../../experiments/scenario-3/test-01/runs/C3.4-r1/run/report.json) |

Em C3.4, os frames novos correlacionados pelos três pontos de captura
foram **588 para C** e **599 para D**. Os avanços de apresentação
creditados pelo oráculo nos três terços foram **181/169/190 para C** e
**180/180/190 para D**. Estes avanços são prova de apresentação após o
corte. A perda observada de autoridade em C impede aceitar continuidade.

## Tentativas adicionais e fecho das sessões

- Antes de reduzir a série, duas repetições adicionais de C3.1 terminaram
  com FAIL. A segunda repetição de C3.2 já estava em curso quando Luis
  reduziu a série. Foi interrompida pelo coletor e registada como
  INCONCLUSIVE. [C3.1 R2](../../../experiments/scenario-3/test-01/runs/C3.1-r2/run/report.json) · [C3.1 R3](../../../experiments/scenario-3/test-01/runs/C3.1-r3/run/report.json) · [C3.2 interrompida](../../../experiments/scenario-3/test-01/runs/C3.2-r2/run/report.json)
- As oito sessões abertas, incluindo o negativo inicial do parser,
  ficaram removidas. Os relatórios confirmam o fecho das JVMs e das
  capturas, os portos libertados e zero processos residuais. Os
  manifestos de hashes foram verificados contra os ficheiros originais.
  [Integridade e fecho](../../../experiments/scenario-3/test-01/integrity-and-close.log)
- Os relatórios, as timelines e os manifestos foram copiados por
  tentativa. Os PCAPs, os logs completos e o coletor efetivamente
  usado ficaram nos diretórios originais de `CORE/volume/ott/`,
  identificados em `original-directory.txt`.
  [Diretórios e provas](../../../experiments/scenario-3/test-01/runs)

Resultado da série revista: **3 FAIL e 1 INCONCLUSIVE**. Test foi
encerrado administrativamente, mas V-027 e G-CORE não foram aprovados.
O manual pessoal e o parecer de Fillmore continuam pendentes. A causa
das perdas de autoridade e das lacunas observadas continua por estabelecer.

## Correlação e repetição guardada de C3.3

A correlação das capturas localizou as 436 chaves duplicadas de C3.2
nos envios de R2 e R3 para C3, com uma cópia no tronco. O cruzamento
dos logs e PCAPs de C3.1 e C3.4 ficou registado por episódio. A
indisponibilidade de A/B após a paragem de S1 está separada da revogação
transitória em C, cuja origem S2 continuou a enviar frames.
[Diagnóstico](../../../experiments/scenario-3/test-correlation-01/report.md)

Na repetição adicional de C3.3, a guarda confirmou R2 como parent
efetivo e R3 como alternativa elegível. O corte foi aplicado e o
oráculo de recuperação passou sem novo Play. O caso completo teve
FAIL pelo baseline. O INCONCLUSIVE e os restantes resultados da
matriz inicial foram preservados.
[Nova execução](../../../experiments/scenario-3/test-correlation-01/C3.3-guarded/run/report.json)

## Carimbos do coletor

Luis autorizou apenas a alteração de observabilidade no coletor.
O novo ficheiro conserva UTC, monotónico, o nó e a linha original
dos logs de aplicação. A correlação de pedidos e sessões com os
PCAPs fica separada. Os tempos registam a leitura do coletor.
[Recolha e ponto de retoma](../../../experiments/scenario-3/test-receipts-01/report.md)

A série de carimbos fechou com três recolhas diagnósticas — C3.1,
C3.2 e C3.4 — todas com fecho confirmado, logs originais reproduzidos
e os veredictos da série revista mantidos. C3.3 não foi repetida
com carimbos. Em C3.1, os cinco episódios de `UNAVAILABLE` tiveram
`CATALOG_UNAVAILABLE` com época `NONE` enquanto frames completos
continuavam a chegar dos dois relays; a revogação interna do grant
continua por estabelecer. A proposta de instrumentação Java está
separada e não foi aplicada. V-027, G-CORE e Test permanecem
pendentes de aprovação; Test está encerrado administrativamente.

## Revalidação local — 9 de dezembro

- `python3 -B experiments/scenario-3/test_oracles.py`: 23/23 controlos aprovados.
- `python3 -B experiments/scenario-3/test-receipts-01/test_receipts.py`: 1/1 aprovado.
- `python3 -B experiments/scenario-3/run-core.py --check-config`: terminou com código 0; o loader JDK 21 aceitou os onze perfis e o manifesto/topologia.
- `sha256sum --check evidence.sha256` na repetição C3.1-r1: todos os ficheiros conferidos.
- `artifact-validator.cjs`: todas as validações passaram, sem issues.
- `status-integrity.cjs`: cinco inconsistências permanecem em artefactos não
  relacionados com este fecho; a unidade 006-core ficou alinhada.

Esta revalidação offline não altera nem substitui os resultados da sessão CORE:
V-027 mantém 3 FAIL e 1 INCONCLUSIVE. Nenhuma sessão CORE ou observação manual
foi repetida nesta verificação. O fecho administrativo da etapa Test não altera
os veredictos nem aprova V-027 ou G-CORE.
