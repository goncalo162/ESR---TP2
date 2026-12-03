# Interfaces e contratos propostos

> Arquitetura normativa: [add.md](../add.md). Requisitos consolidados: [specs.md](../specs.md). Este documento mantém detalhe técnico/proveniência e deve ser interpretado pela precedência do ADD; não é uma autoridade arquitetural concorrente.

**Contrato aprovado ADR-034/035: controlo TCP uniforme v2,19 tipos e capacidades3.**
IMP-034 está integrado; IMP-035 está implementado para revisão antes de Test.
Bootstrap, handshake, mensagens normais e descoberta usam o mesmo codec, sem
runtime v1/fallback. Mesmo programa/versão de JAR em todos os processos.
A regressão completa/manual humano desta versão continuam pendentes.

[Contrato e fixtures v1 arquivados](../memory-bank/bolts/034-overlay-extra/closure-walkthrough.md#limpeza-autorizada).
Bootstrap mantém só consulta do grafo imutável inicial, sem membership,
renovação, leases de registo ou notificações de saída; muda apenas o contrato
TCP para v2. UDP OTT1/version 1 de vídeo permanece inalterado. Não há HTTP,
dependências runtime novas ou serviço externo.

## 1. CLI e configuração

Sintaxe futura: java -cp target/ott-streaming-1.0-SNAPSHOT.jar pt.uminho.esr.ott.app.OttApplication --role BOOTSTRAP|SERVER|RELAY|CLIENT --config CAMINHO. Caminho e papel são obrigatórios e devem coincidir com o ficheiro; opções desconhecidas são erro. --help apresenta utilização. BOOTSTRAP é um processo de controlo, separado do processo SERVER mesmo quando partilham host.

Para CLIENT propor --stream UUID opcional para seleção inicial e --headless para testes de receção sem janela; a demonstração de reprodução exige GUI. Comandos no stdin local: catalog, routes, neighbors, metrics, play UUID, stop, trace UUID e quit. Um cliente consome uma stream de cada vez; vários processos permitem clientes simultâneos. play de outra stream cancela a anterior após validar a nova escolha. Não implementar pausa/seek nem controlo remoto.

Códigos de saída propostos: 0 fim normal/help; 2 configuração/CLI inválida; 3 erro fatal de recursos locais, bind ou ficheiro de origem inválido. Indisponibilidade temporária de bootstrap, vizinho ou stream mantém o processo com evento explícito e retries limitados por tentativa.

| Propriedades | Tipo / comportamento |
|---|---|
| node.id, node.role, bind.host, advertised.host | obrigatórias; bind pode ser 0.0.0.0, advertised não pode ser wildcard |
| control.port, data.port | inteiros obrigatórios 1–65535 nos nós overlay; BOOTSTRAP exige control.port e não aceita data.port; não há defaults implícitos no loader. Exemplos locais usam 5002 no bootstrap e 5100/5101 a 5400/5401 nos outros perfis |
| bootstrap.host, bootstrap.port | obrigatórias para nós overlay; porta explícita, 5002 nos exemplos locais. Não se aplicam ao perfil BOOTSTRAP |
| topology.file | só bootstrap; resolve relativamente ao ficheiro .properties, não ao cwd |
| streams.file | só SERVER; resolve relativamente à configuração |
| media.base | diretório local do servidor para resolver os paths autorizados |
| node.ids | em topology.properties: lista CSV de 1–64 IDs, sem campos vazios/duplicados; cada nó exige pelo menos um vizinho permitido |
| node.ID.host, node.ID.controlPort, node.ID.dataPort, node.ID.role | endpoints/papel de cada nó permitido |
| node.ID.neighbors | lista CSV de IDs existentes; grafo simétrico, sem auto-vizinhança; X é o comprimento desta lista |
| stream.ids | no catálogo de cada origem: 2–256 UUID canónicos separados por vírgula; únicos no catálogo e no conjunto validado por loadDeployment |
| stream.UUID.title, .file, .fps, .loop | título; path local; fps inteiro 1–60; loop true/false; mínimo final de dois ficheiros distintos por origem |

O listener TCP pode usar bind.host wildcard. Para preservar a validação da origem UDP em nós multihomed, o socket UDP deve ser ligado ao endereço local advertised.host e data.port, enviando e recebendo no mesmo socket. Validar que esse endereço pertence ao nó e é alcançável pelos seus vizinhos. Não aceitar host/port incompatíveis para a identidade registada. Não deduzir IP publicitado de localhost nem do primeiro interface num nó CORE multihomed. O operador atribui IP roteável e confirma reachability no cenário. Não há variáveis de ambiente da aplicação obrigatórias; DISPLAY é do ambiente gráfico e JAVA_HOME do runtime.

### Regras de configuração implementadas na TASK-003

Ficheiros UTF-8 com sintaxe de java.util.Properties, incluindo escaping e continuação de linha. Rejeitar chaves desconhecidas, duplicadas após descodificar escapes, vazias ou incompatíveis com o papel. IDs/papéis/booleanos são estritos; loop só admite true/false. UUID deve ter 36 caracteres na forma canónica, sem versões abreviadas. Listas CSV não podem conter campos vazios ou duplicados. O limite inicial de 256 streams por catálogo é uma escolha de proteção do protótipo, não do enunciado.

Paths de topology.file, streams.file e media.base são relativos ao ficheiro de configuração do nó; stream.UUID.file é relativo a media.base. Normalizar para paths absolutos e rejeitar escape lexical de media.base, referência à própria base e aliases do mesmo path dentro de uma origem. Os vídeos não têm de existir nesta tarefa: bytes, symlinks reais e diferença do conteúdo são validados em TASK-020 antes de abrir os media.

Hosts são verificados sintaticamente, sem resolver DNS ou abrir sockets durante a carga da configuração. Aceitam-se IPv4, IPv6 literal e hostnames ASCII; wildcard é exclusivo de bind.host. O transporte de vídeo resolve hostnames de peers em background e usa apenas endereços em cache no ingress/envio UDP. A política Q-C-52 aplica três tentativas por host (imediata, 500 ms e 1 s, jitter até 10%, teto 5 s), cooldown de 5 s após três falhas e falha não fatal por host; só mantém hosts presentes em confirmações visíveis e descarta resultados de resoluções obsoletas. Pacotes podem ser descartados enquanto o cache aquece. Comparação sintática de endpoints continua lexical após normalização simples (caixa, ponto final e representação decimal IPv4), por transporte/host/porto; resolução DNS não prova identidade física, pertença do IP, bind ou reachability.

load(path, expectedRole) valida um perfil, incluindo a topologia ou catálogo dependente. loadDeployment(paths) deve receber exatamente um perfil BOOTSTRAP e todos os perfis do seu grafo; verifica papéis/endpoints/contacto bootstrap e unicidade dos UUID entre as origens fornecidas. A configuração do servidor fixa o serverId dos seus fluxos. Não exigir duas origens em todos os cenários simples; os exemplos finais desta tarefa incluem duas, cada uma com dois UUID. instanceId e serverEpoch são gerados em execução, não pelo parser.

A API devolve modelos imutáveis; em qualquer erro lança ConfigurationException com lista imutável de ConfigurationProblem(file, key, message), sem devolver configuração parcial. Não há CLI de execução nesta tarefa; OttApplication será implementada na TASK-008. [Código, testes e resultados V-003](../experiments/task-003-configuration-validation.md).

### Perfis mínimos de conteúdos

Usar ficheiros separados por origem: streams-s1.properties lista apenas A/B; streams-s2.properties lista apenas C/D. O streams.properties vazio existente não é um catálogo global interpretado por ambos os servidores. server-1.properties e server-2.properties referenciam o respetivo ficheiro. O serverId é sempre o node.id do processo de origem, não é escolhido pelo cliente.

| Origem | Alias visual | UUID proposto estável | Ficheiro proposto, ainda por obter/validar |
|---|---|---|---|
| S1 | A | 00000000-0000-4000-8000-000000000001 | a.Mjpeg |
| S1 | B | 00000000-0000-4000-8000-000000000002 | b.Mjpeg |
| S2 | C | 00000000-0000-4000-8000-000000000003 | c.Mjpeg |
| S2 | D | 00000000-0000-4000-8000-000000000004 | d.Mjpeg |

Os aliases são rótulos do plano; a chave na rede é o UUID. Os nomes de ficheiro e UUID são exemplos técnicos fixados para os perfis propostos, não recursos existentes nem valores do enunciado. Os ficheiros reais têm de representar vídeos distintos por origem e ter proveniência documentada. Um cliente que entra a meio recebe a transmissão corrente; não há sessão de reprodução independente, seek ou retransmissão do início por cliente. Parar a última procura suspende a fonte; retomar continua a sequência e a posição, salvo reinício explícito de época.

## 2. Parâmetros e limites iniciais

A tabela conserva os valores de partida do plano. O ADD, secção 6.3, distingue parâmetros operacionais opcionais e hard caps binários/de proteção. TASK-032 implementará apenas as chaves operacionais aprovadas. Não tornar formatos/fragmentos v1 configuráveis por inferência desta tabela.

| Parâmetro | Inicial |
|---|---:|
| TCP connect / HELLO timeout | 2 s / 3 s |
| Sonda / timeout / falhas consecutivas | 1 s / 1 s / 3 |
| EWMA alpha | 0,2 |
| Anúncio / validade de candidato | 2 s / 8 s |
| Lease de subscrição / renovação | 6 s / 2 s |
| Timeout de ACTIVATE / tentativas por ronda | 3 s / 3 |
| Retry de vizinho/bootstrap | backoff 0,5 s até 5 s, jitter até 10% |
| Melhoria para troca / observações / permanência | 20% / 3 / 5 s |
| IDs máximos no path / nós por cenário | 32 (até 31 arestas) / 64 |
| Frame TCP máximo, sem prefixo | 65536 bytes |
| Fila de saída TCP por vizinho | 256 mensagens; overflow fecha conexão com razão |
| Fila de eventos do nó | 4096; overflow de eventos de controlo gera erro operacional explícito |
| Datagrama de aplicação máximo | 1200 bytes, incluindo cabeçalho de 64 |
| Frame JPEG máximo | 2 MiB; máximo de fragmentos ceil(2 MiB / 1136)=1847 |
| Montagens simultâneas por stream / deadline | 8 / 250 ms desde primeiro fragmento |
| Janela de deduplicação de vídeo | 512 frames por stream/session, com bitsets de fragmentos |
| Fila UDP egress por vizinho | 256 datagramas; descartar o mais antigo e contar |
| Flooding cache / validade | 4096 chaves / 16 s; rate limit 10 reenvios/s por stream/vizinho |

Ajustar prazos em conjunto: candidato válido por mais de um período de anúncio, lease maior que renovação, capacidade de buffer compatível com taxa do vídeo. Não aumentar buffers para esconder congestionamento.

## 3. TCP: framing e tipos primitivos

Cada mensagem: uint32 big-endian length, seguido de exatamente length bytes; length inclui envelope e payload, exclui o próprio prefixo. Validar 37 <= length <= 65536 antes de alocar. Ler prefixo/corpo com leitura completa; TCP pode fragmentar ou juntar escritas. Um único escritor por conexão preserva frames.

Envelope, por ordem: version u8 (=2), type u8, requestId UUID (16 bytes), senderId string, senderInstance UUID (16 bytes). Comprimento mínimo com ID de um byte: 1+1+16+2+1+16=37 bytes. Não tratar IDs de um byte como malformados.

Primitivas: u8/u16/u32 sem sinal na rede e lidos em tipos Java suficientes; i64 não negativo para sequências/custos/tempos de media; UUID em dois longs big-endian, bits preservados; bool u8 0/1. String = u16 de comprimento de bytes + UTF-8 estrito sem NUL; nodeId até 32 bytes ASCII, title até 512 bytes e 128 pontos de código Unicode, mensagens de erro até 256 bytes. Lista = u16 count + elementos; node list até 64, path até 32. Não usar writeUTF/readUTF como se fossem UTF-8 comum. Bytes extra no fim do payload são erro de versão/formato. Todas as listas abaixo usam essa contagem.

StreamInfo na rede: streamId UUID, serverId string, title string, codec u8 (1=MJPEG), fps u16 (1–60), serverEpoch UUID. Endpoint: nodeId string, instanceId UUID (obrigatoriamente zero em REGISTER_OK, não zero em REGISTER/HELLO), host string ASCII de 1–253 bytes, controlPort u16 e dataPort u16 (ambos 1–65535), role u8 (1 SERVER, 2 RELAY, 3 CLIENT). O bootstrap fornece endpoints configurados, nunca a instância viva de um vizinho; esta é conhecida no HELLO direto. senderId, serverId e nodeId obedecem a [A-Za-z0-9_-]{1,32}; título tem 1–128 pontos de código Unicode e até 512 bytes UTF-8. A identidade no envelope é sempre a do emissor imediato, inclusive quando reencaminha anúncio de outra origem. Um elemento não válido rejeita a mensagem inteira.

### API alvo do codec único v2 (migração proposta)

MessageCodec.encode(ControlMessage) devolve os bytes de exatamente um frame; decode(byte[]) exige exatamente um frame e rejeita bytes adicionais. write(message, OutputStream) valida/serializa antes de escrever no destino; read(InputStream) lê um frame completo e devolve Optional.empty apenas perante EOF limpo antes do prefixo. EOF a meio do prefixo/corpo é EOFException; campos incompletos num corpo já recebido são ProtocolException INVALID_MESSAGE. Comprimento superior ao máximo, incluindo u32 com bit de sinal, é rejeitado antes da alocação do corpo. Strings e listas também verificam máximos antes de alocar.

ControlMessage contém envelope, payloads tipados/imutáveis e Endpoint/StreamInfo do contrato. NeighborList(List<Endpoint>) é o payload de REGISTER_OK e não tem leaseMs. MessageType tem19 tipos ativos (1,2,4..20) e não inclui renovação de registo; o código 3 é rejeitado como INVALID_MESSAGE. MessageType e ErrorCode usam números explícitos; ProtocolException expõe errorCode sem enviar resposta nem fechar a conexão. Versão desconhecida é UNSUPPORTED_VERSION, formato/domínio incorreto é INVALID_MESSAGE e limites de tamanho excedidos são RESOURCE_LIMIT. Payload incompatível com o tipo também é rejeitado.

O chamador gere flush/close e o único escritor por conexão. O codec não abre sockets. UUID são opacos e preservam todos os bits; a exceção de Endpoint.instanceId desconhecido aplica-se apenas a REGISTER_OK. u32 aceita 0..4294967295 e é exposto como long. Listas vazias, TTL zero ou percursos repetidos podem ter representação sintática; os handlers têm de verificar a validade operacional, origem/prefixo, ciclos, frescura e leases antes de agir. Host no Endpoint tem validação de domínio ASCII/comprimento; o handshake terá de o comparar com a configuração autorizada.

[Implementação/validação original v1](../experiments/task-004-codec-validation.md)
e [correção histórica do bootstrap](../experiments/bootstrap-discovery-correction.md)
são proveniência, não execução v2. O arquivo conserva 29 fixtures TCP v1 e
16 UDP; [50 novos vetores TCP v2 independentes](../experiments/construction/034-overlay-extra/protocol-v2-proposal/README.md)
estão propostos e auditados offline, sem produção Java. A futura migração de
recursos/testes conserva 16 UDP e troca os vetores TCP operacionais por v2.
Versão !=2 é UNSUPPORTED_VERSION, sem decoder v1. readFrame partilha o mesmo
parser e devolve Decoded(ControlMessage) ou RejectedExtraContent tipado; read
estrito preserva assinatura/erros sem oferecer outra versão. Ver secção extra.

### API de transporte implementada na TASK-005

`new Transport(bind, listener[, options])` abre o listener TCP; porta 0 permite testes efémeros. `localAddress()` devolve o endpoint real. `connect(remote)` devolve `CompletableFuture<Connection>` e faz o dial fora do chamador, com timeout default de 2 s. Endpoints devem estar resolvidos: resolver DNS fora do executor serial do nó. Limite/falha/shutdown completa o futuro excecionalmente; cancelamento fecha o socket da tentativa, inclusive numa corrida com estabelecimento. Não há retries automáticos.

`Connection.id()` devolve UUID único por ligação, ainda sem associação a nodeId. `send(message)` valida/serializa e devolve `ACCEPTED`, `CLOSED`, `OVERFLOW` ou `INVALID_MESSAGE`; a thread chamadora nunca escreve na rede. ACCEPTED significa enfileiramento, não entrega/ACK. O escritor único preserva frames e ordem da fila, inclusive com envios concorrentes. Fila default de 256 frames; overflow limpa a fila e fecha apenas a ligação saturada com OUTPUT_OVERFLOW. Uma mensagem inválida de saída não fecha uma ligação saudável.

`Listener.connectionOpen`, `message` e `connectionClosed` executam sequencialmente no leitor da mesma ligação; fecho tem razão explícita e evento único. Ligações diferentes produzem callbacks em paralelo. Callbacks e continuations síncronas dos futuros de dial/escrita devem terminar rapidamente, publicando no futuro executor do nó sem esperar por ACK ou por filas cheias. RuntimeException em open/message fecha a ligação com CALLBACK_ERROR; exceção no callback de fecho é isolada. EOF limpo, truncatura, protocolo e I/O têm razões distintas. Não se envia ERROR automaticamente sem contexto seguro.

`Options` limita queueCapacity a 1–256 e maxConnections a 1–64 (defaults 256/64). Reservas incluem dials e permanecem até ambos os workers I/O terminarem. Um worker accept, um por dial pendente e dois por ligação; threads virtuais Java 21 sem fila de executor ilimitada. `connectionCount()` conta reservas pendentes/em terminação; `queuedMessages()` devolve profundidade da fila. Cada frame tem até 65540 bytes com prefixo; existe ainda um frame em escrita e serializações concorrentes dos chamadores. São limites de frames, sem medição de consumo máximo de memória.

`close()` fecha listener/sockets, limpa filas e interrompe workers. Chamador externo aguarda um deadline global default de 3 s; timeout lança erro explícito se um callback bloquear. Chamado por callback, só inicia shutdown para evitar joins circulares. `awaitTermination(duration)` externo confirma terminação. Close é idempotente, sem acesso a bootstrap. `Connection.close()` solicita fecho local e notificação assíncrona. Atenção: ACCEPTED seguido imediatamente de close não garante envio; o bootstrap do IMP-003 usa sendAndFlush para confirmar a escrita completa antes de fechar. requestClose inicia shutdown sem espera; close mantém a espera externa/atalho dos workers. As reservas continuam até ambos os workers terminarem.

Extensão local implementada em TASK-006 / IMP-003 / ADR-015: Connection.sendAndFlush(ControlMessage) devolve CompletableFuture<Void>, com sucesso no escritor após frame inteiro e flush. Partilha a fila de send e acompanha também o frame retirado/em escrita; fecho/overflow/I/O/shutdown terminam confirmações fora dos locks, antes de release. Cancelamento não promete desfazer bytes. Fila vazia não prova escrita completa e flush não prova entrega remota/ACK; send mantém a semântica anterior. O deadline total da consulta fecha o socket e termina pendências; não se cria timeout genérico por frame. [Walkthrough e incrementais](../memory-bank/bolts/002-overlay/implementation-walkthrough.md): 856 testes incrementais aprovados; [Test com clean verify/JDK21 e manual Codex/34 checks](../memory-bank/bolts/002-overlay/ddd-03-test-report.md) executados e Test aprovado, sem alteração da implementação. Luis repetiu em 2026-11-04T13:58:36Z–13:58:38Z, 34 checks/MANUAL_PASS/JAVA_EXIT=0, mesmo JAR; log pessoal separado do agente. Revisão final atribuída a Waheed confirmada pelo utilizador e versão revista integrada em main; TASK-006 DONE, bolt 002-overlay complete.

BootstrapServer(NodeConfiguration) é serviço embutível com localAddress()/close(), validando antes de bind e normalizando lexicalmente hosts sem DNS do pedido. Só REGISTER, uma decisão por conexão, grafo imutável/instâncias zero/sem lease. Core serial/contextos limitados, timers canceláveis e shutdown com budget global. Composição CLI/HELLO continua no IMP-005/004, sem processos overlay completos demonstrados.

A assinatura conceptual `sendControl(neighborId, message)` depende do mapa futuro de vizinhos; nesta tarefa o envio usa Connection diretamente. Sem handshake, autorização, retries, CLI ou processos JVM independentes demonstrados. Os testes usam TCP real dentro da JVM de testes. Contrato bootstrap/NeighborList corrigido por ADR-013 preservado. [V-005](../experiments/task-005-transport-validation.md).

## 4. Mensagens de controlo v1

Os números são fixados por este contrato. Campos do envelope não são repetidos nos payloads. Respostas preservam requestId do pedido; mensagens periódicas usam um UUID novo.

| type | Nome | Payload por ordem / efeito |
|---:|---|---|
| 1 | REGISTER | Endpoint local; pedido de consulta, valida identidade/endpoint/papel contra configuração sem guardar registo vivo |
| 2 | REGISTER_OK | apenas lista Endpoint dos vizinhos configurados, todos com instanceId zero; sem lease ou disponibilidade |
| 3 | Retirado/reservado | rejeitar como INVALID_MESSAGE; não implementar renovação de registo |
| 4 | NODE_LEAVE | reason u8 (0 normal, 1 erro); notifica exclusivamente vizinhos diretos, nunca bootstrap |
| 5 | HELLO | Endpoint local + supportedMask u32 + requiredMask u32, ambos3; identidade/endpoint/grafo/instância/iniciador validados |
| 6 | HELLO_OK | selectedMask u32=3; confirma o contrato obrigatório após as barreiras de handshake/flush |
| 7 | PROBE_PING | probeId i64 |
| 8 | PROBE_PONG | probeId i64, eco da sonda; RTT calculado com relógio local |
| 9 | STREAM_ANNOUNCE | StreamInfo, announceSeq i64, costMicros i64, path lista nodeId; path termina no sender |
| 10 | STREAM_WITHDRAW | streamId UUID, serverEpoch UUID, announceSeq i64; invalida candidato do sender, sem eliminar alternativas de outros vizinhos |
| 11 | ACTIVATE | streamId UUID, serverEpoch UUID, subscriptionId UUID, revision i64, leaseMs u32, expectedPath lista nodeId; path da fonte até ao sender |
| 12 | ACTIVATE_ACK | streamId UUID, serverEpoch UUID, subscriptionId UUID, revision i64, grantedLeaseMs u32 |
| 13 | DEACTIVATE | streamId UUID, serverEpoch UUID, subscriptionId UUID, revision i64 |
| 14 | SUBSCRIPTION_RENEW | mesmos campos de ACTIVATE; revalida prefixo/epoch e prolonga lease, respondendo com ACTIVATE_ACK |
| 15 | ROUTE_TRACE | streamId UUID, serverEpoch UUID, traceId UUID, ttl u8, visited lista nodeId; encaminhado a montante conforme upstream selecionado |
| 16 | TRACE_RESULT | streamId UUID, traceId UUID, visited lista nodeId; resposta pelo caminho inverso do pedido |
| 17 | ERROR | code u16, relatedType u8, detail string; correlacionado por requestId |
| 18 | DISCOVERY_QUERY | helloRequestId UUID, recipientId string, recipientInstance UUID; só sessão ACTIVE_DISCOVERY |
| 19 | DISCOVERY_SNAPSHOT | campos da QUERY + generation u64 positiva + count u16 (0..63) e endpoints diretos; cap extra 32768 |
| 20 | REPAIR_HELLO | payload Hello comum, máscaras3; admissão reparadora cooperativa ADR-035, mesma conexão/ACK6 |

Bootstrap usa uma conexão TCP curta **v2** por consulta inicial: REGISTER → REGISTER_OK ou ERROR, seguido de fecho após envio completo. O requerente usa os endpoints configurados devolvidos para falar diretamente com os vizinhos. Falhas antes de obter resposta permitem retry limitado por tentativa; depois do sucesso não existem renovação, consultas periódicas, heartbeats ou NODE_LEAVE para bootstrap. Consultas repetidas não alteram a configuração; IDs duplicados/instâncias e saídas são geridos entre vizinhos. O handler de bootstrap só aceita REGISTER e responde da configuração, mesmo que os vizinhos estejam offline. O codec comum pode representar outras mensagens; isso não autoriza o handler de bootstrap a processá-las como operações suas.

O transporte de vizinhos mantém conexão full-duplex persistente. Handshake precede as mensagens de aplicação e descoberta; 3 continua retirado. TYPE desconhecido ou versão diferente fecha ligação após ERROR se for seguro responder. TYPE do envelope só admite1,2 e4–20, sempre version=2; relatedType no payload ERROR é o octeto bruto do tipo que falhou, podendo conter um valor desconhecido. reason em NODE_LEAVE só admite 0/1 e code em ERROR só admite 1–12. Um decoder rejeita formato, limites e valores enumerados inválidos; autorização do vizinho, correspondência HELLO/envelope, frescura, caminhos e subscrições são verificações de contexto nos componentes responsáveis. Uma fixture rejeitada não obriga a enviar ERROR quando o envelope não é seguro para resposta.

STREAM_ANNOUNCE de uma fonte tem path=[serverId], custo=0 e sequência estritamente crescente por stream/epoch. Cada relay publica o seu path e custo acumulado; o recetor acrescenta-se antes de guardar/reenviar. Epoch muda a cada arranque do SERVER e coincide com sessionId dos datagramas. Ao ver nova época confirmada por anúncios de caminhos válidos, retirar a antiga até expirar o horizonte; não aceitar regresso a uma época retirada por anúncio atrasado.

ACTIVATE do cliente C para P leva path=[S,...,P,C]. P retira o último ID, verifica prefixo igual ao seu selecionado e regista a procura de C. Se já está ACTIVE com esse prefixo/epoch, confirma imediatamente; caso contrário ativa o seu upstream com subscriptionId própria. O ACK só é propagado para os filhos pendentes após confirmação a montante. Um ERROR que vem de montante é correlacionado ao pedido local, limpa PENDING e é traduzido para os requestId dos filhos pendentes. Nenhuma thread bloqueia à espera do ACK.

Renovação ou cancelamento só pode alterar a subscrição da conexão/identidade autenticada pelo handshake local e com ID/revisão correspondentes; isto é validação de consistência, não autenticação criptográfica. Após reconexão renegociar subscrições. Pedidos expirados ou cancelados ignoram ACK atrasado. Prazo esgotado permite nova tentativa com outro candidato/caminho atualizado.

Erros: 1 INVALID_MESSAGE; 2 UNSUPPORTED_VERSION; 3 UNAUTHORIZED_NEIGHBOR; 4 DUPLICATE_ID; 5 UNKNOWN_STREAM; 6 NO_ROUTE; 7 PATH_CHANGED; 8 LOOP_DETECTED; 9 STALE_REVISION; 10 TIMEOUT; 11 RESOURCE_LIMIT; 12 SOURCE_UNAVAILABLE. Não enviar paths de ficheiros locais ou stack traces ao vizinho.

## 5. UDP: cabeçalho e fragmentação

Formato próprio v1; **não é RTP**, não usa multicast IP e não assume compatibilidade com players externos. Cada datagrama tem cabeçalho fixo de 64 bytes em big-endian:

| Offset | Bytes | Campo |
|---:|---:|---|
| 0 | 4 | magic ASCII OTT1 |
| 4 | 1 | version=1 |
| 5 | 1 | flags=0, bits reservados rejeitados |
| 6 | 2 | headerLength=64 |
| 8 | 16 | streamId UUID |
| 24 | 16 | sessionId UUID = serverEpoch |
| 40 | 8 | frameSeq i64, começa em 0, cresce por frame |
| 48 | 8 | mediaTimeUs i64, relativo à timeline da fonte |
| 56 | 4 | frameLength u32, 1..2097152 |
| 60 | 2 | fragmentIndex u16, começa em 0 |
| 62 | 2 | fragmentCount u16, 1..1847 |
| 64 | variável | payload, 1..1136 bytes |

fragmentCount = ceil(frameLength/1136); cada fragmento exceto o último tem 1136 bytes, último tem o resto não nulo. O datagrama é no máximo 1200 bytes de aplicação. Não contar IP/UDP nesses 1200; verificar MTU efetivo da bancada; se incompatível, documentar o gate e propor revisão do contrato/fixtures por ADR, sem reduzir silenciosamente o fragmento v1 por nó. O relay reenvia os mesmos bytes sem alterar sequência, stream ou origem temporal.

Aceitação: endpoint UDP recebido coincide com HELLO do upstream confirmado; stream/epoch ativas; índice, tamanho, magic e versão válidos. Metadados são consistentes durante a montagem. Duplicados são ignorados. Frame incompleto ao deadline é descartado; não há retransmissão. A janela dedup de 512 frames é limitada, rejeita frames mais antigos que a janela e não renova leases. Nenhum datagrama por si só cria ou ativa rota.

### Caminho de dados UDP em IMP-020 (contrato documental aprovado; Implement não autorizado)

`UdpTransport` é uma porta separada do transporte TCP de controlo. Cada nó
overlay liga o socket UDP a `advertised.host:data.port`, recebe endpoint remoto
e região de bytes do datagrama e oferece envio não bloqueante. O callback de
ingress não decide autorização nem altera routing; o ciclo de vida da porta é
gerido pela composição de `OttApplication`. `Transport.java` permanece TCP-only
e fora do âmbito de alteração.

`StreamForwarder` consome `OverlayNode.routingSnapshot()` e
`RoutingService.Snapshot.forwarding`, usando a `Route.Confirmation`/sessão
publicada como autoridade read-only. É a última vista publicada pelo owner,
não uma chamada síncrona ao owner por datagrama. A origem SERVER usa
`StreamingServer.FramePort` para injeção local explícita, sem fingir endpoint
UDP remoto. O forwarder valida OTT1, endpoint/sessão upstream, stream/epoch,
deduplicação e destinos antes de entrega local ou fan-out; o relay preserva
todos os bytes OTT1.

Para cada sessão downstream confirmada existe uma FIFO egress agregada,
partilhada por todas as streams que usam essa sessão. A capacidade total é
`video.egress.capacity` (1..256), sem multiplicação por stream. Quando cheia,
remover o item globalmente mais antigo por ordem de admissão,
independentemente do `streamId`, e admitir o mais recente. O descarte conta
para a stream do item removido. Uma fila/saída não pode bloquear controlo TCP
ou o progresso de outras saídas. Esta política resolve Q-C-51; não introduz
configuração nem muda wire/caps.

Este contrato normativo define o alvo de IMP-020, não uma afirmação de que
`UdpTransport` ou a integração estejam já implementados. A prova de produção
e os limites de teste estão em [IMP-020](../add.md#imp-020) e [V-021](09-TESTING-STRATEGY.md#v-021--reencaminhar-e-replicar-datagramas-pela-árvore-ativa).

mediaTimeUs não é horário UTC e não permite medir atraso unidirecional entre máquinas sem outra referência de relógio. Ao repetir o ficheiro, manter sequência e timeline monotónicas. Antes de atingir Long.MAX_VALUE reiniciar sessão de forma explícita com nova época. Não prometer continuidade por EOF quando loop=false; notificar indisponibilidade da origem e preservar os outros fluxos.

## 6. Contratos internos

| Interface conceptual | Entrada / saída | Garantia |
|---|---|---|
| ConfigurationLoader.load(path, role) | propriedades → NodeConfiguration ou ConfigurationException com problems | implementado na TASK-003, sem efeitos de rede |
| ConfigurationLoader.loadDeployment(paths) | perfis completos → lista imutável ou problemas agregados | implementado na TASK-003; verifica grafo, endpoints, contacto bootstrap e unicidade global dos UUID |
| MessageCodec.read/write e encode/decode | ControlMessage ↔ frame binário v1 | implementado na TASK-004; framing, EOF, UTF-8 e limites, sem sockets |
| Connection.send(message), Transport.connect(remote) | SendResult; CompletableFuture de dial | TASK-005 implementada; framing/backpressure, sem ACK; associação a neighborId em TASK-007 |
| NeighborManager.snapshot() | nenhum → vizinhos imutáveis | não expor mapas mutáveis |
| NetworkMonitor.onPong(id, now) | sonda correlacionada → atualização de métrica/evento | relógio monotónico do emissor |
| RoutingService.onAnnouncement/activate/deactivate | evento → novo estado + mensagens | executado no proprietário serial do estado |
| OverlayNode.routingSnapshot() → RoutingService.Snapshot.forwarding | mapa imutável de `StreamKey` → `Route.Confirmation` | API real; última vista publicada pelo owner, read-only |
| UdpTransport (IMP-020) | datagrama + endpoint remoto / envio não bloqueante | nova porta planeada; socket exclusivo de vídeo ligado a advertised.host:data.port |
| StreamForwarder.accept(datagram, sourceEndpoint) | datagrama → envios/local delivery/descartes | nova integração planeada; valida OTT1/endpoint/snapshot e não descodifica JPEG |
| VideoSource.nextFrame() | → JPEG válido ou EOF/erro | formato real confirmado; limite antes de alocação |
| FrameAssembler.accept(fragment, now) | → frame completo ou nenhum | armazenamento limitado e timeout |
| VideoPlayer.showFrame(image) | imagem pronta → atualização visual | executa atualização Swing no EDT |

As APIs de configuração, codec OTT1, snapshot de routing, `FramePort` e
transporte TCP já existem. `UdpTransport` e a integração de `StreamForwarder`
são trabalho futuro de IMP-020; a presença neste contrato não significa
implementação. Não alterar `Transport.java`.

## 7. Perfil de ficheiro MJPEG confirmado na TASK-002

O recurso docente movie.Mjpeg usa registos consecutivos: exatamente cinco bytes ASCII de dígitos decimais (0–9), com zeros à esquerda quando necessário e sem newline/separador, que indicam o tamanho L, seguidos de exatamente L bytes JPEG. O tamanho não inclui os cinco bytes do prefixo. Exemplo real: os primeiros bytes são 30 36 30 31 34, texto 06014, seguidos de 6014 bytes JPEG; o segundo registo começa no offset 6019. Não é MP4, AVI, multipart HTTP ou uma sequência de JPEG sem prefixos.

EOF é limpo apenas entre registos. Prefixo parcial, caractere não decimal, comprimento zero ou JPEG truncado são erros. Neste perfil, L está entre 1 e 99999; o limite efetivo da fonte é o menor entre 99999, maxFrameBytes configurado e o máximo de 2 MiB do protocolo UDP. O limite UDP continua a servir outros tamanhos sintéticos nos testes de fragmentação; não altera a capacidade de cinco dígitos do ficheiro adotado. FPS não está codificado no ficheiro: continua a vir da configuração. O exemplo Java docente usa período de 100 ms (10 FPS), valor observado e não requisito obrigatório.

A TASK-020 implementará o leitor robusto e validará descodificação JPEG; nesta tarefa houve apenas inspeção dos bytes e dos exemplos, sem copiar/implementar o leitor. Hashes, conteúdos identificados, proveniência e gates estão no [registo V-002](../experiments/task-002-contract-review.md). Referências binárias/hexadecimais de controlo e UDP: [fixtures](../Projeto/src/test/resources/protocol/README.md).


## 8. Parametrização e falha exclusiva UDP

Resposta 2A: chaves/defaults/papéis/relações de RuntimeConfiguration estão no
[ADD, secção 6.3](../add.md). A carga offline mantém defaults dos perfis atuais
e valida antes de sockets. Não muda os bytes v1 ou a semântica de send.

Resposta 3B / ADR-025: deteção automática continua a usar TCP/sondas. Bloqueio
apenas de UDP com controlo saudável não garante troca de parent/recuperação.
O teste deve documentar interrupção/counters e essa limitação sem criar watchdog.

## Estado incremental de NeighborManager — IMP-004

Implementação local preparada, ainda sujeita ao checkpoint Implement.
`NeighborManager(NodeConfiguration, UUID, Observer)` fornece `start()`,
`snapshot()`, `diagnostics()`, `send(Session, ControlMessage)`, `disconnect(Session)`,
`requestClose()`, `awaitTermination(Duration)` e `close()`. O construtor com
`SerialOwner` permite partilhar o dono serial do nó. Eventos tipados incluem
NeighborUp/NeighborDown/Received/Diagnostic; snapshots contêm Session imutável.
READY confirma a instalação da lista, sem prometer todos os peers online.
ERROR ACTIVE é entregue intacto ao consumidor; envio ACCEPTED só enfileira.
[Implement e limites](../memory-bank/bolts/003-overlay/implementation-walkthrough.md).
As referências anteriores a HELLO por implementar são históricas; CLI continua
por implementar. Formatos v1 não foram alterados. Test/manual/revisão final e
integração permanecem pendentes; não se declara API aprovada ou serviço entregue.

## IMP-004 — Test preparado, aceitação pendente

Implement aprovado explicitamente pelo utilizador; [relatório Test](../memory-bank/bolts/003-overlay/ddd-03-test-report.md)
preparado em 2026-11-10T16:26:35Z. Clean verify atual: 903 testes (47 de vizinhança),
zero falhas/erros/ignorados. Manual interativo executado pelo agente Codex no
JAR verificado: 49 CHECK_PASS, MANUAL_PASS/CLEANUP_COMPLETE, saída Java 0.
XML/JAR/hash/perfis/log e instruções de repetição pessoal preservados em
experiments/construction/003-overlay/. Código aprovado e ferramentas intactos
durante Test. V-007/D01–D22 têm consolidação técnica local, com limites explícitos.
Q-C-08 continua aberta: V-ADD reprovado com três erros, sem alteração de ferramentas
ou redução do alcance. Test ainda não aprovado; revisão final humana e integração
pendentes. TASK/bolt/história/unidade permanecem em progresso, sem implemented=true,
commits/push/fecho ou GUI/CORE presumidos.

## Estado atual — IMP-004 fechado

Registo documental em 2026-11-10T17:12:15Z.
IMP-004/003-overlay/TASK-007 fechado documentalmente por autorização explícita
do utilizador. Integração local comprovada em main: `8db7b78`
(`8db7b78950e444f3c2917844617be4b9b236ec0f`), com 145 caminhos e hashes conferidos.
Test aprovado: clean verify/903 testes, manual humano Francisco/49 checks/Java 0
confirmado pelo utilizador, V-ADD aprovado; revisão final de Denji aprovada sem
alterações pendentes. Q-C-08 resolvida e limitada a patch/evidência na integração.
Bolt complete; história complete/implemented=true; TASK-007 DONE. A unidade
002-overlay mantém in-progress: 020-overlay e 004-overlay continuam planned,
sem início de outro IMP. Fecho documental sem alteração Java ou repetição do manual.
Sem push ou alegação de integração remota/entrega do projeto.

[Fecho documental](../memory-bank/bolts/003-overlay/closure-walkthrough.md). As referências anteriores a estados
pendentes são históricas; não descrevem o estado atual. Não se promovem
requisitos globais, PHASE-02, unidade ou intent a concluídos por este fecho.

## IMP-005 — extensão lifecycle planeada (Q-C-09)

Model aceite e exceção de âmbito autorizada explicitamente pelo utilizador;
Plan ainda por aprovar. Contrato futuro, sem Java alterado:
`NeighborManager.requestShutdown(int reason, Duration remainingBudget)` devolve
`CompletionStage<ShutdownReport>`; reason v1 0/1. Relatório imutável com tentativas
por Session e resultado LOCAL_WRITE_CONFIRMED/WRITE_FAILED/TIMED_OUT/ABORTED,
mais notificationTimedOut. Sucesso confirma apenas write+flush local, nunca ACK.

O primeiro pedido fecha admissão de comandos/retries; no owner captura apenas
sessões diretas ACTIVE correntes, revalidando connectionId e instanceId. Nunca
envia para bootstrap/handshakes/sessões obsoletas nem cria outro transporte.
Notificação paralela limitada ao budget restante global, com reserva para cleanup;
falha/timeout obrigam a fechar. Repetições não renovam prazo nem repetem envios.
requestClose imediato preempta drenagem; awaitTermination físico continua separado,
fora do owner. send de aplicação mantém filtro 7–17 e semântica existente.

Exceção autorizada: NeighborManager.java e novo NeighborManagerLifecycleTest.java
somam-se aos três ficheiros de IMP-005. Não reabre nem altera o fecho histórico de
IMP-004; testes D01–D22 preservados. Sem nova ADR/política/bytes/caps/dependências.
[Plan completo](../memory-bank/bolts/020-overlay/implementation-plan.md), incluindo
assinaturas, validações, orçamento, I/O e L01–L12/M01–M18. A operação não existe
ainda na implementação; Q-C-09 resolve a decisão de âmbito, não comprova execução.

## IMP-005 — interfaces introduzidas, comportamento pendente

Plan aprovado explicitamente, incluindo Q-C-10/11/12. A assinatura requestShutdown
com ShutdownReport/LeaveAttempt/LeaveOutcome já foi acrescentada; a operação
lança UnsupportedOperationException até à autorização de implementar comportamento.
OttApplication e OverlayNode têm igualmente contratos/stubs sem serviços ativos.
Não confundir compilação das interfaces com API funcional ou validação V-008.
send() e todos os restantes comportamentos históricos de NeighborManager foram
preservados. O checkpoint interfaces/testes vermelhos precede a implementação.

## IMP-005 — comportamento de Implement preparado

Registo em 2026-11-10T18:16:24Z, sujeito ao checkpoint Implement. A autorização posterior às
interfaces permitiu implementar o Plan nos cinco ficheiros. As descrições anteriores
de stubs/contrato futuro são históricas; requestShutdown já implementa Q-C-09/10,
com relatório limitado a 63 sessões e escrita local best effort. requestClose
continua imediato e preempta drenagem; close depois de um aviso não renova o budget.
send() de aplicação é idêntico à base. Sem alteração de bytes, caps ou transportes.

OttApplication parse/run/main concretizam Q-C-11/12. O main possui canais dos
descritores da consola, fecha-os diretamente e verifica joins físicos; run com
streams emprestados não assume ownership desses streams. A vista ExecutionResult
é interna para observar joins nos testes, sem comando público adicional.
OverlayNode cria um owner, empresta-o ao manager e aguarda a sua terminação fora
do owner; close em callback só solicita paragem. failure() expõe falha local
observada como Optional. Bootstrap conserva o seu lifecycle existente,
sem membership ou exposição de UUID wire fictício.

Regressão de Implement: 979 testes, zero falhas/erros/ignorados, incluindo TCP e
subprocessos reais. Não é clean verify/Test aprovado nem manual humano.
[Walkthrough](../memory-bank/bolts/020-overlay/implementation-walkthrough.md) e
[oráculos](../memory-bank/bolts/020-overlay/implement-oracles.md). Sem fecho,
commits/push ou integração presumida.

## IMP-005 — coerência do resultado terminal

Correção registada em 2026-11-10T18:39:44Z, sujeita à aprovação de Implement. A mensagem
SHUTDOWN node=... phase=closing-output assinala apenas progresso de cleanup,
sem declarar STOPPED ou exit. O código final é o devolvido por ExecutionResult/run
e usado pelo main como status do processo, depois de conhecer o resultado do
writer. Não se exige um log final depois de fechar stdout/stderr. Falha ou
timeout do writer pode determinar 3, conservando o budget global restante.
Dois testes de regressão dirigidos cobrem falha e bloqueio precisamente nessa
fase, após serviço terminado com sucesso; regressão atual de 981 testes passou.
Test/clean verify/manual humano/revisão final Waheed/integração continuam pendentes.

## EXTRA-01 — Contrato OTD1 proposto

> Histórico: transporte suspenso pelo utilizador. Proposta atual em
> [contrato v2 no controlo](#extra-01-control-v2); não implementar OTD1 separado.

**Estado: Design/Q-C-17 aprovados; contrato em revisão ADR, G-EXTRA-ADR pendente.**
Aprovação de Design registada em 2026-11-11T13:38:55Z. ADR-033 continua Proposta;
[revisão ADR](../memory-bank/bolts/034-overlay-extra/adr-review.md) e aprovação
formal dos contratos afetados ainda necessárias antes de Implement.
[Design IMP-034](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md)
contém a sequência binária completa e os oráculos D01–D12.
[Q-C-17](construction-duvidas.md#q-c-17--design-da-descoberta-extra-proposta).

| Serviço | Endereço e mensagens |
|---|---|
| Controlo base | TCP/controlPort, 16 tipos v1 existentes, código 3 rejeitado, framing 37..65536. |
| Dados | UDP/dataPort, OTT1 inalterado (64 bytes de cabeçalho, total <=1200). |
| Descoberta extra | TCP/dataPort, listener separado, apenas OTD1 v1. Desativado por default. |

Uma ligação de descoberta realiza QUERY=1 → SNAPSHOT=2 → flush completo → EOF.
Não é uma nova ligação overlay, não tem ERROR e não transporta routing/vídeo.
Framing big-endian u32 bodyLength, corpo 76..32768, magic ASCII OTD1, version=1,
kind explícito, queryId UUID, helloRequestId UUID e identidades/instâncias dos
extremos. SNAPSHOT acrescenta generation u64 positiva, count u16 até 63 e
endpoints dos vizinhos diretos ACTIVE. Cada endpoint contém nodeId, UUID
observado, host lexical, controlPort, dataPort e role com código explícito.
Não enviar cache aprendida como adjacência. Não acrescentar campos ao HELLO,
REGISTER_OK ou datagrama UDP, nem escolher codec por bytes numa sessão base.

QUERY exige sessão ACTIVE atual; SNAPSHOT exige também consulta/canal correntes.
O token do HELLO é comum aos dois extremos; connectionId é comparado apenas
localmente. Sem sessão/correlação, ou com versão/tipo/comprimento inválidos,
fechar o canal extra sem resposta. O extra não autentica criptograficamente
anunciantes ou candidatos e não autoriza por IP remoto. Não há fallback ao
bootstrap nem à porta de controlo se o extra do vizinho estiver indisponível.
Se dataPort=controlPort no endpoint remoto, ou o TCP alvo coincide com algum
controlo/bootstrap conhecido, não abrir a consulta. O perfil base mantém-se
válido; só o extra desse vizinho fica indisponível.

Proposta fixa: TTL local 60 s desde a QUERY, cache 128 IDs/quatro fontes, geração
crescente por sessão e filtragem de self/IDs configurados/conflitos. Fontes
retiradas conservam claims até expirar; callbacks antigos não os renovam.
Conflitos de endpoint/papel e colisões entre IDs tornam candidatos indisponíveis.
Elegibilidade de refresh 5 s, teto global 4 queries/s, entrada 1/s por sessão,
30 s de pausa após falha; todos os detalhes e limites físicos estão no Design.

extra.discovery.enabled opt-in só nos três papéis overlay; conservar os dois
construtores anteriores de NodeConfiguration. Recursos TCP comuns com C<=64,
no máximo quatro canais/dials extra (2+2), fila de um frame mais o frame em escrita.
Estado no owner serial partilhado; resolver/bind fora dele, limitados e observados
até terminação física. Flush não é ACK e cancelamento não prova terminação.
Shutdown usa o prazo global restante, sem joins no owner nem callbacks sob locks.

OverlayNode terá consulta assíncrona limitada da cache; não é uma tabela de
rotas, um comando CLI novo ou prova de reparação. IMP-035 precisa de contrato
próprio para intenção/admissão de arestas aprendidas, com aprovação do gate.
V-033 cobre aprendizagem; V-034 cobre reparação. Nenhum deles foi executado.

### Alcance da revisão ADR do contrato OTD1

As consultas OTD1 podem ser iniciadas por qualquer extremo de uma sessão
base ACTIVE; não criam outra sessão vizinha de controlo nem mudam a regra
do menor nodeId dessa sessão. RESOURCE_LIMIT/EXTRA_UNAVAILABLE são razões
locais da descoberta, não novas mensagens/códigos v1 enviados pela extensão.
A configuração mantém a lista base das ADR-010/016, com a única chave extra
explicitamente definida na ADR-033. DNS/bind usam o serviço físico comum
existente (um worker, até 65 jobs totais; até dois da descoberta dentro desse
limite). As demais capacidades e escolhas aprovadas do Design mantêm-se.
[Conferência dos contratos e recursos](../memory-bank/bolts/034-overlay-extra/adr-review.md).

<a id="extra-01-control-v2"></a>
## EXTRA-01 — Contrato v2 único no controlo (proposto)

G-EXTRA-ADR satisfeito para IMP-034; [Design completo](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md)
e [revisão ADR-034](../memory-bank/bolts/034-overlay-extra/adr-034-review.md)
estão aprovados. OTD1 e a mistura TCP v1/v2 são históricos, arquivados.
Implement pronto para revisão, sem autorização inferida para Test/fecho.

Todo o TCP é v2: bootstrap REGISTER/REGISTER_OK/ERROR, handshake, mensagens
normais e descoberta. Um enum MessageType, 19 tipos explícitos (1,2,4..20),
código 3 rejeitado. Um ControlMessage, um MessageCodec, um parser de framing/
strings/UUIDs/endpoints/buffer; mesmas APIs encode/decode/read/write agora v2.
Não criar ControlFrame, CodecPolicy, FrameListener, decoder legado ou fallback.
DiscoveryMessage só representa payloads; eventual DiscoveryCodec é helper
interno de payload, sem framing/codec operacional autónomo.

Version!=2 é UNSUPPORTED_VERSION, sem interpretar o payload v1. Toda resposta
emitida, incluindo ERROR, é v2; responder apenas quando envelope/contexto são
seguros e correlacionados, nunca ERROR a ERROR. Bootstrap mantém grafo imutável,
instâncias zero em REGISTER_OK e resposta completa antes de EOF, sem operações
de descoberta extra. A migração não altera a política do bootstrap (ADR-013/015).

Framing u32/body 37..65536, UTF-8 estrito e hard caps preservados. HELLO contém
HELLO5/REPAIR_HELLO20: Endpoint + supportedMask/requiredMask u32, ambos3, bits reservados zero;
HELLO_OK selectedMask u32=3. Corpo HELLO 72..386 e ACK 41..72. Todos os nós
overlay exigem esta capacidade, versão/identidade/endpoint/grafo/instância/
requestId/iniciador/flush válidos antes de NeighborUp. Não há modo base.

QUERY/SNAPSHOT usam o envelope único v2 e payload helloRequestId UUID,
recipientId string e recipientInstance UUID. SNAPSHOT acrescenta generation
positiva 1..Long.MAX_VALUE, count 0..63 e endpoints diretos; sem hearsay/TTL
remoto. QUERY 72..134, SNAPSHOT até 19674, cap adicional extra <=32768.

## Rejeição local e recuperação de conteúdo no contrato v2

Inputs inválidos de versão/identidade/endpoint/capacidade rejeitam apenas a
tentativa/handle. Sem NeighborUp, FAILED global, node.failure(), FATAL, fim da
CLI ou fecho de sessões saudáveis. Estado por peer configurado limitado (<=63),
enum/motivos/escalares, sem payload/histórico ilimitado; uma tentativa e um retry
por peer, menor ID iniciador, backoff/jitter/deadlines e reservas físicas C<=64
existentes. Ausência temporária/EOF/timeout não prova incompatibilidade;
conservar último motivo confirmado separado do resultado atual. Apenas handshake
válido v2 restaura ACTIVE_DISCOVERY. D11a mantém A ACTIVE/CLI/descoberta úteis
enquanto B é rejeitado. READY local não prova todas as arestas confirmadas.

FIFO única Q+inFlight/writer comum; descoberta só entra atomicamente com duas
posições livres e nenhum extra enfileirado. Margem M=1, quota E(Q)=min(1,max(0,Q-1)),
no máximo um extra enfileirado e um em escrita por ligação e quatro tickets
globais até terminação física. A transição take→inFlight continua cobrada.
BACKPRESSURED não fecha controlo nem cria fila de retry. Mensagens normais v2
conservam a política de overflow. Margem não promete bursts/latência arbitrários.

readFrame, no mesmo parser operacional, devolve FrameRead.Decoded(ControlMessage)
ou RejectedExtraContent(ExtraEnvelope, ContentRejection). O resultado inválido
retém só envelope/correlação legíveis e enum de motivo, sem corpo/lista parcial.
Transport.Listener recebe ControlMessage; callback adicional publica rejeição
no owner, que compara runToken/connectionId/instanceId/queryId/token e identidade
antes de a classificar recuperável. Não há parser alternativo por versão.

Um anúncio completo/delimitado de sessão atual pode ser rejeitado atomicamente
por geração/IDs/role/endpoint/UTF-8 de candidato/count/bytes excedentes inválidos,
sem alterar cache/watermark/TTL. Mensagem normal v2 seguinte é entregue no mesmo
TCP. Comprimento inválido, truncamento, versão/tipo/código 3 ou identidade
ilegível/incompatível continuam terminais no handle afetado. Callback antigo não
fecha sessão nova. Nunca capturar EOF/framing como mero erro de conteúdo.

## Configuração, cache e shutdown preservados

Todo SERVER/RELAY/CLIENT, em cada loader/construtor/perfil, exige descoberta/Q>=2
antes de sockets/owner/workers. Ausência da antiga chave já exige, true é só
declaração redundante, false/vazio/inválido são erros agregados. BOOTSTRAP recusa
a chave como inaplicável e mantém Q=1 válido quando suportado, tal como transporte
genérico; ambos usam TCP v2, sem constituir modo base. Não criar API alternativa.

Cache 128 IDs x quatro fontes, TTL monotónico local 60 s desde QUERY admitida,
geração por sessão, proveniência e retenção após morte do anunciante preservados.
Owner serial partilhado, callbacks curtos, filas/timers físicos limitados e
shutdown global com prazo, sem liberar recursos pela mera conclusão de future.
UDP OTT1/version 1 de vídeo mantém bytes/caps e as 16 fixtures. IMP-034 aprende;
IMP-035 repara após falhas, com checkpoint próprio; routing/vídeo continuam depois.


<a id="extra-01-recovery-proposed"></a>
## EXTRA-01 B — reparação direta aprovada, Implement para revisão

ADR-035 Aceite por aprovação explícita registada em 2026-11-11T23:39:43Z;
G-EXTRA-ADR satisfeito para IMP-035. [Design](../memory-bank/bolts/035-overlay-extra/ddd-02-technical-design.md),
[ADR](../add.md#adr-035), [âmbito21](../memory-bank/bolts/035-overlay-extra/scope-change-proposal.md)
e [walkthrough](../memory-bank/bolts/035-overlay-extra/implementation-walkthrough.md).

O isolado inicia REPAIR_HELLO20 com payload Hello existente e qualquer ordem
nodeId. Destino cooperativo responde HELLO_OK6 no mesmo TCP sem cache recíproca.
Origem verifica cache/proveniência/TTL; destino valida identidade/endpoints/caps/
colisões/limites sem comprovar aprendizagem remota. HELLO5 conserva grafo e menor
iniciador. Só saídas pendentes sobrepostas elegem menor originator; ACTIVE é
preservada. Losers continuam cobrados até terminação física; barreira UNCLASSIFIED
não infere direção de opened antes da associação do dial.

Codec/versão2 comum, 19 tipos1/2/4..20, código3 rejeitado, máscaras3 obrigatórias
em5/20/6 sem fallback. Framing37..65536; corpo20 de72..386 e6 de41..72.
Snapshot19, cache,TTL e UDP OTT1 não mudam. 78 fixtures operacionais62TCP+16UDP;
quatro masks migradas,46TCP anteriores preservadas,12 novas independentes.
Nenhum contrato de JAR antigo é suportado operacionalmente.

20/6/ERROR usam FIFO/sendAndFlush normal; quotas/tickets extra só18/19. C≤64,
grau≤min(C,63), dinâmica≤min(C,16), admissões20 pendentes≤2, saída autónoma≤1.
Seleção só com zeroACTIVE, tick comum100ms, orçamento10s limitado ao TTL original,
DNS/dial com prazos separados e backoff existente. Shutdown usa prazo global.

ERROR mantém requestId/relatedType5/20/6 e identidade da sessão. D07e preservado
em sessões configuradas/reparadas: token/query/geração antigos não terminam query
nem provocam Down ou alteram cache/TTL. Aresta nova só é anunciada após Up.
RepairStarted regista record imutável de proveniência por seleção admitida;
recoveryStatus() é vista limitada, CLI recovery imprime uma linha limitada.

A implementação e fixtures foram exercitadas incrementalmente; ainda faltam
Test com clean verify, manual humano com mortes reais, revisão final e integração.


## IMP-007 — composição e monitorização: decisões aprovadas, Design proposto

Q-C-23 opção 1 e Q-C-24 aprovadas pelo utilizador nesta retoma. O
[Design](../memory-bank/bolts/005-rotas/ddd-02-technical-design.md) apresenta
assinaturas, records, política de falhas e oráculos; ainda aguarda aprovação.
Não existem APIs novas implementadas nesta etapa.

Exceção mínima aos três ficheiros monitoring do ADD: OverlayNode.java e novo
OverlayNodeMonitoringTest.java, com os caminhos completos na allowlist do Design.
Composição com o mesmo SerialOwner, NeighborManager e Session; nenhum transporte,
executor de estado ou comando CLI adicional. O tap recebe Up/Down/Received, trata
PROBE_PING/PONG e entrega todos os eventos originais uma vez e por ordem ao
observador existente, incluindo ERROR, Diagnostic e RepairStarted.

RTT monotónico local desde criação/admissão até tratamento do PONG, filas incluídas.
Reset completo para qualquer nova Session/connectionId mesmo instanceId; Up torna
a primeira sonda elegível, apenas uma pendência por sessão, sem bursts. PONG
preserva requestId e probeId; nenhum relógio remoto entra no cálculo. Sem amostra
não há custo zero confiável; EWMA mantém precisão e custo usa ceil mínimo 1.

Proposta de APIs: LinkMetrics imutável; NetworkMonitor com portas de controlo,
relógio/scheduler injetáveis, snapshot defensivo e requestClose/awaitTermination
separando término lógico de físico; OverlayNode.monitoringSnapshot(). Pending
existe antes de send: um PONG antecipado guarda apenas o instante local e só
produz amostra após ACCEPTED. Recusa descarta-o; callbacks antigos nunca alteram
sessões novas. CLOSED/OVERFLOW não contam como perda remota; INVALID_MESSAGE ou
falha inesperada de admissão são falhas locais observáveis e encerram normalmente
o nó. Recursos esgotados antes da admissão adiam a sonda sem penalizar o vizinho.

Limites propostos: N=min(63,maxConnections), B=min(eventsCapacity,2*N);
N entradas/pendências, B tickets físicos de send e um ticket reservado de close,
N pedidos lógicos de close, um PONG antecipado por pendência, dois trabalhos
físicos de timer no máximo e um wakeup enfileirado mais um em execução. Recursos
retirados logicamente continuam contados até término físico. Paragem fecha
admissão antes do graceful leave e partilha o prazo global original do nó, sem
renovação nem espera bloqueante no owner. Detalhes e testes no Design.

TCP operacional v2/19 tipos ativos/código 3 rejeitado e caps existentes preservados
(ADR-033/034/035); nenhuma propriedade de configuração altera wire ou hard caps.
Decisões da retoma cancelada não são tomadas como aprovação desta retoma.


## IMP-007 — Design aprovado; checkpoint ADR

Registo 2026-11-12T14:48:27Z: utilizador aprovou Design e allowlist exata dos cinco ficheiros.
Confirmou revisão de Fillmore do Design atual; não constitui revisão final do
código ainda não implementado. Q-C-23/24 preservadas. Análise ADR preparada para
aprovação, sem divergência/inviabilidade concreta identificada documentalmente;
reutiliza decisões aceites, sem ADR nova ou alteração de estado das existentes.
current_stage=adr; só Model/Design concluídos. Implement/Test não iniciados.
V-010, regressão atual, manual humano antes de aprovar Test, revisão final do
código e integração pendentes; sem gates externos adicionais. Sem Java, staging,
commits, push ou fecho. Relatório: memory-bank/bolts/005-rotas/adr-review.md.


### IMP-007 — Q-C-25: adaptação autorizada do peer de teste

Registo 2026-11-12T15:48:58.371559+00:00. Utilizador autorizou exclusivamente q-c-25-proposed.patch e
repetição da regressão em Implement. Sexto caminho: OttApplicationTest.java,
só o teste m06AndM08ActiveErrorIsObservedAndReconnectNeedsNoBootstrap. Primeira
PROBE_PING elegível no Up e FIFO existentes preservados; peer controlado responde
com PONG correlacionado antes de exigir NODE_LEAVE, limitado a8frames/2500ms.
Continua a exigir identidade v2 da nova Session, payload0 e saída0. Não modifica
contrato operacional, wire/caps ou decisões Q-C-23/24. Não é nova ADR ou revisão
final do código. Aplicação/hashes em experiments/construction/005-rotas/q-c-25-application.json.

Complemento q-c-25-discovery-proposed.patch igualmente autorizado e aplicado:
Query18 exige helloRequestId/recipientId/recipientInstance da Session nova e recebe
Snapshot19 vazio, requestId correlacionado e geração local crescente. Mantém
8frames/2500ms e as restantes exigências, sem aceitar mensagens arbitrárias.
Regressão04:1176/0falhas/0erros/0ignorados,exit0. Q-C-25 resolvida neste âmbito;
Implement/Test ainda por aprovar.


## IMP-008 — Design aprovado e checkpoint ADR

Registo 2026-11-13T16:41:04Z. Q-C-26 aprovada integralmente: capacidades e retenção no
[ADD6.1](../add.md#61-entidades-e-invariantes) e
[Design](../memory-bank/bolts/021-rotas/ddd-02-technical-design.md).
[Revisão ADR](../memory-bank/bolts/021-rotas/adr-review.md) preparada, para aprovação.
LinkMetrics.costMicros() fornece o custo opcional em µs já arredondado pelo monitor;
projetar nodeId/instanceId/connectionId para SessionKey e consumir o valor diretamente.
SUSPECT com amostra mantém o custo; ausência não é zero. O domínio não recalcula RTT.
Tabela cresce por admissão, sem máximos pré-alocados, cacheCapacity reutilizada ou
evição de histórico protegido. Snapshot de seleção não é forwarding confirmado.
A ponte de eventos de métricas para routing ainda não existe em OverlayNode;
composição futura requer checkpoint/âmbito próprio. Só Model/Design concluídos;
Implement/Test, V-011, regressão atual, manual offline, revisão final e integração
pendentes. Nenhuma alteração Java, teste executado ou ADR nova neste checkpoint.


## IMP-008 — domínio implementado para revisão, sem composição de rede

Registo 2026-11-13T17:18:48Z. [Walkthrough](../memory-bank/bolts/021-rotas/implementation-walkthrough.md):
RouteMetric/RouteCandidate/RouteState/Route/RoutingTable disponíveis nos seis
caminhos do IMP-008, conforme Design e Q-C-26 aprovados. Snapshot só de seleção,
sem parent confirmado ou destinos. Todos os métodos da tabela exigem o owner
serial do chamador; nenhuma thread, socket ou timer criado pelo domínio.
35 testes novos e regressão incremental1211/0/0/0 com JDK21; execução restrita
anterior preservada. Test/clean verify/manual humano/revisão final/integração
pendentes. RoutingService/OverlayNode e bytes operacionais preservados.


## IMP-008 — Test técnico, manual humano pendente

Registo 2026-11-13T17:43:51Z. [Relatório](../memory-bank/bolts/021-rotas/ddd-03-test-report.md):
clean verify JDK21:1211/0/0/0; novo JAR e35 testes do domínio confirmados, sem
alteração de fonte nesta etapa. Manual Codex43checks passou contra esse JAR;
[roteiro offline humano](../experiments/construction/021-rotas/manual-instructions.md)
preparado, execução humana não recebida. D22 parcial/Test por aprovar, revisão
final e integração pendentes. Sem composição de rede ou autorização de dados nova.

## IMP-009 — composição/API propostas, Design para revisão

Registo 2026-11-14T12:31:20Z. Q-C-28 Opção1 aprovada: ADD inclui OverlayNode.java e
OverlayNodeRoutingTest.java além dos quatro caminhos de routing/catálogo.
[Design secções2/5–8](../memory-bank/bolts/006-rotas/ddd-02-technical-design.md)
define assinaturas propostas: RoutingService partilha NeighborManager.SerialOwner,
recebe eventos de vizinhança e monitor, delega ControlPort.send no manager e
publica snapshot imutável. OverlayNode acrescenta routingSnapshot e factory de
teste, preservando construtores/observadores existentes. Não expor owner mutável.
requestClose não espera; awaitTermination exige terminação física no prazo global.
ANNOUNCE9/WITHDRAW10 mantêm codec/TCP v2/FIFO atuais. ACCEPTED só admite em fila;
retirada pendente precede anúncio novo. Callback antigo não confirma intenção nova;
recibo de admissão velha na sessão corrente pode exigir W antigo, sem mudar Root.
Q-C-29 concreta ainda para revisão; nenhum contrato operacional implementado ou
ADR nova aceite por esta proposta. CLI/trace/dados permanecem nos IMP seguintes.

## IMP-009 — Design aprovado e contratos reais conferidos na revisão ADR

Registo 2026-11-14T12:53:08Z. Q-C-29/30 aprovadas integralmente. [Revisão de assinaturas](../memory-bank/bolts/006-rotas/adr-review.md)
confirma NeighborManager.SerialOwner emprestado, send(Session,ControlMessage)
assíncrono, eventos de monitor e RoutingTable existentes. RoutingService,
StreamInfo/StreamCatalog de domínio e APIs novas do nó ainda não implementados.
StreamConfiguration não tem codec: oferta usa1/MJPEG, validado sem ler média.
Q-C-31 proposta: offer(false) por fila cheia inicia fecho real do owner;
Connection.send OVERFLOW já fecha a ligação afetada. Distinguir da recusa local
não terminal K/P/quota. Não prometer wake/retry numa execução/ligação encerrada
nem mudar contratos atuais por inferência. Estado lógico não prova terminação
física. Revisão ADR e Q-C-31 por aprovar;32 oráculos por executar, sem Implement.

## IMP-009 — APIs disponíveis no checkpoint Implement, Test pendente

Registo 2026-11-14T14:36:19Z. [Walkthrough e mapa de casos](../memory-bank/bolts/006-rotas/implementation-walkthrough.md).
RoutingService recebe owner/ControlPort/Observer e overload de relógio/Scheduler;
start/onNeighborEvent/onMetrics/setLocalAvailable são do owner. snapshot é imutável;
requestClose é lógico e awaitTermination aguarda físicos no orçamento. OverlayNode
preserva construtores anteriores, acrescenta factory de routing/routingSnapshot e
compõe eventos/métricas/fecho. STREAM_ANNOUNCE9/WITHDRAW10 mantêm codec/bytes TCPv2.
Q-C-31 aprovada: K/P/quota recusam localmente, OVERFLOW retira só a Session e
saturação do owner limpa por hooks. Callback antigo não renova TTL nem restaura
estado; admissão antiga ainda efetiva gera recibo/retirada limitada. Regressão
incremental1254/0/0/0,16 XML; não é clean verify nem aprovação Test. CLI/trace/dados
não foram antecipados; sem JAR novo ou manual humano deste incremento.

## IMP-009 — contratos validados tecnicamente, aceitação Test pendente

Registo 2026-11-14T15:24:36Z. [Test](../memory-bank/bolts/006-rotas/ddd-03-test-report.md):
clean verify JDK21:1256/0/0/0,16 XML; novo JAR/hash e manual público53 checks.
Inclui grafos controlados e cinco OverlayNode normais via TCP, fontes independentes,
bootstrap encerrado e terminação. O auxiliar captura snapshots que satisfazem
conjuntamente condições, sem presumir estabilidade entre duas leituras vivas.
Nenhuma API/byte/propriedade alterada nesta etapa. Manual humano e aprovação Test
não recebidos; revisão final Denji/integração pendentes, sem nova CLI/GUI/vídeo.

## IMP-009 — aceite e integrado localmente

Registo 2026-11-14T15:43:38Z. V-012/Test1256/0/0/0, manual humano Luis53 e revisão final Denji
confirmada aceites. Versão b7d74be5d9bad9fe7f598f29fa17188037647cf2 integrada em main; D32 cumprido e bolt006
complete. [Fecho](../memory-bank/bolts/006-rotas/closure-walkthrough.md).
Sem alteração de contrato/código após Test; CLI/trace/ativação de dados permanecem
nos próximos IMP, não iniciados. Unidade003-rotas/PHASE-03 continuam em progresso.


## IMP-010 — Plan/Q-C-32/33 aprovados; interfaces em Implement

Registo 2026-11-14T16:24:54Z. Plan e opções1 de Q-C-32/33 aprovados explicitamente pelo utilizador nesta sessão.
Extensão exclusivamente a OverlayNode.java para delegação mínima requestTrace(UUID).
TTL inicial32 incluindo iniciador; TTL_EXHAUSTED via TIMEOUT10/relatedType15;
prazo local3000ms; correlação/retorno por Sessions completas guardadas;
TraceTicket consultável, limites físicos/CLI do Plan aprovados. Concretizações
locais aprovadas, não imposições do enunciado nem alteração de wire/hard caps.
Apenas interfaces/tipos e testes inicialmente vermelhos autorizados, quatro
ficheiros. Comportamentos, Test, staging, commits/push e fecho não autorizados.
V-013/T01–T18 integral, regressão atual, manual humano, revisão final Fillmore
e integração continuam pendentes; sem gates externos adicionais.

API: RoutingService.requestTrace(UUID) → TraceTicket(traceId(), result(), cancel());
TraceOutcome imutável com stream/trace/época, estado/erro/detalhe, visited e tempo
local. OverlayNode.requestTrace(UUID) é exclusivamente fachada mínima.
Estado esperado antes de start/após stop: ticket terminal NOT_RUNNING, sem helper.
T=min(E,64),4 locais/4 por Session; S=min(E,64) físico adicional até callback real,
até2 sends por contexto; uma intenção/contexto,16 ações/turno, até2 jobs no
scheduler existente e um wake. CLI4 tickets/1 cursor/16 linhas/turno/4096 caracteres.
Tempo na fila conta para3000ms; sem renovação. requestId=traceId preservado;
respostas pela Session de entrada guardada, nunca pela nova conexão do mesmo ID.
Resultado antes de ACCEPTED permitido; callback antigo só termina reserva física.
TIMEOUT10/relatedType15/detail TTL_EXHAUSTED distingue TTL de prazo expirado.
Custos são locais/log, nenhum campo novo em15/16. TCPv2/19 tipos/código3 rejeitado,
framing37..65536 e UDP OTT1/caps intactos. Implementação de comportamento pendente;
nenhuma execução V-013 integral, regressão ou aceitação Test presumida.


## IMP-010 — APIs implementadas para revisão, Test não iniciado

Registo 2026-11-14T17:19:49Z. RoutingService.requestTrace(UUID) devolve TraceTicket consultável/
cancelável sem callback cliente no owner; OverlayNode delega exclusivamente ao
serviço existente ou devolve NOT_RUNNING. CLI trace/routes/catalog/metrics usa
snapshots,4 tickets/1 cursor/16 linhas e logger limitado de uma linha. Q-C-32/33
integrais preservadas; prazo3000ms inclui fila, TTL32 conta iniciador, retorno por
Sessions completas guardadas, callback antigo apenas liberta quota física.
Falha antes de chamar port faz rollback da reserva sem callback.
Regressão incremental1296/0/0/0 e40 oráculos novos; XML/logs/provas reais preservados.
Sem clean verify/JAR novo, manual humano, Test/revisão final Fillmore/integração
aprovados. Nenhum wire/cap/NeighborManager/send() alterado ou gate externo novo.


## IMP-010 — Implement aprovado e Test técnico, manual pendente

Registo 2026-11-14T17:45:23Z. Interfaces/código de Implement preservados por hash. clean verify
1296/0/0/0 e novo JAR fixo,17XML,CLI/TCP/clock/limites/shutdown consolidados.
A reparação IMP-035 pode criar C–S após perder ambos os relays: esse trace
continua correto; o manual retira S antes do último relay para observar NO_ROUTE.
Não se muda política/wire/caps/API por causa da cena de teste. Roteiro/ensaio
agent34checks não substituem manual humano; Test/revisão final/integração pendentes.

## IMP-011 — Design aprovado; APIs reais conferidas em revisão ADR

Registo 2026-11-17T17:35:51Z. O Design completo foi aprovado pelo utilizador em
2026-11-17T17:30:07Z; autorizada apenas a
[revisão ADR](../memory-bank/bolts/007-arvores/adr-review.md), preparada para aceitação.
As notas seguintes são conferência estática, não novas APIs implementadas.

RoutingService.Snapshot atual tem quatro componentes/construtor: capturedAtNanos,
catalog, routes, diagnostics. A extensão aprovada prevê forwarding separado e
conservação desse construtor com mapa vazio. Route e StreamCatalog.Entry continuam
limitados a projeções de seleção; não relaxar os seus invariantes para ACTIVE.
Tipos de confirmação ficam aninhados em Route.java e não autorizam vídeo por
mera seleção. Subscription.java e ActivationTest.java ainda são caminhos ausentes.

ControlPort.send(Session,ControlMessage) já devolve CompletionStage<SendResult>.
NeighborManager admite/envia11/12/17 nas sessões correntes; falta integrar esses
handlers no RoutingService. ERROR relacionado11 precisa de ramo próprio antes
do retorno atual do trace, preservando relatedType15. Nenhuma mudança de wire,
codec, máscaras ou send() do manager é necessária para essa integração.

Scheduler real expõe schedule/requestClose/awaitTermination/physicalJobs;
Ticket só cancel. Reutilizar alarme/wake/cleanup e incluir as reservas físicas
de ativação na espera do RoutingService. OverlayNode já aguarda esse serviço
no prazo restante e não precisa de alteração por esta revisão.
M01–M14 e regressão nova por executar; NeighborDown continua por investigar
antes da aceitação de Implement/Test. Sem Java/Implement/commits/push.

## IMP-011 — APIs de Implement disponíveis; aceitação e Test pendentes

Registo2026-11-17T18:36:18Z. ADR aprovada pelo utilizador; apenas Implement.
[Walkthrough e evidência](../memory-bank/bolts/007-arvores/implementation-walkthrough.md).
RoutingService.Snapshot acrescenta Map<UUID,Route.Confirmation> forwarding e
conserva o construtor anterior de quatro argumentos com mapa vazio. Route e
StreamCatalog mantêm seleção; a confirmação não altera os campos de dados
legados de Route. Confirmation.visibleAt e Subscription.Lease filtram validade
sem renovar prazos, com Session/endpoint confirmados e cópias defensivas.

requestSubscription(streamId,consumerToken) devolve SubscriptionTicket com
operationId/result/cancel, sem callbacks arbitrários no owner. Token repetido
agrega idempotentemente; retrySubscription é operação explícita nova após terminal.
Cancelamento lógico de filho é interno ao owner. Sem CLI nova ou wrapper em OverlayNode.
O serviço trata11/12 e ERROR relacionado11 separadamente do trace15; regista
lineagens/revisões limitadas, T/A, grants remanescentes e quotas aprovados.
Alarme/wake/fecho partilhados; awaitTermination inclui envios físicos de ativação.

Os 1324 testes verdes anteriores à exceção não são aceitação de Implement, Test, V-014
integral ou prova de vídeo/GUI/CORE. Exceção Q-C-36 autorizada/aplicada só no teste
histórico, sem alteração adicional de API/produção; negativos e diagnóstico
preservados. [Verificação nova](../experiments/construction/007-arvores/q-c-36/README.md):
focado NeighborDown 1/0/0/0; duas regressões 1324/1/0/0 (D11a), isolado D11a 1/0/0/0.
Fecho, manual humano,
revisão final Waheed e integração pendentes; sem commits/push.

## Q-C-37 aplicada — retoma de Implement em 2026-11-17T21:49:25Z

Exceção autorizada/aplicada somente em NeighborManager.java/NeighborManagerTest.java;
sem nova API pública. HELLO inicial de saída, não ACTIVE e canal já fechado:
continuação de escrita preserva contexto para protocolError/Closed/prazo existente.
D11b1/0/0/0, D11a1/0/0/0, handshake/lifecycle202/0/0/0 e regressão1325/0/0/0.
[Prova nova](../experiments/construction/007-arvores/q-c-37/README.md) inclui terminação
sem resposta/recursos físicos, mantendo os prazos. Implement continua por aceitar,
sem Test/fecho/commits/push/outro IMP; restantes requisitos de fecho pendentes.

## IMP-012 — decisões de Model, sem implementação

[Model023-arvores](../memory-bank/bolts/023-arvores/ddd-01-domain-model.md),
base b273b258a4642f94f8614ae00f060a46318d77a5. Model/Design aprovados pelo utilizador; apenas revisão ADR autorizada;
Q-C-40/41/42 respondidas explicitamente pelo utilizador:

- RENEW14 mantém subscriptionId e usa revisão crescente/requestId novo. ACK12
  e ERROR17 existentes são correlacionados pela operação/Session/stream/epoch/
  ID/revisão/pedido; não se acrescenta campo ao wire.
- Divergência selecionado/confirmado recusa RENEW com PATH_CHANGED, preservando
  concessão anterior até ao seu prazo; não troca parent nem renova por recusa.
- Cancelamento usa ticket local existente e DEACTIVATE13, sem CLI nova. A ligação
  à CLI fica para composição posterior de cliente/aplicação; esta clarificação
  de Q-C-34 mantém a allowlist de três ficheiros e o fecho histórico de IMP-011.

Renovação ainda não implementada. RoutingService atual trata11/12/ERROR11;
Design deverá especificar13/14/ERROR13/14 e a corrida de revisão/cancelamento,
preservando ERROR/trace15 e os eventos alheios. NeighborManager/codec/transporte
já representam estes tipos; nenhuma alteração fora do âmbito é autorizada.
Sem Java/testes Java, novo executor, transporte, dependência ou ADR nesta etapa.

### IMP-012 — Design aprovado; revisão ADR preparada

[Design](../memory-bank/bolts/023-arvores/ddd-02-technical-design.md): APIs públicas
de SubscriptionTicket/requestSubscription/retrySubscription/snapshot e os records
existentes preservados; novos handlers13/14/ERROR13/14 apenas no RoutingService.
Nenhuma assinatura/wire pública nova ou mudança no manager/codec/transporte.

Poda captura a maior revisão submetida da geração retirada; recetor só cancela
Line/Session/stream/epoch/ID com revisão máxima admitida exata. Se o parent não
admitiu a renovação, não há cancelamento aproximado: o ramo limpa pelo lease.
ACK/ACCEPTED de operação antiga não publicam estado, mantendo o finally físico.

Cadência proposta P=min(renew,G/3), constante por grant e nanos positivos;
sem remaining/3 em cada wake ou recuperação de ticks perdidos. Prazo de renovação
min(T,restante do grant antigo); falha preserva apenas o grant ainda válido.
Uma operação lógica pendente por upstream, mesma reserva B/J/contexto e alarme.
Shutdown não inicia podas após stopping nem cria prazo/fase extra por stream.
As concretizações de Design acima foram aprovadas pelo utilizador; revisão ADR
preparada, sem Java/testes executados.

### IMP-012 — conformidade ADR, sem implementação

[Revisão para aprovação](../memory-bank/bolts/023-arvores/adr-review.md): reutiliza
ADR aceites sem alterar wire/caps/portas públicas. Diferenças de código F01–F07
são trabalho futuro dentro do RoutingService/Subscription: procura contínua,
grant14 legítimo versus replay11, terminal por operação versus cancelamento,
correlação/dispatcher13/14/ERROR, prazo restante, quota explícita de respostas
e retenção física/shutdown. Não são divergências de ADR ou correções executadas.
Sem extensão ao manager/codec/transporte/CLI, nova ADR ou dependência.

### IMP-012 — primeiro passo de Implement autorizado

Revisão ADR aprovada pelo utilizador; somente tipos/interfaces e testes vermelhos.
[Walkthrough](../memory-bank/bolts/023-arvores/implementation-walkthrough.md):
Subscription.Operation/Identity e RoutingService.RenewalRequest/PruneRequest
são tipos internos imutáveis/package-private, ainda não usados pelo engine.
APIs públicas, payloads/códigos, Estado PENDING/ACTIVE e métodos antigos preservados.
Handlers13/14, cadência, poda e reordenação da validação/cópia continuam ausentes.
22 testes novos compilam,20 falhas de asserção esperadas;30 históricos selecionados
passaram, incluindo6 M07. Não é V-015 validado ou regressão integral/etapa Test.

### IMP-012 — comportamentos no checkpoint Implement

Primeiro passo aprovado e comportamentos autorizados nos mesmos três ficheiros.
[Walkthrough](../memory-bank/bolts/023-arvores/implementation-walkthrough.md):
nenhuma API pública nova, dispatch13/14/ERROR11/13/14 isolado de trace, revisão
crescente e request novo, grant anterior preservado durante/falha de renovação.
P constante por grant e prazo min(T,restante), uma pendência; DEACTIVATE exato
pela maior revisão admitida/submetida, poda best effort e lease fallback.
ACK/ERROR partilham quota16/janela1s; pedidos11/13/14 usam Line estável e B comum.
Guarda M07 e finally callback/continuação preservados. Sem CLI/UDP/vídeo novo.
Implement por aceitar, Test não autorizado; Q-C-40–42 mantidas.

### IMP-012 — conformidade em Test

Implement aprovado; [Test autorizado](../memory-bank/bolts/023-arvores/ddd-03-test-report.md),
clean verify1379/0/0/0,19 XML e JAR da mesma fonte aprovada. Nenhuma API/Java
alterada nesta etapa. Q-C-40–42, owner, grants e reservas físicos preservados.
Roteiro humano usa APIs/tickets existentes; sem composição CLI stop/play.
Manual humano Francisco30 cumprido, sem alteração Java/API/JAR; Test aprovado
pelo utilizador. Revisão final Denji e integração pendentes.

### IMP-012 — revisão final Denji confirmada

Utilizador confirmou aprovação final da mesma implementação,sem alterações pendentes.
[Confirmação e simulação](../experiments/construction/023-arvores/integration-01/README.md)
vinculadas aos hashes de fonte/JAR. Sem mudança API/Java/wire/caps/Q-C-40–42,
sem repetir build/manual; integração aguarda autorização,sem fecho/staging/commit/push.

### IMP-012 — fecho autorizado

[Fecho](../memory-bank/bolts/023-arvores/closure-walkthrough.md) após integração4d18d1d,
Test1379/0/0/0,19 XML,Francisco30 e Denji. Nenhuma API/Java alterada no fecho;
Q-C-40–42 e reservas/leases mantidas,sem CLI ou vídeo novo. Unidade/fase em progresso.

## IMP-014 — Q-C-47-B aprovada, contrato de Implement

Registo2026-11-21T15:03:15Z, antes de alterações Java: Event de routing recebe
Optional<SwitchEvent> e conserva construtor2; payload imutável para apenas
STARTED/SUCCESS/FAILURE de troca, com contexto/custos/motivo/duração, paths≤32
e motivo≤256. Snapshot e construtores4/5/6 não mudam. Factory nomeada de
OverlayNode recebe sink de routing, conservando construtores/factories e
tratamento fatal. A aplicação encaminha payload só à fila limitada console.log
existente, sem logger, I/O no owner, threads, dependências ou filas adicionais.
Publicação de confirmação precede SUCCESS e poda. Cinco caminhos autorizados:
RoutingService.java, RouteMetric.java, RouteSwitchTest.java, OverlayNode.java e
OttApplication.java, com paths completos no ADD/IMP-014. Testes históricos
preservados. Este é contrato aprovado, não afirma implementação ou execução.
Apenas Implement; sem Test/fecho/commit/push. R17 histórico sem causa estabelecida.

## IMP-014 — APIs de Implement disponíveis, aceitação pendente

Event conserva (Reason,boolean) e acrescenta Optional<SwitchEvent>; payload
imutável STARTED/SUCCESS/FAILURE. Snapshot4/5/6 e Factory de routing intactos.
OverlayNode.withRoutingObserver acrescenta sink conservando construtores3/4/5
e fatal no finally. A aplicação usa apenas console.log/writer existentes;
contexto máximo/escaping/fila cheia verificados, sem I/O no owner ou fila/thread nova.
Regressão incremental actual1449/0/0/0 JDK21.0.13.1,21 XML:1419 históricos
intactos+30 novos. Q-C-47-B/ADR aprovadas; Implement em cinco caminhos para revisão,
sem avanço a Test, fecho, commits/push ou outro IMP. Snapshot/construtores/factories
preservados; payload/sink e fila limitada verificados até à saída real. Negativo
S13-transfer4vs5 reproduzido/corrigido no âmbito e preservado; R17 histórico sem
causa estabelecida, não explicada pela integração controlada. V-017 formal,
clean verify/JAR de entrega, regressão aprovada, manual humano antes de aprovar
Test, Waheed e integração pendentes; sem gate externo adicional.

## IMP-018 — API proposta em Design, ainda não implementada/aprovada

Registo 2026-11-25T15:46:47Z: Model/LOCAL-01/02 aprovados; apenas Design. A API está
no [Design para revisão](../memory-bank/bolts/025-video/ddd-02-technical-design.md): open(mediaBase,file,maxFrameBytes),
nextFrame→frame/EOF/falha,estado eclose. Frame imutável por cópia defensiva,
primeiro erro preservado e sem retry após leitura bulk sem progresso.
Caps propostos4096 por dimensão/4194304pixels/raster≤16MiB antes do decode,
compatíveis com os registos dos quatro conteúdos. Sem nova configuração,
protocolo,pacing,loop ou emissão;assinaturas do projeto por conferir emADR.
Esta proposta não substitui o perfil aprovado da secção7. M01–M14/V-020-B
por executar;seis problemas V-ADD pendentes antes do fecho,não aprovados.

## IMP-018 — Design aprovado e conferência ADR para revisão

Registo 2026-11-25T16:00:22Z. [Revisão ADR](../memory-bank/bolts/025-video/adr-review.md)
confere os acessores reais deconfig e APIs públicas deJDK21,sem alteração
das assinaturas implementadas. VideoSource ainda vazio,sem consumidores;
VideoSourceTest inexistente. ReaderFactory usa entrada emprestada e
transfere posse do reader no retorno;validador possui antes de configurar.
A05/A06 propõem classificação de retorno inválido deImageReader ecleanup
de imagem distinta antes de código. Mantêm-se caps aprovados;16MiB são só
raster de destino,não consumo total deJVM. Dois caminhos,sem Implement/testes.
Seis erros V-ADD pendentes antes do fecho;não declarados aprovados.

## IMP-018 — API local implementada, pendente de aceitação (2026-11-25T16:28:55Z)

[Walkthrough](../memory-bank/bolts/025-video/implementation-walkthrough.md) e Java nos dois caminhos aprovados concretizam as
assinaturas locais do Design, com ADR/A05/A06 aprovados. Nenhuma alteração
wire/configuração ou integração de streaming. Retorno nulo/distinto de
ImageReader.read é falha inesperada; imagem extra também pertence ao cleanup.
Erro checked tem diagnóstico e causa; falha unchecked mantém identidade.
16MiB limitam só o raster destino.45 testes novos, regressão incremental
JDK21 com1582/0/0/0; quatro conteúdos integrais não relidos nesta checkout LFS.
Implement para revisão; V-020-B consolidado/Test ainda pendentes.

## IMP-018 aceite e integrado (2026-11-25T17:11:45Z)

[Fecho](../memory-bank/bolts/025-video/closure-walkthrough.md): API local aprovada
e integrada em main, sem mudança de contratos desde Implement. Test aceite
após delegação expressa em Codex, Denji confirmado e22687 frames completos
conferidos. Não se declara manual humano concluído. Sem pacing/loop/emissão
ou integração de streaming;16MiB continua a limitar apenas o raster destino.

## IMP-019 — contratos propostos em Design (2026-11-28T15:18:50Z)

Model/Q-C-48/49 aprovados; [Design para revisão](../memory-bank/bolts/026-video/ddd-02-technical-design.md). Sem APIs reais
inspecionadas nesta etapa e sem fonte Java alterado. OwnerPort/DemandPort/
AvailabilityPort/FramePort e prepare/bind/fecho são propostas nos três caminhos,
a conferir emADR antes de Implement; não se declara que existam ou sejam ligáveis.
Qualificação total antes de criar/start com routing, entrega só no owner após
revalidação atual, ReadPermit revogável e limite temporal antes de nextFrame.
W2+coordenador1, filas/células/heap finitos, orçamento global com adaptação de
remaining às APIs existentes a conferir. CLOSED nunca é inferido de cancelamento
ou close inócuo após FAILED. Sem wire/config novo ou antecipação UDP/player.
P01–P20/V-020-C continuam por executar; sem Implement, commits/push.

## IMP-019 — conferência ADR e contrato de ponte proposto

Registo 2026-11-28T15:33:45Z. Design aprovado; [revisão ADR](../memory-bank/bolts/026-video/adr-review.md)
A01–A08 sobre fontes reais. Qualificação antes da factory/start cabe no App;
as APIs de owner/procura/revogação não existem na composição pública atual.
setLocalAvailable é interno ao router, owner-only/void; falta delegação e
confirmação local por época/binding. Observer de routing não é listener de procura.

**Q-C-50 pendente:** ponte única de fontes SERVER aninhada em OverlayNode/
RoutingService, sem dependência desses pacotes para server. Propõe factory
withLocalSources, bind no owner real, OwnerAccess limitado, SourceDemand atual
com versão/identidades/leases, listener de procura/stop e setAvailableOnOwner
com APPLIED/ALREADY_APPLIED/STALE/STOPPED. Assinaturas e caminhos integrais na
revisão; são propostas, não APIs existentes nem contrato já alterado.
Notificação revoga permits no mesmo turno, antes do pump coalescido; observar
inicialmente após routing.start. APPLIED confirma estado local, não receção de
WITHDRAW pelo peer. Preservar as factories/Observer e Snapshot de4/5/6 argumentos.

Shutdown adapta Duration restante a um scope comum anterior a prepare, sem
close bloqueante de prazo próprio no composto novo. VideoSource não muda:
FAILED+close inócuo conserva CLEANUP_UNCERTAIN. FramePort de produção UNWIRED
recusa explicitamente; não abre UDP nem simula sucesso. Três caminhos do ADD
mantidos enquanto a proposta de oito não for aprovada. P01–P20/V-020-C não
executados; sem Implement/commits/push, manual/Denji/integração não dispensados.

**Aprovação ADR / Q-C-50 (2026-11-28T15:48:00Z):** revisão ADR e Q-C-50
aprovadas pelo utilizador. O contrato de ponte única `SERVER` aninhado em
`OverlayNode` / `RoutingService` e os 8 caminhos ficam autorizados para
implementação em `IMP-019` / `026-video`, mantendo `UNWIRED` em produção,
preservação de factories/observers/snapshots históricos e `CLEANUP_UNCERTAIN`
após `FAILED` de `VideoSource`.

**Fecho técnico de IMP-019 (2026-11-28T19:55:07Z):** Test aceite pelo utilizador;
JDK 21 completo 1599/1599, JaCoCo 91,77% bundle e 81,58% de linhas executáveis
adicionadas. [Relatório de Test](../memory-bank/bolts/026-video/ddd-03-test-report.md).
O bolt está complete; TASK-020 e o restante trabalho de PHASE-05 continuam abertos.

## IMP-021 — Model proposto, sem conferência de APIs (2026-11-30T16:24:02Z)

[Modelo](../memory-bank/bolts/027-video/ddd-01-domain-model.md) define janela de uma stream
admitida, contexto/época, montagens PARTIAL/READY e saída de bytes completos.
Q-C-53/54 são propostas por aprovar; não mudam o contrato normativo nem
comprovam APIs existentes. Clock/contexto/saída e manutenção sem pacotes são
portos conceptuais a concretizar em Design e conferir em ADR. Sem integração
presumida de timer, UDP, StreamForwarder ou player; só dois caminhos do ADD.
F01–F20/V-022 por executar; sem fonte lido/analisado/alterado, Design/Implement,
Java/Maven/testes ou commits/push. V-ADD pendente por parse pré-existente.

## IMP-021 — APIs propostas em Design (2026-11-30T16:41:23Z)

Model/Q-C-53/54 aprovados; [Design](../memory-bank/bolts/027-video/ddd-02-technical-design.md) por aprovar.
Propostas aninhadas em FrameAssembler: Limits, ContextHandle/ContextChange,
Frame/FrameSink, StepResult, Deadline e Snapshot. installContext/revoke por
identidade/revisão; accept/advanceTime serializados sem espera; queries só
leem projeções. nextDeadline ancora tempo relativo; chamador executa tick mesmo
sem datagramas, sem alegação de scheduler existente. REFUSED finaliza sem retry;
reentrância mutante marca FAILED, sem segunda oferta. Concretizações para
conferir emADR A01–A06, não APIs já disponíveis/ligadas. Dois caminhos do ADD;
F01–F20/V-022 por executar; sem Java/Implement/Maven/commits/push. LOCAL-01
preservado com proposta documental, V-ADD real não aprovado.

## IMP-021 — revisão ADR das APIs reais (2026-11-30T18:28:46Z)

[A01–A06](../memory-bank/bolts/027-video/adr-review.md) para aprovação, Design aceite. StreamPacket é record
final: frameLength long, construtor validado e clonado, payload() clona sempre;
comparar arrays por conteúdo, guardar uma cópia local por chamada elegível.
RuntimeConfiguration.video().reassemblyMaxFrames()/reassemblyDeadline() existem
com os limites aprovados. Não se alteram codec/configuração/POM.

ContextHandle/FrameSink/advanceTime/Deadline/projeções são novos contratos do
assembler, não integração existente. Porta real LocalDeliveryPort recebe
UUID+byte[]; App devolve false, sem consumidor/frame assembler atual. Nenhum
scheduler/player ligado é alegado. Tipos static aninhados, queries publicadas
sem clock/efeitos, guard e poison de reentrada no novo ficheiro. Sem impedimento
para biblioteca nos dois caminhos; F01–F20/V-022 por executar. LOCAL-01 resolvido
após patch documental autorizado e V-ADD real0 erros; sem Implement/commits/push.

## IMP-021 — biblioteca implementada, por rever (2026-11-30T18:54:26Z)

[FrameAssembler/Implement](../memory-bank/bolts/027-video/implementation-walkthrough.md): installContext/revoke,
accept/advanceTime, nextDeadline/snapshot/failure/secondaryFailure e tipos
aninhados. Código só nos dois caminhos aprovados, sem alteração das portas
existentes. Contexto por identidade/revisão; uma vista imutável publicada;
queries não leem clock. Expiração depende do tick do chamador, não de timer
oculto. REFUSED finaliza e reentrância engolida termina FAILED sem oferta seguinte.
40 testes F01–F20 e clean verify JDK21:1652/0/0/0; V-022 consolidado/Test
pendentes. Nenhuma integração App/player/scheduler, aprovação de Implement,
fecho, commit/push ou outro IMP é alegada.

## IMP-021 — Implement aceite; prova de biblioteca em Test (2026-12-01T12:19:41Z)

[Relatório](../memory-bank/bolts/027-video/ddd-03-test-report.md) consolida V-022/F01–F20 sem alterar APIs/código aprovado.
40 testes e regressão JDK21 de1652 testes, fontes/POM73 iguais por hash.
[Manual](../memory-bank/bolts/027-video/manual-humano.md) com contexto/clock/sink explícitos: expiração sem nova entrada exige
advanceTime do chamador, nextDeadline não agenda trabalho. Ensaio automático
7/7; pessoal pendente. Não se alega integração App/player/scheduler ou UDP.
Test não aprovado, Waheed/integração para DONE; sem fecho/commits/push/outroIMP.

## IMP-021 — Test aprovado, biblioteca autónoma preservada (2026-12-01T12:24:07Z)

[Test/V-022](../memory-bank/bolts/027-video/ddd-03-test-report.md) e manual pessoal de Luis aprovados, sete etapas confirmadas,
exit0. Nenhum contrato/API/Java alterado nesta atualização. Expiração continua
a exigir advanceTime do chamador; não se ligou App/player/scheduler nem se
presume composição funcional. [Preparação de fecho](../memory-bank/bolts/027-video/closure-review.md) para revisão final Waheed e
integração da versão revista no repositório, ambas pendentes para DONE. Sem
fecho/commits/push/outroIMP; R17 inicial continua sem causa estabelecida.

## IMP-021 — entrega concluída sem composição funcional (2026-12-01T12:34:39Z)

[Fecho](../memory-bank/bolts/027-video/closure-walkthrough.md): Test/manual aprovados, Waheed confirmou aprovação pelo
utilizador e versão revista integrada localmente em main. Contratos da biblioteca
inalterados; nenhuma integração App/player/scheduler foi acrescentada. Expiração
continua a exigir tick/advanceTime do chamador. R17 inicial sem causa estabelecida.
Cascata specsmd concluiu bolt/história/TASK-022, não a unidade/fase. Sem push/outroIMP.

## IMP-022 — contratos propostos em Plan, não implementação (2026-12-01T12:49:07Z)

[Plano](../memory-bank/bolts/013-video/implementation-plan.md)/Q-C-55/56: StreamingClient e VideoPlayer vazios. Ticket local de
RoutingService existe mas não é exposto pelo OverlayNode; cancel void não
confirma retirada. App play NOT_IMPLEMENTED, entrega local UDP false e
FrameAssembler sem scheduler/contexto integrado. Portas novas propostas não
são APIs já ligadas. Conferir antes de Implement; só três caminhos autorizados
pelo ADD, nenhuma alteração Java/POM ou de contratos reais nesta etapa.
U01–U20/V-023 não executados; GUI real é G-GUI existente, sem sucesso headless.

## IMP-022 — APIs de biblioteca implementadas para revisão (2026-12-01T13:32:43Z)

[Walkthrough](../memory-bank/bolts/013-video/implementation-walkthrough.md). StreamingClient recebe ControlPort/UiPort/View e orçamento;
publica catálogo versionado, seleção, stop, contexto confiado e ofertas de Frame
completo. Operações SUBSCRIBE/RELEASE têm UUID e Selection com token/geração;
ADMITTED/RELEASED são efeitos reais que o futuro adaptador deve confirmar,
REFUSED/UNWIRED não são sucesso. Context é opaco; nenhuma confirmação por
inferência a partir de datagramas ou ticket.cancel existente. Estado/contadores/
erro primário-secundário e prova de recursos são observáveis no snapshot.

View executa exclusivamente no EDT e recebe imagem emprestada. Retorno normal
para closeRequested confirma que a vista limpou imagem/dispose; se lança erro,
viewClosed permanece falso e shutdownComplete não pode ser anunciado. Um worker
partilhado e mailboxes limitados; orçamento global de shutdown, espera fora
EDT, sem libertar reserva física por timeout lógico. VideoPlayer abre no EDT,
recusa headless e não cria control-plane/UDP/scheduler.

Contratos externos/construtores anteriores inalterados. Ponte App/UDP/assembler/
tick fica IMP-023, sujeita à conferência prévia de contratos/âmbito. U01–U19/
31 testes e regressão1683/0/0/0 não provam U20/G-GUI nem integração operacional.
Implement por aprovar, sem Test/fecho/commits/push/outro IMP.

## IMP-022 — classificação de cleanup corrigida, sem alterar portas (2026-12-01T14:32:45Z)

[Correção](../experiments/construction/013-video/implement-cleanup-01/diagnosis-and-fix.json) em StreamingClient conserva contratos públicos e recursos limitados.
Uma falha de leitura/formato checked só é recuperável se cleanup terminou sem
falha. Quando há cleanup inesperado, failure conserva a primária tipada/cause
IOException, secondaryFailure expõe a exceção original de cleanup e a fase é
FAILED; novas ofertas/decodes são recusadas. Canal privado limitado por decode,
sem inferir fatalidade apenas por supressões preexistentes. JPEG inválido com
cleanup bem-sucedido mantém recuperação. RuntimeException/Error cobertos no
presenter,34 testes e regressão JDK21 atual1686/0/0/0. Sem composição App/UDP/
assembler/tick, mudança de API externa ou aprovação Implement/Test/G-GUI.

## IMP-022 — Test fixado e fronteiras do manual gráfico (2026-12-01T14:53:34Z)

[Manual](../memory-bank/bolts/013-video/manual-grafico.md) usa VideoPlayer/StreamingClient reais do JAR fixado, sem alterar APIs
ou fontes aprovadas. ControlPort de ensaio admite uma intenção e só confirma
RELEASED depois de fechar a fonte/remover a intenção controlada. Frame/contexto
são fornecidos localmente; FrameAssembler apenas constrói o valor opaco de
fixture, sem ingress/UDP/tick da aplicação. UI é real apenas na repetição humana;
headless testa o presenter/decoder e recusa abrir janela. UNWIRED permanece recusa.
U01–U19/34 PASS, regressão1686 preservada; U20/G-GUI e aprovação Test pendentes.
Sem alegar integração App/UDP/assembler/tick; composição reservada a IMP-023.

## IMP-022 — Test aprovado e fecho preparado para revisão (2026-12-01T15:08:21Z)

[Test aprovado](../memory-bank/bolts/013-video/test-walkthrough.md) e
[preparação de fecho](../memory-bank/bolts/013-video/closure-review.md).
[Execução pessoal Luis](../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json): sete etapas confirmadas, janela real,
seleção/Stop A/B/C/D, X pessoal e recursos terminados. [Confirmação posterior separada](../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
«todas as etapas funcionaram e consegui ver os quatro vídeos». Aprovação explícita
Test/V-023/U20/G-GUI; originais/capturas/hashes/negativos preservados, sem alterar
o campo Test_approval=pending do relatório original.34 testes do presenter,
regressão JDK21 aceite1686/0/0/0,29XML; fontes/JAR inalterados, sem novo build.

Portas controladas; UNWIRED recusa. App/UDP/assembler/tick ficam IMP-023.
R17 histórico sem causa estabelecida, sem inferência pela regressão verde.
Fillmore e integração pendentes para DONE; fecho apenas preparado.
status=in-progress, current_stage=test, stages_completed=[plan,implement,test],
completed=null. História005 planned, TASK-023/unidade005/PHASE-05 em progresso.
Sem fecho, commits, push ou outro IMP e sem gates externos adicionais.

## IMP-022 — DONE após revisão e integração local (2026-12-01T15:16:14Z)

[Fecho](../memory-bank/bolts/013-video/closure-walkthrough.md), [Fillmore confirmado pelo utilizador](../experiments/construction/013-video/closure-01/review-confirmation.json)
e [integração local da versão](../experiments/construction/013-video/integration-01/integration-proof.json),commit `a193014eb70c191dd8e2929ac33f68d7c0029062`.
Test/V-023/U20/G-GUI e manual gráfico pessoal Luis de sete etapas aprovados;
confirmação posterior dos quatro vídeos separada, originais/capturas/hashes e
negativos preservados.34 testes do presenter,regressão JDK21 aceite1686/0/0/0,
29XML,sem novo build após a aceitação;74 fontes/POM e JAR iguais por hash.

Cascata oficial exit0:013-video/história005 complete,implemented=true,
current_stage=null; TASK-023 DONE.24 bolts complete,0 in-progress,11 planned.
Unidade005/PHASE-05 em progresso,PHASE-06/07 TODO;028-video/IMP-023 apenas
planned e desbloqueado pelas dependências,sem iniciar outro IMP.
Integração funcional App/UDP/assembler/tick fica IMP-023;prova com portas
controladas,UNWIRED recusa. R17 inicial sem causa conhecida. Sem push nem
novos gates externos; remoções da demo e históricos mantidos.

## IMP-023 — contratos de composição propostos, não implementados (2026-12-02T14:51:04Z)

[Plan](../memory-bank/bolts/028-video/implementation-plan.md), [ADR-036 proposta local](../memory-bank/bolts/028-video/adr-proposal.md), Q-C-57/58 por aprovar.
O contrato atual continua sem consumidor público em OverlayNode, ACK de
retirada e notificações gerais no routing; LocalDeliveryPort só leva UUID/bytes.
Propõem-se LocalClientAccess/Listener e LocalClientBinding, recibos correlacionados,
ClientGrant opaco e snapshot atómico com grants, preservando construtores4/5/6.
Factory aditiva de TrustedLocalDeliveryPort transporta a autorização validada,
preservando porta/constructores antigos. Nenhuma dessas APIs existe ainda.
ClientRuntime separado coordenará tick/assembler/presenter e fecho; catálogo/
rotas não autorizam dados, cancel void não confirma retirada. A aplicação atual
mantém Play NOT_IMPLEMENTED e entrega local recusada até Implement aprovado.
Não há mudança de wire, configuração ou POM. ADD/índices só incorporam a decisão
após aprovação; sem sucesso fictício, polling ou alterações Java nesta etapa.

## IMP-023 — Plan/Q-C-57 B/Q-C-58/ADR-036 aprovados — 2026-12-02T15:01:49Z

Incorporados primeiro no ADD/índices: oito caminhos e contratos de admissão,
retirada confirmada, grant capturado, tick sem tráfego e orçamento global.
Somente Implement autorizado. Propostas anteriores são históricas. LOCAL-01/
TASK-020 abertas; não presume manual/revisão Denji. Sem Test/fecho/commits/push;
G-GUI humano TCP/UDP antes de aprovação Test, Waheed/integração para DONE.

## IMP-023 — Q-C-59 aprovada — 2026-12-02T15:29:25.549302+00:00

Nono caminho server/StreamingServer.java autorizado exclusivamente para o patch
END de q-c-59-proposal/resolution.patch, registado no ADD/índices antes de Java.
FAILED/CLOSE_FAILED e testes/asserções/prazos/negativos preservados. Provar
replacement CLOSED/sem recursos pendentes. TASK-020/LOCAL-01 abertas; só Implement.

## IMP-023 — contratos implementados para revisão (2026-12-02T16:09:23Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md). LocalClientAccess/Listener
registados no owner real, factory withLocalClient aditiva; recibos ADMITTED/
RELEASED depois do efeito local, sem equiparar cancel void a retirada.
Snapshot conserva6 componentes/construtores4/5/6. Grants são parte da projeção
privada/imutável de forwarding, expostos por accessor aditivo e publicados na
mesma atribuição atómica; sem registry global. ClientProjection.revision dirige
notificações, não igualdade/timestamp de Snapshot.

TrustedLocalDeliveryPort/factory nomeada preservam porta/construtores anteriores.
Envelope conserva bytes, confirmação e grant da validação original; nova seleção
não se apropria de callbacks antigos. Revalidação atual não descobre negócio
por polling. ClientRuntime serializa tick/contexto/assembler e delega decode/
EDT à biblioteca existente, com filas finitas/fairness e orçamento global.
No CLIENT composto Play/Stop/video funcionam; sem display, HEADLESS_NO_GUI não
é G-GUI. Diagnósticos/falhas fatais preservados; log temporário global removido
para conservar a saída limitada histórica.

Q-C-59: só o patch END autorizado em StreamingServer, mantendoFAILED/CLOSE_FAILED.
I01–I24 automáticos e regressão1709/0/0/0 disponíveis; I23/manual integrado dos
quatro conteúdos completos pendente, LOCAL-01/TASK-020 abertas. Implement não
aprovado e sem etapa Test,Waheed,integração,fecho,commits ou push inferidos.

## IMP-023 — consulta de shutdown com saldo zero

ClientRuntime.awaitTermination(ZERO) é uma consulta de terminação física sem
espera; não invoca StreamingClient.awaitTermination, que conserva o contrato
positivo. Se o join do coordenador consumir o orçamento, apenas consulta a prova
física. A App mantém o primeiro prazo e tenta sinalizar overlay/vídeo mesmo
quando a espera do cliente falha/esgota o saldo; conserva a primeira falha.
Testes e limites anteriores intactos; Implement pendente. A regressão atual tem
uma falha histórica de observação, descrita no
[walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md).

## IMP-023 — regressão após a exceção exclusiva StreamForwarderTest

Contratos/produção e correção I24/Q-C-58 intactos nesta iteração. Só a condição
de espera do teste histórico foi alterada,por autorização expressa e registo
prévio do décimo caminho no ADD; asserções e limites anteriores preservados.
Regressão JDK21 atual1716/0/0/0 e JAR/fontes identificados no
[walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md).
Negativos preservados; Implement/Test não aprovados,I23/G-GUI humano,
TASK-020/LOCAL-01,Waheed e integração pendentes. R17 inicial sem causa conhecida.

## Q-C-60 aprovada — revisão antes de código (2026-12-02T21:46:30Z)

Q-C-60 aceita: CatalogPolicy.REQUIRE_CATALOG conserva construtores/factories e testes legados. O modo integrado explícito TRUST_CONFIRMED_CONTEXT mantém reprodução já admitida/confirmada apenas com ClientGrant atual,confirmação,Session/época/path e lease válidos. Catálogo continua obrigatório para novas seleções;perda de catálogo isolada não revoga autoridade válida,não cria Play,intenção,T/A nem prolonga lease/reinicia watermark. Revogação real,Stop,substituição deSession/época/path e fecho continuam efetivos. O adapter revalida antes de ofertas e por prazo. Diagnóstico video aditivo authorityValid/clientDetail,limitado e sem nova fila/thread. Auxiliar confirma resposta exata ao Play:requested=false não esperaPLAYING;recusa,evidência posterior de elegibilidade e ativação no prazo são estados distintos,sem inventar causa atómica. Uma só data-limite20s e consultas150ms;diagnóstico secundário não substitui recusa. Nenhuma aprovação Test/I23/G-GUI,LOCAL-01,Waheed,integração ou causa R17/recusa inferida.

Âmbito10→13:StreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java
acrescentados exclusivamente. Apenas patcheslibrary-contract.patch/auxiliary.patch
de test-diagnosis-01/proposal. RevisãoADR-036/ADD/Design/contratos/índices
formalizada antes da aplicação. Histórico preservado;somente Implement.

<a id="imp036-learning-contract"></a>
## IMP-036 — contrato temporal aprovado de aprendizagem

ADR-037/A01–A08/Q-C-61/62/63/64 aprovadas. A aquisição de candidatos novos só
começa após perda confirmada da Session ACTIVE corrente que reduza grau≥2→1,
incluindo NODE_LEAVE remoto e excluindo shutdown local/callback antigo. Up0→1
não abre crédito. Manager publica vista/autorização serial antes de efeitos;
Discovery captura contexto imutável perdido/sobrevivente/instante na query nova.
Apenas o sobrevivente exato fornece a resposta; requestId/hello/SourceKey/geração
correntes, início real após a perda e prazo2 s. Sem promoção de consulta anterior.

Janela enquanto persistir a mesma fonte única; fecha em redundância, isolamento,
substituição ou shutdown. Fecho de política cancela só queries, sem up/retire do
Peer, sem reset de watermark/cooldown e sem devolver ticket físico. Responder a
QUERY não exige janela aberta nem cache recíproca. Manter TTL60 s desde início,
refresh5 s, saída250 ms, entrada1 s/sessão, falha30 s, cache128×4,2+2 lógicos/4
físicos e FIFO existentes. Guardar claims aceites até TTL, mesmo com fonte caída.

Snapshot inteiro válido/correlacionado é aceito no protocolo antes de processar
os filtros self/configurado/colisão/capacidade da cache. CandidateCache.accept
continua void e pode guardar parte ou nenhuma entrada; watermark avança mesmo
nesses casos. Replay/oldtoken/geração velha/autorização fechada não alteram a query
nova, watermark ou TTL. Não exigir transação de claims nem alterar CandidateCache.

Reusar a prova original de RepairAttempt e recovery.eligible no owner após DNS,
imediatamente antes de reservar/submeter connect, sem aguardar tick. Só finalidade
reparadora; reconexão configurada preservada. Não reiniciar TTL/orçamento10 s com
DNS ou refresh. Socket já admitido continua físico até término; manter guardas
HELLO/ACTIVE e barreiras/quotas/orçamento global de shutdown.

### DiscoveryAccepted — observação local aprovada

Evento aditivo de NeighborManager.Event, não mensagem de rede. Campos SourceKey,
queryId,lostConnectionId,lossAtNanos,queryStartedNanos,learnedNanos,generation e
availableCandidateIds. Lista copiada/imutável,≤63 IDs únicos válidos≤32 chars,
sem endpoints/hosts/payloads. Emitir no owner após cache/watermark/query cometidos;
IDs correspondem a prova da SourceKey/geração/queryStarted atual e estado AVAILABLE.
Lista vazia não comprova aprendizagem. Uma emissão por snapshot aceito, sem log
por frame/probe/amostra; Observer/Console.log existentes, sem fila/thread/CLI nova.
Conservar construtores/projeções e tratamento fatal de Observer. Tamanho máximo
com prefixo App≤MAX_LOG_CHARS4096; recusa/ausência do log não autoriza avançar ensaio.

Nas JVMs App reais, aguardar evento novo e correlacionado ao Down/sobrevivente
com alvo AVAILABLE antes da segunda morte; comparar tempos da mesma origem local.
Sem sleep fixo ou inferência por vídeo. Migrações autorizadas em seis classes,
incluindo monitorização, routing/RecoveryTest e integration/MultiStreamIntegrationTest,
preservando asserções funcionais e todos os prazos. R17 inicial não ganha causa
por esta alteração temporal. Test/manual/fecho ainda não autorizados.

## Q-C-65 — exceção de teste autorizada antes da aplicação (2026-12-03T12:51:25Z)

Acrescentado **app/OttApplicationTest.java**, nono caminho Java (2produção/7testes).
Somente o patch exclusivo já apresentado em
`experiments/construction/036-overlay/implement-01/q-c-65-proposal/resolution.patch`.
D11a mantém handshake rejeitado, único Up saudável, neighbors/recovery/CLI/help,
bootstrap parado, fecho e prazos. Não exigir cache rejection sem perda ACTIVE;
acrescentar os dois oráculos negativos propostos. Não muda contrato de produção,
protocolo, bibliotecas ou as outras seis classes. Negativos anteriores preservados.
Aprovação só de âmbito/patch em Implement; Test/manual/fecho não autorizados.
V-035 consolidado, manual humano antes de aprovar Test, revisão final/integração
continuam pendentes; D11a histórico/R17/recusa original sem causa exata estabelecida.
