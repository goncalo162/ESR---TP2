---
unit: "005-video"
bolt: "012-video"
stage: design
status: approved
created: "2026-11-28T20:13:05Z"
updated: "2026-11-28T20:34:05Z"
approved_at: "2026-11-28T20:34:05Z"
---
# IMP-020 — Design: encaminhamento UDP pela árvore ativa

✅ O utilizador aprovou o Design inicial como proposta para revisão ADR em
2026-11-28T20:16:14Z e aprovou esta documentação do âmbito/Design em
2026-11-28T20:34:05Z, incluindo Q-C-51 opção 1 e os caminhos de integração
para V-021. Esta aprovação é documental; não inicia nem autoriza Implement ou
Test. É necessária autorização explícita separada para Implement. As APIs
reais e os limites encontrados estão em [ADR review](adr-review.md).

## 1. Âmbito, fontes e decisões aplicáveis

Fontes normativas: [ADD/IMP-020](../../../add.md#imp-020), o
[Model aprovado](ddd-01-domain-model.md), a
[história 003](../../intents/001-ott-streaming/units/005-video/stories/003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa.md),
[contrato UDP/interfaces](../../../docs/07-API-AND-INTERFACES.md),
[modelo de dados](../../../docs/06-DATA-MODEL.md) e
[TASK-021](../../../docs/tasks/PHASE-05/TASK-021.md).

Aplicam-se ADR-002, ADR-006, ADR-016, ADR-017, ADR-021, ADR-022 e ADR-024:

- TCP continua a ser controlo; vídeo continua em UDP próprio, sem promessa de
  entrega sem perdas.
- OTT1/MJPEG mantém datagramas opacos, sem RTP, decode ou reassemblagem no relay.
- `video.egress.capacity` permanece a capacidade configurável existente,
  por saída, entre 1 e 256; não se altera config ou hard caps.
- O owner serial existente mantém a autoridade sobre routing/árvores e publica
  snapshots imutáveis; o caminho de dados não altera esse estado.
- Validar endpoint, sessão, epoch, formato e limites antes de usar/alocar
  recursos; a confiança continua a ser de laboratório, não criptográfica.
- Counters/snapshots são observabilidade local; não provam entrega remota.
- A ampliação documental abrange somente os caminhos abaixo; não muda
  `Transport.java`, configuração, protocolo/wire, routing owner ou outros
  ficheiros Java:
  1. Produção: `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java`.
  2. Produção nova: `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java`.
  3. Composição: `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java`.
  4. Teste: `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java`.
  5. Teste novo: `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java`.
  6. Teste: `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java`.
  7. Integração V-021 nova: `Projeto/src/test/java/pt/uminho/esr/ott/integration/VideoForwardingIntegrationTest.java`.

Q-C-51 está resolvida: FIFO agregada por sessão downstream com
`video.egress.capacity`, drop-oldest global entre streams. Os caminhos,
responsabilidades e gates estão aprovados como documentação no ADD/IMP-020 e
TASK-021. A aprovação documental não inicia Implement; é necessária autorização
explícita separada.

## 2. Padrão arquitetural e responsabilidades

Proposta: componente in-process com fronteiras de portas/adaptadores dentro
do `StreamForwarder`, sem serviço externo, persistência ou novo proprietário
de estado.

```text
Owner serial existente
  └─ publica snapshot imutável de forwarding
          │ leitura atómica
OttApplication compõe:
  UdpTransport ingress ──┐
                         ├─> StreamForwarder ──> entrega local autorizada
StreamingServer.FramePort┘                    └─> FIFO por sessão downstream
                                                     └─> UdpTransport egress
```

O owner serial decide autorização, estado ACTIVE, sessões, upstream e
downstreams. `StreamForwarder` valida cada pacote contra uma vista imutável e
executa deduplicação/fan-out; não seleciona rotas nem envia mensagens de
controlo. Ingress/egress e entrega local ficam fora do owner. Chamadas de
porta, callbacks e operações de rede não podem ocorrer dentro de uma secção
crítica de deduplicação nem bloquear o owner.

O caminho de origem local é explícito e diferenciado do ingress UDP: só uma
origem SERVER configurada pode injetar os seus pacotes, sem fabricar endpoint
remoto. Ambos os percursos partilham a validação de stream, epoch, formato,
limites, deduplicação e fan-out aplicável.

## 3. Estrutura por camadas

| Camada | Responsabilidade | Limite |
|---|---|---|
| Adaptação de ingress | Fornecer um datagrama OTT1 validado e, para UDP, endpoint remoto | Não autoriza por si só; não altera bytes |
| Forwarder/domain | Obter snapshot, validar autorização, deduplicar, decidir entrega/fan-out, gerir estado volátil limitado e counters | Não descodifica JPEG, não cria rotas, não abre sockets |
| Portas locais | Entregar ao consumidor local e submeter datagramas à saída UDP não bloqueante | Não contém política de routing |
| Owner de routing | Publicar a vista imutável da árvore ativa | Não processa datagramas nem faz I/O de vídeo |
| Testes | Substituir portas/snapshot por fakes determinísticos e testar fronteiras | Não dependem de rede real ou sleeps para os casos unitários |

O codec OTT1 de IMP-016 é a fronteira de formato. A revisão ADR confirmou o
`StreamPacket` e os valores de sessão/snapshot disponíveis, mas não encontrou
porta de ingress/egress UDP; ver [evidência](adr-review.md). Nenhuma assinatura
proposta nesta etapa passa a contrato executável apenas por essa compatibilidade
parcial.

## 4. Fluxo de admissão e encaminhamento

1. **Entrada limitada:** receber um `StreamPacket` já descodificado/validado
   pelo codec, ou rejeitar uma entrada malformada antes de copiar ou alocar
   payload. O datagrama de aplicação não excede 1200 bytes; payload não excede
   1136 bytes; manter validação de magic, versão, flags, cabeçalho, sequência,
   comprimentos e índice de fragmento do contrato OTT1.
2. **Snapshot por pacote:** ler uma vez o snapshot imutável atual para a
   `StreamKey`; não guardar uma cópia local de routing. Exigir estado ativo,
   stream e epoch correntes, upstream confirmado e downstreams confirmados/
   válidos.
3. **Autorização de ingress:** comparar endpoint remoto com endpoint da sessão
   upstream descrita no snapshot. Ausência de snapshot, endpoint diferente,
   sessão retirada, stream errada ou epoch antiga termina como descarte local.
   UDP não cria nem ativa rota.
4. **Injeção local:** aceitar só pela porta explícita da origem local e validar
   identidade de stream/epoch contra a oferta SERVER ativa. Não tratar a
   injeção como datagrama recebido de um vizinho.
5. **Deduplicação atómica:** manter high-water de `frameSeq` e mapa de
   fragmentos observados por frame dentro da janela fixa de 512 frames por
   `(streamId, epoch)`. Aceitar fragmentos fora de ordem ainda dentro da janela;
   rejeitar repetidos e frames mais antigos que a janela. Criar bitset/estado
   preguiçosamente, só depois de validar `fragmentCount` (1..1847) e os limites.
   Atualizar a chave antes dos efeitos de entrega/envio para que concorrência
   não replique duas vezes o mesmo fragmento. A secção crítica cobre apenas
   bookkeeping em memória e nunca I/O/callback.
6. **Entrega e fan-out:** para cada datagrama aceite, tentar entrega local se
   existir consumidor local autorizado; submeter exatamente uma cópia idêntica
   a cada downstream elegível no snapshot. Uma falha numa saída não cancela
   entrega local ou envio para outras saídas. Não expandir destinos por
   consumidor final.
7. **Egress:** manter FIFO agregada limitada por sessão downstream, partilhada
   por todas as streams que usam essa sessão. Ao atingir
   `video.egress.capacity`, descartar o datagrama globalmente mais antigo por
   ordem de admissão, independentemente do `streamId`, contabilizar a perda
   para a stream do item removido e admitir o mais recente. A perda cruzada é
   aceite por decisão Q-C-51 opção 1. Cada saída tem progresso independente;
   enqueue e drain não bloqueiam owner, controlo ou outras saídas.
8. **Revalidação antes do envio físico:** um pacote em fila transporta o binding
   de sessão/epoch de admissão. Antes do envio, confirmar que a saída continua
   presente e válida no snapshot corrente e que o binding ainda corresponde;
   remover/contar itens obsoletos, sem reabrir uma autorização antiga.
9. **Contadores:** `sent` aumenta apenas quando a porta informa sucesso local de
   envio UDP, nunca ao enfileirar; `localDelivered` aumenta quando a porta de
   entrega local aceita o datagrama, não quando a GUI o apresenta. Descartes
   são classificados por razão. Nenhuma destas medidas implica ACK/receção
   remota.

O `StreamForwarder` é responsável pela FIFO limitada e pela decisão global
drop-oldest; `UdpTransport` é responsável por I/O UDP não bloqueante e
encerramento, sem possuir routing/filas por stream. `OttApplication` liga
snapshot, ingress, egress e `FramePort` e encerra os recursos juntos. Estes
contratos dependem de portas novas porque não existem socket/callback UDP no
código atual; APIs concretas só podem ser implementadas após autorização
explícita separada de Implement.

## 5. Contratos conceptuais de API

As operações abaixo são contratos propostos para orientar revisão e testes,
não assinaturas Java já confirmadas:

| Contrato conceptual | Entrada/saída | Garantia |
|---|---|---|
| `ForwardingSnapshotProvider.current(StreamKey)` | Chave → snapshot imutável ou ausência | Snapshot representa somente estado de forwarding confirmado e atual |
| `StreamForwarder.accept(packet, remoteEndpoint)` | Datagrama + endpoint → resultado local | Só ingress autorizado; sem decode de JPEG; decisões por snapshot |
| `StreamForwarder.injectLocal(packet)` | Datagrama de origem local → resultado | Só SERVER/configuração local; sem endpoint remoto simulado |
| `LocalDeliveryPort.deliver(streamKey, packet)` | Stream + datagrama → aceite/recusa | Resultado não significa apresentação visual |
| `EgressPort` / fila por saída | Binding downstream + bytes → aceite/recusa/completion | Não bloqueante; limitada, preserva bytes; expõe sucesso/falha local de send |
| `metricsSnapshot(streamKey)` | Stream → snapshot imutável de counters | Leitura sem expor mapas/buffers mutáveis |

O resultado local deverá distinguir aceitação, descarte e motivo, sem criar
mensagem de rede ou código de erro novo. `accept` não espera por sinks lentos;
uma operação terminal de saída afeta apenas a saída/sessão correspondente.
As assinaturas concretas, tipos existentes, callbacks e comportamento de
fecho são perguntas da revisão ADR. Não se presume que essas APIs existam.

## 6. Estado volátil e limites

| Estado | Limite/proprietário proposto | Expiração/limpeza |
|---|---|---|
| Snapshot de routing | Emprestado do owner; não duplicar mapas nem manter cache própria | Consultar novamente para cada datagrama e antes de drenar envio pendente |
| Janela dedup | 512 números de frame por stream/epoch; estado por fragmento alocado sob procura | Avançar high-water expulsa frames fora da janela; epoch substituída limpa a janela anterior |
| Fila egress | Uma FIFO agregada por sessão downstream; capacidade `video.egress.capacity` (1..256), partilhada entre streams | Drop-oldest global por ordem de admissão, qualquer `streamId`; contar para a stream do item removido; limpar ao retirar sessão/epoch ou encerrar |
| Counters | Monotónicos durante a execução, atribuíveis por stream/direção e razão | Sem persistência; snapshots defensivos; delta/intervalo em experiência |
| Payload | Um datagrama limitado por operação, sem retenção histórica | Libertar referências após envio/entrega/descarte |

A fila por sessão downstream pode carregar mais de uma stream. A decisão
explícita de Q-C-51 é permitir que drop-oldest remova o item mais antigo de
qualquer stream nessa FIFO; não há isolamento de perda entre streams que
partilham o downstream. O limite total não aumenta nem se multiplica por
stream, e saídas distintas mantêm filas/progresso independentes.

Não há persistência, DB, cache global, retransmissão, reassemblagem, retry de
vídeo ou renovação de lease. O snapshot e todas as filas/janelas desaparecem
com o processo.

## 7. Segurança e tratamento de falhas

| Condição | Ação local proposta | Efeito fora do fluxo |
|---|---|---|
| OTT1/formato/comprimento inválido | Rejeitar antes de copiar payload; contar descarte de formato | Não responder por UDP/TCP nem alterar rota |
| Sem snapshot ativo / stream não ativa | Descartar e contar motivo | Não criar rota ou procura |
| Endpoint não é upstream confirmado | Descartar e contar origem não autorizada | Não entregar localmente nem replicar |
| Epoch diferente/retirada | Descartar e contar epoch obsoleta | Não afetar outras streams/origens |
| Frame fora da janela / fragmento duplicado | Descartar e contar duplicado/antigo | Não renovar lease nem aumentar fan-out |
| Downstream expirado/retirado | Excluir alvo e limpar envios pendentes desse binding | Outras saídas continuam |
| Fila egress cheia | Remover o item globalmente mais antigo, qualquer `streamId`; contar a perda para a stream removida e admitir o mais recente | Nenhum bloqueio do owner, controlo TCP ou outra saída; perda cruzada aceite |
| Falha local de send/fecho de sessão | Contar falha local; terminar apenas o binding afetado | Não alegar perda remota específica ou rerouting UDP |
| Falha de entrega local | Contar falha local separada de egress | Continuar fan-out autorizado |

ADR-021 limita a confiança ao laboratório: HELLO/session/endpoint são
validações de contexto, não autenticação criptográfica; não se adiciona TLS,
conta ou assinatura. Dados/mensagens não recebem stack trace, payload de vídeo
ou detalhe sensível. Falha exclusiva UDP não ativa recovery/rerouting
(ADR-025), e o controlo mantém o seu caminho TCP separado.

## 8. NFR e decisões aceites

| Requisito/ADR | Concretização proposta |
|---|---|
| ADR-002 / REQ-015 / NFR-001 | Datagramas UDP de aplicação até 1200 bytes; sem retransmissão; percurso curto e não bloqueante |
| ADR-006 / REQ-010 | Replicar bytes OTT1 originais; nenhum decode/reassembly no relay |
| ADR-016 | Capacidade egress usa somente `video.egress.capacity`, domínio 1..256; não altera formatos/hard caps |
| ADR-017 / INT-001/002 | Owner serial continua dono do routing; forwarder apenas consome snapshots; nenhum I/O de vídeo no owner |
| ADR-021 / REQ-021 | Validar fronteiras e limites antes de alocar; sem alegação de segurança para rede hostil |
| ADR-022 / NFR-002 | Counters por stream/direção/razão e snapshots imutáveis; não inferir entrega a partir de send ou captura |
| ADR-024 | Um incremento, três ficheiros de produção e quatro ficheiros de teste exatamente listados no ADD; sem alterar `Transport.java` nem reabrir fundações ou tarefas adjacentes |

NFR-002 é atendido pelo fan-out único por downstream e pelo limite/capacidade
de saída; não se promete banda reservada, QoS ou latência fim-a-fim. O custo de
forwarding deve ser distinguível de saturação/perda; não criar stack externa
de métricas.

## 9. Plano de prova para V-021 (não executado)

| Cenário | Evidência que a etapa Test deverá recolher |
|---|---|
| Fonte → relay → dois sinks, UDP loopback real | Usar a composição `OttApplication`/`UdpTransport`; para F fragmentos, F datagramas no tronco e F em cada saída, uma cópia por chave OTT1 e bytes idênticos |
| Origem não autorizada | Nenhuma entrega local ou saída; contador de descarte correspondente |
| Epoch antiga | Nenhum forwarding após invalidação; nova epoch não mistura dedup |
| Duplicados e fora da janela | Um único resultado por chave; duplicados/antigos descartados sem alterar leases |
| Rota/snapshot substituído | Não enviar com upstream ou destino antigo; fila obsoleta descartada |
| FIFO cheia com streams intercaladas | Capacidade C; no item C+1 descarta exatamente o mais antigo global, qualquer `streamId`, admite o novo e atribui o drop à stream removida |
| Isolamento de progresso | Saída congestionada não bloqueia outra saída ou controlo TCP; streams na mesma FIFO podem perder sob drop-oldest cruzado, sem esperar por I/O |
| Counters | Separar descarte, sucesso local de envio e aceitação de entrega local; sem alegar receção remota |
| Limites OTT1 | Rejeitar campos/tamanhos/índices inválidos sem alocação desproporcionada |
| Lifecycle | Socket e workers UDP fecham dentro do orçamento de shutdown; porta pode ser reutilizada após fecho |

`StreamForwarderTest` pode usar snapshot e porta controlados para saturação
determinística. `UdpTransportTest` cobre loopback de transporte; o novo
`VideoForwardingIntegrationTest` cobre a composição real, árvores/controles
ativos e UDP loopback sem substituir o caminho de dados por fakes. A validação
V-021 completa e os resultados reais pertencem à etapa Test, não a este Design.

## 10. Dependências, APIs verificadas e checkpoint

A revisão ADR confirmou as APIs existentes: `StreamPacket`, `Route.Confirmation`,
`RoutingService.Snapshot.forwarding`, `OverlayNode.routingSnapshot()`,
`Neighbor.Session`/endpoint e `StreamingServer.FramePort`. O snapshot é
imutável e corresponde à última vista publicada pelo owner, não a uma chamada
síncrona de autorização por datagrama. `OttApplication` usa atualmente
`FramePort.UNWIRED`; `StreamForwarder.java` está vazio; não há UdpTransport ou
socket/callback UDP em produção. `Transport.java` é TCP-only e explicitamente
fora do escopo de edição.

Q-C-51 foi resolvida pela opção 1: FIFO agregada por sessão downstream,
capacidade `video.egress.capacity`, drop-oldest global independente de
`streamId`. O utilizador também autorizou a formalização documental da
ampliação de escopo exatamente para os sete caminhos listados na secção 1.
O utilizador aprovou esses sete caminhos como allowlist documental; APIs Java
e integração dependem de portas novas e não foram implementadas. Qualquer
início de Implement requer autorização explícita separada.

## 11. Limites do checkpoint Design original (histórico)

O Design e o âmbito atualizado foram aprovados como documentação em
2026-11-28T20:34:05Z. Estado do bolt permanece `current_stage=adr`, conforme
pedido. Implement continua não iniciado e requer autorização explícita
separada; Test também não começou. Nenhum Java/teste foi alterado e nenhum
teste/build/V-021 foi executado.

## 12. Adenda Q-C-52 — resolução DNS e retenção de hosts

Decisão posterior do utilizador: manter hostnames ASCII e resolver em background,
fora do ingress/envio UDP. Por host ativo, três tentativas totais por ciclo:
imediata, retries após 500 ms e 1 s com jitter até 10% e teto 5 s; após três
falhas, cooldown de 5 s antes de novo ciclo. Falhas DNS são por host e não fatais
para o serviço/TCP. Warmup considera apenas confirmações visíveis com o relógio
injetado; hosts ausentes de todas as rotas visíveis e retries pendentes são
removidos. Resultado de resolução em curso é ignorado se a entrada deixou de ser
ativa ou foi substituída; reentrada inicia ciclo novo. Datagramas perdidos
durante warmup não contam como prova V-021.

O utilizador autorizou a implementação dentro da allowlist e aprovou o ajuste de
filtragem temporal; Implement permanece em revisão, sem aprovação final ou
transição para Test. Nenhum teste/build/V-021 foi executado. A entrega local real
continua pendente e não é alegada como reprodução local.
