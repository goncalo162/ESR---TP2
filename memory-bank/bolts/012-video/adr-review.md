---
unit: "005-video"
bolt: "012-video"
stage: adr
status: approved
created: "2026-11-28T20:19:26Z"
updated: "2026-11-28T20:34:05Z"
approved_at: "2026-11-28T20:34:05Z"
---
# IMP-020 — Revisão ADR e compatibilidade das APIs reais

✅ ADR e documentação do âmbito aprovadas pelo utilizador em
2026-11-28T20:34:05Z. Decisões explícitas: Q-C-51 opção 1 e ampliação formal do
âmbito para o caminho UDP OTT1 e composição necessários a V-021. Esta aprovação
é documental: não autoriza Implement, alterações Java/teste ou execução de
testes. É necessária autorização explícita separada para iniciar Implement.

## 1. Âmbito e método

Consultados ADD/IMP-020, Model aprovado, Design proposto, ADR-002/006/016/017/
021/022/024, `docs/06-DATA-MODEL.md`, `docs/07-API-AND-INTERFACES.md` e TASK-021.
Foi feita inspeção estática apenas de fontes de produção relacionados com
pacotes UDP, snapshots de routing, endpoints/sessões e portas da origem local.
Nenhum teste foi lido ou executado. Nenhum fonte ou teste foi alterado.

Os resultados abaixo confirmam APIs existentes, distinguem-nas das propostas
documentais e não presumem que uma porta UDP está disponível.

## 2. APIs e portas existentes

| Superfície real | Evidência | Compatibilidade |
|---|---|---|
| `StreamPacket` | `streaming/StreamPacket.java:13–100`; record imutável com cópias defensivas, validação antes de copiar payload, `decode`/`encode`, máximo 1200 bytes e payload até 1136 | Reutilizável como valor validado OTT1; já cobre formato e limites, não endpoint, sessão ou autorização |
| Confirmação de forwarding | `routing/Route.java:114–150`; contém stream, serverId/epoch, `localSource`, upstream `Neighbor.Session`, downstreams ativos, local consumers, leases e revisão; `visibleAt(now)` filtra grants expirados | Representa a autoridade confirmada, distinta do `Route` de seleção; permite validar bindings, mas o consumidor ainda tem de filtrar a visibilidade temporal |
| Snapshot de routing | `routing/RoutingService.java:204–232,279,887,1128`; snapshot imutável (`Map.copyOf`), `view` volatile, publicado pelo owner e exposto por `snapshot()`; mapa `forwarding` é criado em `activation.forwarding(t)` | Existe um snapshot read-only publicável sem criar outro owner. É a última vista publicada, não uma chamada síncrona ao owner para cada datagrama; a validade de leases pode ser reavaliada por `Confirmation.visibleAt(now)`, mas a frescura face a uma transição ainda não publicada deve ser considerada |
| Acesso público pelo nó | `overlay/OverlayNode.java:133–137`; `routingSnapshot()` devolve `routing.snapshot()` ou snapshot vazio | Candidato real para leitura do snapshot; não fornece ingress/egress UDP nem subscription/callback específico de forwarding |
| Sessão/endpoints | `overlay/Neighbor.java:35–62`; `Neighbor.Session` conserva `nodeId`, `instanceId`, `connectionId` e `ControlMessage.Endpoint`; `protocol/ControlMessage.java:35–36` inclui `host`, `controlPort` e `dataPort` | Metadados de endpoint/sessão existem; não há nesta interface um socket-address de origem UDP recebido |
| Fonte local / owner | `server/StreamingServer.java:480–519` liga `RoutingService.LocalSourceAccess`/owner para procura; `routing/RoutingService.java:133–150,567–658` expõe `SourceDemand`, `serverEpoch`, confirmação e disponibilidade no owner | Ponte de procura existe, mas é específica do ciclo de vida da origem; não recebe/envia datagramas e não substitui `FramePort` |
| Porta de frame | `server/StreamingServer.java:102–123,451–455,921–929`; `FramePort.admit(FrameEmission)` recebe JPEG, stream/epoch/seq/timestamp e `Route.Confirmation`; `UNWIRED` devolve sempre `UNAVAILABLE` | Contrato útil para injeção local, mas não é adaptador UDP nem está ligado a `StreamForwarder` |
| Composição SERVER | `app/OttApplication.java:501–539`; criação de produção passa explicitamente `StreamingServer.FramePort.UNWIRED` e liga apenas `server.localSourceBinding()` ao nó | A composição atual não liga os frames preparados ao forwarding; `OttApplication.java` está agora no âmbito documental, sem wiring implementado |
| Transporte UDP | Inventário de `Projeto/src/main/java/pt/uminho/esr/ott`: não há `UdpTransport.java`; `transport/` contém `Transport.java` e `Connection.java`. `Transport.java` é TCP-only e usa `ServerSocket`/`Socket`; pesquisa de produção por `DatagramSocket`, `DatagramChannel` e `DatagramPacket` sem correspondências | Não existe porta/socket de ingress ou egress UDP; `UdpTransport.java` é caminho novo no âmbito aprovado como documentação; qualquer edição exige autorização explícita separada para Implement |
| Forwarder | `streaming/StreamForwarder.java` existe com 0 bytes | Nenhuma API, fila, contador ou ligação de forwarding existe no alvo de produção atual |

`StreamForwarderTest.java` existe no caminho previsto pelo ADD; não foi lido.
Não foram inspecionados testes nem executada validação.

## 3. Resultado da revisão e impacto no âmbito

1. **Compatibilidade parcial:** `StreamPacket`, `Route.Confirmation` e
   `RoutingService.Snapshot.forwarding` fornecem os valores documentados para
   formato e estado confirmado. `OverlayNode.routingSnapshot()` é público.
   Portanto, os contratos conceptuais de snapshot e packet podem ser
   reavaliados contra APIs reais sem inventar um segundo owner.
2. **Sem porta de dados:** não há socket/transport UDP, callback de ingress,
   egress não bloqueante ou fila limitada. `Transport` não é UDP. O alvo
   `StreamForwarder` está vazio.
3. **Origem sem fio:** embora `FramePort` receba `FrameEmission` com uma
   confirmação, `OttApplication` liga-o ao sentinel `UNWIRED`. A composição
   de produção não pode atualmente enviar frames por `StreamForwarder`.
4. **Integração de runtime:** os caminhos inicialmente autorizados eram
   insuficientes para V-021 end-to-end. O utilizador autorizou a expansão
   documental para adicionar `UdpTransport.java` e wiring em
   `OttApplication.java`, preservando `Transport.java` e o controlo TCP.
5. **Âmbito exato documentado:** os três caminhos de produção e quatro
   caminhos de teste estão enumerados no ADD/IMP-020, TASK-021 e Design revisto.
   `StreamingServer.FramePort`, `OverlayNode.routingSnapshot()` e as APIs de
   snapshot reais serão adaptadores/entradas, sem alterar esses ficheiros de
   produção nesta proposta. A integração completa será provada por V-021.

## 4. Q-C-51 — descarte cruzado entre streams

`video.egress.capacity` diz “datagramas por saída”; TASK-021 determina
drop-oldest quando a fila satura, mas não definia se streams partilham a fila.
Com a FIFO agregada por sessão downstream, o pacote mais antigo pode pertencer
a uma stream distinta da que causou a saturação. Essa possibilidade foi
resolvida explicitamente pelo utilizador como aceite; progresso sem bloqueio
não significa isolamento de perda entre streams da mesma saída.

O registo preserva pergunta e alternativas em
[Q-C-51](../../../docs/construction-duvidas.md#q-c-51--imp-020-descartes-entre-streams-numa-fila-egress-partilhada).
**Resolvida pelo utilizador em 2026-11-28T20:25:27Z: opção 1.** Usar FIFO
agregada por sessão downstream com capacidade total `video.egress.capacity`;
na saturação descartar o item globalmente mais antigo, independentemente do
`streamId`, e admitir o mais recente. A perda cruzada é aceite; não criar
quota/fila por stream nem multiplicar a capacidade. O descarte é atribuído à
stream do datagrama removido. Ver [registo Q-C-51](../../../docs/construction-duvidas.md).

## 5. Disposição ADR

ADR-002, ADR-006, ADR-016, ADR-017, ADR-021, ADR-022 e ADR-024 continuam
aplicáveis; esta inspeção não demonstra necessidade de substituir uma ADR
global. Q-C-51 foi decidida e o âmbito foi autorizado para formalização
documental. Não foi criada ADR nova nem atualizado o decision index; a decisão
é específica deste incremento e não altera as ADR existentes.

## 6. Âmbito documental e gates

Ficheiros aprovados como allowlist documental para uma futura etapa Implement;
nenhuma alteração está autorizada até existir autorização explícita separada:

1. `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java` —
   validar/admitir, deduplicar, fan-out, entrega local, FIFO e counters.
2. `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java` —
   novo socket de vídeo UDP OTT1, bind `advertised.host:data.port`, I/O
   não bloqueante e encerramento.
3. `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java` —
   wiring do transporte/forwarder com routing snapshot e `FramePort` existente,
   ciclo de vida coordenado. Não alterar `Transport.java`.

Ficheiros de teste aprovados como allowlist documental futura; alterações e
execução continuam não autorizadas:

1. `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java`
   — lógica de forwarding e fila cross-stream.
2. `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java`
   — loopback UDP, limites e fecho.
3. `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java`
   — composição/lifecycle.
4. `Projeto/src/test/java/pt/uminho/esr/ott/integration/VideoForwardingIntegrationTest.java`
   — V-021 com composição real e UDP loopback.

V-021 exige contagens exatas F no tronco e em cada sink, bytes OTT1
inalterados, zero envio/entrega para upstream não autorizado ou epoch antiga,
FIFO de capacidade C com C+1 itens e drop do mais antigo global entre streams,
progresso de outra saída/controlo TCP dentro dos timeouts configurados e fecho
de recursos dentro do orçamento de shutdown. Os detalhes normativos estão em
ADD/IMP-020, TASK-021, API 07 e estratégia 09.

### Estado do checkpoint ADR original (2026-11-28T20:34:05Z; histórico)

O utilizador aprovou explicitamente este ADR e a documentação do âmbito em
2026-11-28T20:34:05Z. O bolt permanece em `current_stage=adr`, conforme pedido.
Implement continua por iniciar e requer autorização explícita separada do
utilizador. Não houve alteração Java/teste, leitura/execução de testes, build
ou execução V-021. Test também não começou.

## 7. Checkpoint posterior — Q-C-52 e autorização de Implement

O utilizador resolveu Q-C-52 e autorizou Implement dentro da allowlist. Política
DNS: três tentativas totais por host/ciclo (imediata, 500 ms e 1 s, jitter até
10%, teto de 5 s), cooldown de 5 s e falha não global/não fatal. O warmup só
recolhe hosts de confirmações visíveis pelo relógio injetado; hosts fora de
rotas visíveis e retries pendentes são removidos, resultados de lookups
obsoletos são ignorados e reentrada inicia novo ciclo. Drops durante warmup não
contam como evidência V-021.

Implement está em curso, com revisão do utilizador pendente. Nenhum teste/build
ou V-021 foi executado; não houve avanço para Test. A aplicação ainda não tem
consumidor local real; a prova V-021 usará sinks UDP e não alegará reprodução
local.
