---
status: approved
bolt: 014-core
implementation: IMP-024
stage: test
updated: "2026-12-03T17:17:54Z"
---
# Test do 014-core em CORE real

Implement foi aprovado e a etapa Test foi aberta. A sessão CORE 1 usa o
`cenario1.xml` aprovado, quatro nós de rede e cinco JVMs. BOOT partilha o
namespace de S; as ligações overlay observadas foram S–R, R–C1 e R–C2.
O JAR executado tem SHA-256
`67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`.
As 13 entradas do manifesto conferiram no host e nos quatro nós.
[Identidade do cenário](../../../experiments/scenario-1/config/manifest.json) ·
[Montagem](../../../experiments/construction/014-core/test-01/staging.json) ·
[Sessão](../../../experiments/construction/014-core/test-01/core-session.json)

| Validação | Observação no ensaio automático | Confirmação pessoal |
| --- | --- | --- |
| V-025-A | Interfaces, rotas IPv4, MTU e portos conferidos. Cinco processos READY, cinco saídas com `java_exit=0 awk_exit=0` e portos TCP/UDP da aplicação livres depois de `quit`. | Luis confirmou resultado positivo. Os cinco terminais registaram saída Java/awk zero. |
| G-CORE | Sessão real iniciada e canvas visível. R tinha S, C1 e C2 `ACTIVE`. A escuta UDP de R era `10.0.0.1:5301`, um endereço do nó. | Luis confirmou resultado positivo. `neighbors` do relay registou os três vizinhos `ACTIVE`. |
| G-GUI | Duas janelas X11. Após Play de A, C1 passou de 2 para 6 frames apresentados e C2 de 6 para 11, com autoridade válida. Os hashes das amostras correspondem a frames do A aprovado. | Luis confirmou resultado positivo. O terminal de C1 registou a primeira recusa, um Play aceite e Stop aceite. |

[Preflight de Servidor](../../../experiments/construction/014-core/test-01/preflight-Servidor.log) ·
[Router1](../../../experiments/construction/014-core/test-01/preflight-Router1.log) ·
[Cliente1](../../../experiments/construction/014-core/test-01/preflight-Cliente1.log) ·
[Cliente2](../../../experiments/construction/014-core/test-01/preflight-Cliente2.log) ·
[Resultado e amostras](../../../experiments/construction/014-core/test-01/diagnosis-01/result.json) ·
[Escutas de Router1 durante](../../../experiments/construction/014-core/test-01/diagnosis-01/Router1-sockets-running.log)
e [após o fecho](../../../experiments/construction/014-core/test-01/diagnosis-01/Router1-sockets-closed.log)

## Limitações e ocorrências

- O JDK 21.0.12.1 da imagem `core-core:latest` veio sem `libawt_xawt.so`.
  Nesta sessão usou-se o JDK completo 21.0.13.1 e `libXtst.so.6` compatível,
  ambos no volume da sessão. O acesso usou o display X11 real com cookie
  separado. A imagem CORE ficou intacta.
- O primeiro ensaio automático parou no auxiliar ao interpretar o registo de
  arranque de BOOT. O segundo arrancou os cinco processos, mas a espera pelo
  rótulo `AVAILABLE` do catálogo esgotou-se antes de qualquer Play.
  [Primeiro resultado](../../../experiments/construction/014-core/test-01/automatic-01/result.json) ·
  [Segundo resultado](../../../experiments/construction/014-core/test-01/automatic-02/result.json)
- Na execução de diagnóstico, o catálogo mostrou `UNAVAILABLE` antes de Play
  enquanto `routes` mostrava caminho selecionado não expirado, `INACTIVE` e
  custo finito para A. O Play foi solicitado uma vez em cada cliente, com
  `requested=true`. Esta diferença observada fica registada, sem atribuição
  de causa às falhas históricas.
  [Estados de C1](../../../experiments/construction/014-core/test-01/diagnosis-01/states-C1.log) ·
  [Estados de C2](../../../experiments/construction/014-core/test-01/diagnosis-01/states-C2.log)
- Na espera pela repetição pessoal, a vista de consola dos clientes também
  mostrou mensagens `STREAM_WITHDRAW` repetidas. O filtro aprovado mantém
  esses eventos visíveis.
- Os sockets de encaminhamento IP do CORE continuam ativos no router enquanto
  a sessão está aberta. Foram verificados separadamente dos portos OTT. A
  medição de cópia única no tronco, os ramos e a poda com captura de tráfego
  continuam em V-025-B, no 029-core.

## Ensaio pessoal de Luis

O ensaio pessoal usou cinco JVMs novas após o fecho do ensaio automático.
Luis confirmou o teste positivo e revisto e autorizou o fecho. A observação
visual e a legibilidade assentam nessa confirmação. Os terminais do ensaio
pessoal registaram `quit`, os códigos de saída e a atividade de Play/Stop,
sem amostras do comando `video`. Em C1, a primeira resposta a Play foi
`requested=false` e a seguinte foi `requested=true`. O motivo da recusa
ficou por estabelecer. A inspeção posterior confirmou a sessão CORE 1 removida
e zero processos OTT no contentor. A verificação de portos após `quit` por
namespace pertence ao ensaio automático anterior.
[Confirmação, excertos e hashes](../../../experiments/construction/014-core/test-01/human-acceptance-01/report.json) ·
[Roteiro pessoal](../../../experiments/construction/014-core/test-01/manual.md) ·
[Prontidão](../../../experiments/construction/014-core/test-01/manual-ready.json) ·
[Sessão antes da repetição](../../../experiments/construction/014-core/test-01/manual-core-session.json) ·
[Canvas](../../../experiments/construction/014-core/test-01/core-canvas.png)

A validação documental terminou com zero erros.
[V-ADD](../../../experiments/construction/014-core/test-01/v-add.md)
