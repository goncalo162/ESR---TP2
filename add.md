# Architecture Decision Document — serviço OTT

Versão 1.0.3, extra em planeamento. Atualização: 2026-11-11T12:11:34Z. Base de código observada: `17c1ca27673930bfbf82078522059a243d96ccdb`.
Respostas incorporadas: **1A, 2A, 3B, 4A**; clarificações aprovadas **CP-01, CP-02, CP-03**. Documento mestre para **Construction**.
Aceite é o estado da decisão de desenho; não afirma implementação ou resultado.
Nenhum bolt foi iniciado por gerar ou validar este documento.

## 1. Contexto e âmbito

O projeto distribui vídeo OTT através de multicast aplicacional sobre IP.
Deve servir duas origens com dois conteúdos distintos cada, clientes simultâneos,
segmentos comuns sem cópias redundantes e adaptação baseada em métricas de rede.

Dentro: processos Java BOOTSTRAP/SERVER/RELAY/CLIENT, CLI e Swing, configuração,
TCP de controlo/UDP próprio de vídeo, path vector/RTT, ACK/leases e recuperação
quando uma falha TCP deixa um caminho alternativo válido até à mesma origem.
Inclui testes incrementais, CORE, artigo e pacote reproduzível.

Fora: DB, HTTP, contas, RTP/RTSP, multicast IP, pause/seek, failover do mesmo vídeo
noutra fonte, entrada arbitrária de IDs não configurados e recuperação automática
de falha exclusiva UDP. EXTRA-01 / REQ-025 pede agora novas vizinhanças fora
das arestas iniciais entre candidatos autorizados. Os IMP-034/035 preparam essa
extensão antes do IMP-007. ADR-033 permanece proposta até revisão da política
de admissão e concorrência. CP-03 conserva o histórico da base aprovada.
Não se acrescenta CI, linter ou limiar percentual global.

Inception desta base foi concluído por instrução explícita do utilizador.
Os extras que venham a ser pedidos serão definidos numa retoma posterior de
Inception, com requisitos, decisões e bolts próprios. O âmbito atual não os
inclui implicitamente; este fecho não constitui dispensa definitiva de extras
da entrega. O seu planeamento futuro deve considerar integração e avaliação
antes do artigo/pacote final que os inclua.

Atores: operador/equipa configura, inicia e avalia; espectador escolhe/termina
uma stream; docente avalia; Construction implementa e testa; revisores humanos
aceitam as versões atribuídas. Operations só opera uma versão integrada se pedido.

Estado observado nesta retoma: base das fases 1 e 2 concluída e integrada,
com configuração, codec, transporte, descoberta, vizinhança e CLI. O extra
reabre a extensão da fase 2. Routing e streaming continuam planeados.
Os 981 testes arquivados sustentam a base; não foram reexecutados no planeamento.

## 2. Fontes e precedência

**Enunciado → specs.md → intents → documentação existente → código.**
O ADD governa as decisões derivadas dessas fontes e não pode dispensar uma
obrigação superior. Construction lê o ADD primeiro e depois os detalhes técnicos
nele incorporados. Um índice ou bolt não constitui outra arquitetura.

| Fonte | Utilização |
|---|---|
| [Enunciado](ESR-TP2-26-27.pdf), pp. 1–5 | Objetivos, mínimos, avaliação e entrega |
| [specs.md](specs.md) | 40 entradas, aliases, natureza, origem e critérios completos |
| [Intent](memory-bank/intents/001-ott-streaming/requirements.md) | Objetivo e organização prévia |
| [Arquitetura anterior](docs/04-ARCHITECTURE.md), [modelo](docs/06-DATA-MODEL.md), [ADR anteriores](docs/12-RISKS-AND-DECISIONS.md) | Proveniência; decisões consolidadas neste ADD |
| [Contrato técnico](docs/07-API-AND-INTERFACES.md), secções 3–7 | Formatos/enums/offsets/limites v1 e perfil MJPEG incorporados por ADR-009/012 |
| [Testes](docs/09-TESTING-STRATEGY.md), [DoD](docs/14-DEFINITION-OF-DONE.md), [coordenação](docs/team/00-COORDINATION.md) | Oráculos, revisão e integração dos pais |
| [TASK](docs/tasks/), [fases](docs/phases/), [progresso](docs/15-PROJECT-PROGRESS.md) | Critérios de origem e estado vivo, sem substituir decisões por comportamento acidental |
| [Evidência TCP](experiments/task-005-transport-validation.md) | Última validação local registada |
| [Inventário completo de entrada](memory-bank/add-input-inventory.json) | Caminhos, tamanhos e hashes; vazios são placeholders |

Reconciliações: criar specs preservando critérios/aliases; acrescentar TASK-032;
explicitar falha UDP como limitação; conservar as ferramentas existentes;
dividir trabalho agregado; remeter índices antigos para o ADD. ADR-001–015
mantêm IDs e ADR-003 fica Substituída por ADR-013. Os bytes v1 não mudam.
Histórico não é apagado. Novo conflito deve ser registado e resolvido explicitamente.

## 3. Drivers arquiteturais

| Driver | Entradas | Efeito e critério verificável |
|---|---|---|
| DRV-001 — Partilha por stream | REQ-005/007/010/011, NFR-002 | Árvore e uma cópia por chave no tronco estável |
| DRV-002 — Entrada/falha/adaptação | REQ-002/003/006/008/009/014, NFR-003, CON-008 | Métricas/alternativas; recuperação TCP válida ou UNAVAILABLE |
| DRV-003 — Atualidade do vídeo | REQ-015/018, NFR-001 | Pacing, filas, reassemblagem com prazo e descarte |
| DRV-004 — Duas origens/quatro conteúdos | REQ-012/013/016 | Quatro UUID e conteúdos identificáveis; isolamento de origens |
| DRV-005 — Consistência e limites | REQ-021/024, NFR-004 | Validação antes de rede, defaults e recursos limitados |
| DRV-006 — Evidência/entrega | NFR-005, CON-001–007/009, REQ-020/022/023 | CORE, medições, PDF ≤12 páginas e extração limpa |
| DRV-007 — Construção rastreável | INT-001/002 | ADD mestre, tarefas atómicas e matriz sem órfãos |

Metas iniciais de engenharia: ativação ≤5 s; recuperação TCP com alternativa ≤10 s;
FPS apresentado ≥90% do configurado no baseline com capacidade suficiente; zero
trocas por custo nos 60 s após convergência; última poda ≤7 s. Não são SLA do PDF.
Medir e explicar desvios, corrigindo causas; tuning não dispensa requisito obrigatório.
Comparar 1/2/5 clientes, sem promessa de N ilimitado. Medição: warm-up 10 s, janela
60 s, três repetições ou desvio justificado. RTT não mede banda/perda UDP/atraso
unidirecional. Respeitar limites de filas/caches/montagens da secção 6.

## 4. Visão arquitetural

### 4.1. Contexto C4 — nível 1

```mermaid
C4Context
  title Contexto OTT
  Person(operator, "Operador/equipa", "Configura e avalia")
  Person(viewer, "Espectador", "Seleciona vídeo")
  System(ott, "Serviço OTT", "Multicast aplicacional")
  System_Ext(core, "CORE e IP", "Rede e condições")
  System_Ext(files, "Ficheiros", "Configuração e vídeos")
  System_Ext(board, "Blackboard", "Entrega humana")
  Rel(operator, ott, "Configura e inicia")
  Rel(viewer, ott, "Seleciona e visualiza")
  Rel(ott, core, "Usa TCP/UDP sobre IP")
  Rel(ott, files, "Lê")
  Rel(operator, board, "Submete versão validada")
```

### 4.2. Processos C4 — nível 2

Um único projeto/JAR, instanciado em processos separados; não criar microserviços.

```mermaid
C4Container
  title Processos OTT
  Person(operator, "Operador", "Inicia papéis")
  System_Boundary(ott, "OTT Java") {
    Container(boot, "Bootstrap", "Java/TCP", "Consulta imutável de vizinhos")
    Container(sources, "Origens S1/S2", "Java/TCP/UDP", "A/B e C/D, fontes MJPEG")
    Container(relays, "Relays", "Java/TCP/UDP", "Rotas, árvores e replicação")
    Container(clients, "Clientes", "Java/Swing", "Subscrição e reprodução")
  }
  Rel(operator, sources, "Configura e inicia")
  Rel(sources, boot, "Descoberta inicial", "TCP curto")
  Rel(relays, boot, "Descoberta inicial", "TCP curto")
  Rel(clients, boot, "Descoberta inicial", "TCP curto")
  Rel(sources, relays, "Controlo e vídeo pela árvore", "TCP/UDP")
  Rel(relays, clients, "Controlo e vídeo pela árvore", "TCP/UDP")
```

| Componente | Responsabilidade/fronteira |
|---|---|
| app | CLI, composição e encerramento; validar antes de abrir sockets |
| config | Properties/deployment/RuntimeConfiguration imutáveis, sem rede ou bytes de media |
| bootstrap | Localizar vizinhos configurados; sem membros vivos, métricas ou rotas |
| transport | TCP/framing/filas/escrita confirmada; não escolhe destinos |
| overlay | Handshake, unicidade, reconexão e eventos |
| monitoring | Sondas TCP e RTT EWMA; sem estimar perda UDP/capacidade |
| routing | Candidatos/path vector, procura, ACK/leases e troca confirmada |
| streaming | Codec UDP, replicação por snapshot e counters; relay não reagrupa JPEG |
| server | Validar/ler media e emitir com pacing só com procura confirmada |
| client | Selecionar, reconstituir/descodificar e apresentar no EDT |
| tests/experiments/CORE/delivery | Provas e artefactos, sem resultados presumidos |

### 4.3. Sequências críticas

```mermaid
sequenceDiagram
  participant N as Nó
  participant B as Bootstrap
  participant P as Vizinho
  N->>B: REGISTER
  B->>B: Validar e consultar grafo imutável
  B-->>N: REGISTER_OK (inclui offline; instanceId zero)
  B->>B: sendAndFlush concluído
  B-->>N: EOF da consulta
  N->>P: HELLO (menor nodeId inicia)
  P-->>N: HELLO_OK
  Note over N,P: Comunicam/reconectam sem bootstrap
```

```mermaid
sequenceDiagram
  participant S as Origem
  participant R as Relay
  participant C1 as Cliente 1
  participant C2 as Cliente 2
  S->>R: ANNOUNCE (epoch, seq, path, custo)
  R->>C1: ANNOUNCE com path e RTT atualizados
  R->>C2: ANNOUNCE com path e RTT atualizados
  C1->>R: ACTIVATE com prefixo esperado
  R->>S: ACTIVATE agregado
  S-->>R: ACK
  R-->>C1: ACK
  C2->>R: ACTIVATE compatível
  R-->>C2: ACK de ramo confirmado
  S->>R: Uma cópia UDP
  R->>C1: Uma cópia UDP
  R->>C2: Uma cópia UDP
  C1->>R: DEACTIVATE
  Note over R,C2: C2 continua
  C2->>R: DEACTIVATE ou lease expira
  R->>S: DEACTIVATE da última procura
```

```mermaid
sequenceDiagram
  participant N as Nó
  participant O as Parent antigo
  participant P as Alternativa
  Note over N,P: Melhoria sustentada ou falha TCP; falha ignora histerese
  N->>P: ACTIVATE com caminho/epoch válidos
  P-->>N: ACK correlacionado
  N->>N: Trocar snapshot confirmado
  N->>O: DEACTIVATE se acessível
  Note over N,P: UDP-only com TCP saudável não dispara este fluxo
```

## 5. Registo de decisões

Todas as ADR têm driver, alternativa real e prova. Aceite consolida o plano ou
as respostas recebidas; não dispensa revisão de artefactos nem afirma código pronto.

<a id="adr-001"></a>
### ADR-001 — Java 21 e Maven

- **Estado:** Aceite.
- **Contexto e drivers:** A base já usa Java release 21 e Maven; a linguagem é livre no PDF. Drivers: NFR-004, REQ-021.
- **Decisão:** Manter Java 21 e o POM existente, sem dependências runtime novas; JUnit apenas em testes.
- **Alternativas rejeitadas:** Python: obriga a descartar base/testes sem necessidade do enunciado.
- **Consequências, riscos e trade-offs:** Reutiliza trabalho e biblioteca padrão; exige JDK 21 e java.desktop no ambiente CORE.
- **Impacto:** componentes config, protocol, transport, app; ficheiros `Projeto/pom.xml`; origem TASK-001, TASK-025.
- **Como validar:** V-001, V-025. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-002"></a>
### ADR-002 — TCP de controlo e UDP de vídeo

- **Estado:** Aceite.
- **Contexto e drivers:** Sinalização precisa de ordem; vídeo privilegia atualidade em vez de entrega tardia. Drivers: REQ-003, REQ-015, NFR-001.
- **Decisão:** Usar TCP full-duplex persistente entre vizinhos e datagramas UDP próprios para vídeo; bootstrap usa consulta TCP curta.
- **Alternativas rejeitadas:** Tudo TCP: retransmissões/filas propagam atraso de vídeo. Tudo UDP: exige fiabilidade própria para controlo.
- **Consequências, riscos e trade-offs:** Dois endpoints e tratamento explícito de perda/reordenação; UDP não garante qualidade ou entrega.
- **Impacto:** componentes transport, streaming, client; ficheiros `transport/Transport.java`, `streaming/StreamPacket.java`; origem TASK-005, TASK-019, TASK-021, TASK-022.
- **Como validar:** V-005, V-019, V-021, V-022. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-003"></a>
### ADR-003 — Bootstrap por grafo permitido — registo histórico

- **Estado:** Substituída — substituída por [ADR-013](#adr-013).
- **Contexto e drivers:** A opção original foi refinada pela instrução explícita que limita o bootstrap. Drivers: REQ-004.
- **Decisão:** Esta entrada deixa de orientar implementação; aplicar ADR-013, que mantém grafo configurado e exclui membership vivo.
- **Alternativas rejeitadas:** Registo central com leases: contraria a correção explícita do utilizador.
- **Consequências, riscos e trade-offs:** Preserva histórico sem dois contratos concorrentes de descoberta.
- **Impacto:** componentes bootstrap; ficheiros `bootstrap/BootstrapServer.java`; origem TASK-006.
- **Como validar:** V-006. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-004"></a>
### ADR-004 — Anúncios path vector e custo RTT

- **Estado:** Aceite.
- **Contexto e drivers:** Existem caminhos alternativos e um anúncio melhor pode chegar depois do primeiro. Drivers: REQ-005, REQ-006, REQ-014, NFR-003, REQ-016, REQ-019.
- **Decisão:** Guardar candidato por vizinho/stream; somar RTT EWMA, desempatar por saltos e ID; reenviar primeira chegada e melhorias estritas da geração.
- **Alternativas rejeitadas:** Saltos apenas: ignora variação de atraso. Link-state global/Dijkstra: requer disseminação e estado globais adicionais.
- **Consequências, riscos e trade-offs:** Paths/cache aumentam estado; prefixos têm de ser validados na ativação. RTT não mede capacidade ou perda UDP.
- **Impacto:** componentes monitoring, routing, streaming; ficheiros `monitoring/NetworkMonitor.java`, `routing/RoutingService.java`, `routing/RoutingTable.java`; origem TASK-010, TASK-011, TASK-012, TASK-013.
- **Como validar:** V-010, V-011, V-012, V-013. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-005"></a>
### ADR-005 — Árvores sob procura, ACK, revisões e leases

- **Estado:** Aceite.
- **Contexto e drivers:** Clientes partilham troncos; crashes e mensagens atrasadas não podem deixar ramos fantasma. Drivers: REQ-007, REQ-011, REQ-017, NFR-003, REQ-010, NFR-002.
- **Decisão:** Manter um upstream confirmado e conjuntos de downstream/consumidores por stream; ativar só após ACK compatível, renovar e podar procura agregada.
- **Alternativas rejeitadas:** Subscrição por cliente final a montante duplica tráfego; só DEACTIVATE sem lease não limpa crashes.
- **Consequências, riscos e trade-offs:** Mais estados e correlação; tráfego transitório nos dois ramos é permitido numa troca confirmada, cópia única em estado estável.
- **Impacto:** componentes routing; ficheiros `routing/Route.java`, `routing/Subscription.java`, `routing/RoutingService.java`; origem TASK-014, TASK-015, TASK-016, TASK-017.
- **Como validar:** V-014, V-015, V-016, V-017. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-006"></a>
### ADR-006 — MJPEG independente, UDP próprio e Swing

- **Estado:** Aceite.
- **Contexto e drivers:** Perfil docente confirmado usa cinco dígitos ASCII seguidos de JPEG; o PDF não impõe RTP. Drivers: REQ-015, REQ-018.
- **Decisão:** Ler esse perfil com limites, usar frames independentes e player Swing; relays reenviam bytes sem descodificar JPEG.
- **Alternativas rejeitadas:** RTP completo/RTSP: compatibilidade não exigida e trabalho extra. Codecs interframe: dependências e recuperação mais complexas.
- **Consequências, riscos e trade-offs:** Mais banda; um fragmento perdido pode descartar o frame. GUI real e quatro conteúdos continuam obrigatórios na demonstração adotada.
- **Impacto:** componentes server, streaming, client; ficheiros `server/VideoSource.java`, `client/VideoPlayer.java`; origem TASK-019, TASK-020, TASK-021, TASK-022, TASK-023, TASK-024.
- **Como validar:** V-019, V-020, V-021, V-022, V-023, V-024. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-007"></a>
### ADR-007 — Propriedades UTF-8 e binário sem dependências runtime

- **Estado:** Aceite.
- **Contexto e drivers:** Não existe obrigação JSON; as propriedades e o codec já estão implementados. Drivers: REQ-021, NFR-004.
- **Decisão:** Manter .properties para configuração e tipos binários explícitos para controlo/dados; nunca ObjectInputStream da rede.
- **Alternativas rejeitadas:** JSON com biblioteca externa é viável, mas acrescenta dependência sem satisfazer necessidade adicional.
- **Consequências, riscos e trade-offs:** Contratos e validações próprios têm de ser testados; propriedades operacionais são estendidas por ADR-016.
- **Impacto:** componentes config, protocol; ficheiros `config/ConfigurationLoader.java`, `protocol/MessageCodec.java`; origem TASK-003, TASK-004, TASK-019, TASK-032.
- **Como validar:** V-003, V-004, V-019, V-032. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-008"></a>
### ADR-008 — Testes incrementais e aceitação no CORE

- **Estado:** Aceite.
- **Contexto e drivers:** Documentação ou build sem testes não demonstram interações distribuídas. Drivers: NFR-005, CON-001, REQ-020, REQ-021.
- **Decisão:** Validar cada incremento com oráculo próprio, integração progressiva, GUI e os três cenários CORE antes de alegar conclusão integrada.
- **Alternativas rejeitadas:** Testar só no fim aumenta custo de diagnóstico; usar só loopback não comprova a bancada requerida.
- **Consequências, riscos e trade-offs:** Mais recolha de evidência; permite separar erro local, controlo, vídeo e underlay.
- **Impacto:** componentes tests, experiments; ficheiros `Projeto/src/test/java`, `CORE/topologies`, `experiments/`; origem TASK-001, TASK-004, TASK-005, TASK-009, TASK-018, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028.
- **Como validar:** V-001, V-004, V-005, V-009, V-018, V-024, V-025, V-026, V-027, V-028. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-009"></a>
### ADR-009 — Fixtures independentes e perfil confirmado

- **Estado:** Aceite.
- **Contexto e drivers:** O encoder não pode ser o oráculo dos próprios bytes; extensão Mjpeg não define container por si. Drivers: REQ-018, REQ-021, NFR-005.
- **Decisão:** Preservar as 45 fixtures e manifesto como referências independentes e o perfil de cinco dígitos; interpretar os tipos atuais com ADR-013.
- **Alternativas rejeitadas:** Gerar expected bytes com o encoder esconde erros simétricos; presumir JPEG sem prefixos contradiz os bytes observados.
- **Consequências, riscos e trade-offs:** Alterações legítimas de contrato requerem revisão de fixtures/proveniência; dados sintéticos UDP não provam JPEG ou reprodução.
- **Impacto:** componentes protocol, server, tests; ficheiros `Projeto/src/test/resources/protocol`, `server/VideoSource.java`; origem TASK-002, TASK-004, TASK-019, TASK-020.
- **Como validar:** V-002, V-004, V-019, V-020. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-010"></a>
### ADR-010 — Carga estrita e configuração imutável

- **Estado:** Aceite.
- **Contexto e drivers:** Erros de grafo, UUID e endpoints devem falhar antes de abrir sockets. Drivers: REQ-001, REQ-004, REQ-012, REQ-013, REQ-021.
- **Decisão:** Rejeitar chaves desconhecidas/duplicadas/inaplicáveis, validar deployment e devolver records/cópias imutáveis com erros agregados; estender apenas as chaves de ADR-016.
- **Alternativas rejeitadas:** Defaults implícitos para identidades/portas ou aceitação permissiva ocultam erro e colisões.
- **Consequências, riscos e trade-offs:** Carga offline não comprova DNS, IP local, symlinks reais ou conteúdo de vídeos.
- **Impacto:** componentes config; ficheiros `config/ConfigurationLoader.java`, `config/NodeConfiguration.java`; origem TASK-003, TASK-032.
- **Como validar:** V-003, V-032. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-011"></a>
### ADR-011 — Reutilizar os XML CORE existentes

- **Estado:** Aceite.
- **Contexto e drivers:** O utilizador já escolheu os cenários existentes; overlay não é cópia de links IP. Drivers: CON-001, REQ-020, NFR-004.
- **Decisão:** Reutilizar cenario1/2/3.xml, mapear processos/IP/portas e só adaptar o mínimo se uma limitação concreta o exigir, preservando o original.
- **Alternativas rejeitadas:** Gerar outras topologias por defeito descarta preparação e pode confundir underlay/overlay.
- **Consequências, riscos e trade-offs:** Relays podem correr em routers Linux do CORE; IPs e diversidade de caminhos têm de ser verificados em execução.
- **Impacto:** componentes CORE, experiments; ficheiros `CORE/topologies/cenario1.xml`, `CORE/topologies/cenario2.xml`, `CORE/topologies/cenario3.xml`; origem TASK-025, TASK-026, TASK-027.
- **Como validar:** V-025, V-026, V-027. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-012"></a>
### ADR-012 — Codec separado de transporte e contexto

- **Estado:** Aceite.
- **Contexto e drivers:** O stream TCP pode fragmentar/juntar mensagens; formato válido não autoriza uma operação. Drivers: REQ-021, NFR-005.
- **Decisão:** Preservar framing 37..65536, UTF-8 estrito, IDs explícitos e distinção EOF limpo/truncatura/formato; handlers verificam identidade, caminhos e estado.
- **Alternativas rejeitadas:** Misturar codec e sockets dificulta testar bytes; usar writeUTF ou ordinal altera o contrato.
- **Consequências, riscos e trade-offs:** Codec e runtime têm testes e responsabilidades distintos; 16 tipos ativos e código 3 rejeitado.
- **Impacto:** componentes protocol, transport, overlay; ficheiros `protocol/MessageCodec.java`, `protocol/ControlMessage.java`; origem TASK-004, TASK-005, TASK-007.
- **Como validar:** V-004, V-005, V-007. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-013"></a>
### ADR-013 — Bootstrap só para localização inicial

- **Estado:** Aceite.
- **Contexto e drivers:** Instrução explícita anterior do utilizador retirou renovação e estado vivo do bootstrap. Drivers: REQ-004, REQ-002, INT-001.
- **Decisão:** REGISTER/REGISTER_OK consultam grafo imutável, incluindo offline com instanceId zero; responder e fechar. Não guardar membros, leases, sondas, saída ou rotas.
- **Alternativas rejeitadas:** Membership central com heartbeat/lease volta a criar a dependência operacional que foi excluída.
- **Consequências, riscos e trade-offs:** Nós com lista conservada reconectam sem bootstrap; novos processos sem lista precisam da descoberta inicial.
- **Impacto:** componentes bootstrap, overlay; ficheiros `bootstrap/BootstrapServer.java`, `overlay/NeighborManager.java`; origem TASK-006, TASK-007, TASK-008, TASK-009.
- **Como validar:** V-006, V-007, V-008, V-009. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

Clarificação aprovada CP-01: a consulta inicial usa nodeId, com validação de
senderId/Endpoint.nodeId e dos endpoints configurados. Mantêm-se REGISTER,
REGISTER_OK e o envelope v1. O IP remoto está disponível no socket, mas não é
a chave de identidade: vários processos podem partilhar IP e um nó pode usar
interfaces diferentes. Usar só o IP para desencadear uma resposta sem pedido
exigiria outro protocolo; mudar apenas a pesquisa não evita a descodificação
já feita pelo transporte. Aceita-se o custo da leitura da consulta inicial,
sem alegar benefício de desempenho medido para a alternativa rejeitada.

<a id="adr-014"></a>
### ADR-014 — TCP assíncrono com recursos limitados

- **Estado:** Aceite.
- **Contexto e drivers:** O transporte existente usa leitor/escritor exclusivos e queues limitadas. Drivers: REQ-003, REQ-021, NFR-003.
- **Decisão:** Manter dials assíncronos, ordem de callbacks por ligação, reservas limitadas e shutdown com deadline; send=ACCEPTED continua a significar enfileiramento.
- **Alternativas rejeitadas:** Escritas bloqueantes no handler ou filas ilimitadas comprometem progresso e memória.
- **Consequências, riscos e trade-offs:** Overflow fecha só a ligação afetada; threads virtuais não dispensam limites; timeout/callback preso devem ser explícitos.
- **Impacto:** componentes transport; ficheiros `transport/Connection.java`, `transport/Transport.java`; origem TASK-005, TASK-006, TASK-008.
- **Como validar:** V-005, V-006, V-008. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-015"></a>
### ADR-015 — Confirmação assíncrona de escrita da resposta

- **Estado:** Aceite.
- **Contexto e drivers:** Fechar depois de send=ACCEPTED pode descartar a resposta do bootstrap. Drivers: REQ-004, REQ-021, NFR-003.
- **Decisão:** Adicionar Connection.sendAndFlush(ControlMessage): CompletableFuture<Void>; concluir no escritor após write/flush completos e só então fechar a consulta, com prazo finito.
- **Alternativas rejeitadas:** Esperar por queuedMessages=0 não prova escrita; bloquear callback pode impedir progresso. Um novo ACK remoto não é necessário para esta garantia local.
- **Consequências, riscos e trade-offs:** Falha/overflow/close/shutdown terminam futures; cancelamento não promete desfazer bytes já enviados. Escrita concluída não é entrega/ACK remoto.
- **Impacto:** componentes transport, bootstrap; ficheiros `transport/Connection.java`, `bootstrap/BootstrapServer.java`; origem TASK-006.
- **Como validar:** V-005, V-006. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-016"></a>
### ADR-016 — Parâmetros centrais e overrides validados

- **Estado:** Aceite.
- **Contexto e drivers:** A resposta 2A aprovou corrigir a ausência de parametrização no loader. Drivers: REQ-024, REQ-021, NFR-001, INT-002.
- **Decisão:** Adicionar RuntimeConfiguration imutável, defaults e chaves do secção 6.3; aplicar validação de tipos/papéis/relações antes de sockets e injetar valores nos consumidores.
- **Alternativas rejeitadas:** Constantes dispersas exigem recompilar experiências; propriedades permissivas ou wire limits configuráveis permitem estados incompatíveis.
- **Consequências, riscos e trade-offs:** Nova tarefa TASK-032 e regressão dos perfis antigos; afinação não altera formatos v1, identidade ou hard caps.
- **Impacto:** componentes config, app, monitoring, routing, streaming; ficheiros `config/RuntimeConfiguration.java`, `config/ConfigurationLoader.java`, `config/NodeConfiguration.java`, `app/OttApplication.java`; origem TASK-032, TASK-008, TASK-010, TASK-017, TASK-021, TASK-022.
- **Como validar:** V-032, V-008, V-010, V-017, V-021, V-022. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-017"></a>
### ADR-017 — Um projeto com componentes e proprietário serial do estado

- **Estado:** Aceite.
- **Contexto e drivers:** Vizinhos, rotas e subscrições são alterados por eventos concorrentes. Drivers: REQ-001, REQ-005, NFR-004, REQ-021.
- **Decisão:** Manter um JAR/processos por papel e os pacotes atuais; um executor serial por nó possui o estado e publica snapshots imutáveis para UDP.
- **Alternativas rejeitadas:** Microserviços ou locks em todos os handlers acrescentam coordenação sem necessidade; mutação direta por I/O cria corridas.
- **Consequências, riscos e trade-offs:** Fila de eventos é limitada e callbacks não bloqueiam; saturação é erro operacional observado.
- **Impacto:** componentes app, overlay, routing, streaming; ficheiros `app/OttApplication.java`, `overlay/OverlayNode.java`, `routing/RoutingTable.java`; origem TASK-008, TASK-011, TASK-021.
- **Como validar:** V-008, V-011, V-021. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-018"></a>
### ADR-018 — Estado volátil e identidades por stream/execução

- **Estado:** Aceite.
- **Contexto e drivers:** Um reinício não pode reativar dados, rotas ou subscrições de uma execução anterior. Drivers: REQ-005, REQ-012, REQ-013, NFR-003.
- **Decisão:** Guardar estado operacional só em memória; nodeId é estável, instanceId/connectionId e serverEpoch distinguem execuções; streamId separa sequências, árvores e buffers.
- **Alternativas rejeitadas:** Persistir rotas/leases exige recuperação transacional e pode restaurar estado obsoleto; usar título como chave causa colisões.
- **Consequências, riscos e trade-offs:** Reinício reconstrói estado e interrompe a stream dessa origem; a época é comum às streams da mesma origem, mas nunca chave única de dedup.
- **Impacto:** componentes config, overlay, routing, streaming; ficheiros `overlay/Neighbor.java`, `routing/Route.java`, `streaming/StreamPacket.java`; origem TASK-007, TASK-011, TASK-012, TASK-014, TASK-022.
- **Como validar:** V-007, V-011, V-012, V-014, V-022. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-019"></a>
### ADR-019 — Handshake, iniciador determinístico e reconexão direta

> Substituição parcial por [ADR-035 Aceite](#adr-035) para IMP-035.
> As cláusulas históricas abaixo mantêm-se fora do delta de reparação20/
> admissão cooperativa/tipos e máscaras identificado na ADR-035.

- **Estado:** Aceite.
- **Contexto e drivers:** Arranques simultâneos e callbacks de ligações antigas podem duplicar ou apagar vizinhos. Drivers: REQ-002, REQ-003, REQ-004, NFR-003.
- **Decisão:** Só o menor nodeId inicia o canal; HELLO valida grafo/endpoint/instância; uma conexão confirmada por par, retries com backoff/jitter e comparação de connectionId/instanceId.
- **Alternativas rejeitadas:** Primeiro socket que chega é não determinístico; nova consulta bootstrap a cada falha contraria ADR-013.
- **Consequências, riscos e trade-offs:** Nova instância exige renegociar subscrições. Um ID já vivo não é resolvido por registo central ou autenticação criptográfica.
- **Impacto:** componentes overlay, transport; ficheiros `overlay/NeighborManager.java`, `overlay/Neighbor.java`; origem TASK-007, TASK-008.
- **Como validar:** V-007, V-008. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

Clarificações aprovadas CP-02/03: regresso e entrada tardia abrangem IDs já
configurados. Um reinício mantém nodeId, cria nova instanceId e requer consulta
inicial ao bootstrap; só o processo que conservou a lista em memória pode
reconectar diretamente sem bootstrap. TASK-007/016 já cobrem esse âmbito.
Recuperar ligações permitidas e escolher caminhos alternativos não cria novas
vizinhanças. Arestas fora do grafo, mesmo entre IDs conhecidos, ficam adiadas;
sem caminho válido até à mesma origem mantém-se UNAVAILABLE até surgir um
caminho confirmável. O regresso de um relay não força troca de parent: aplicam-se
validação, ACK e histerese quando o upstream atual continua válido.

<a id="adr-020"></a>
### ADR-020 — Erros tipados, falhas locais e shutdown limitado

- **Estado:** Aceite.
- **Contexto e drivers:** Entrada inválida ou peer lento não deve matar o nó nem bloquear outras streams. Drivers: REQ-021, NFR-003, REQ-001.
- **Decisão:** Usar os códigos de erro existentes, correlação requestId e razões locais; configurar antes de sockets, isolar falhas de ligação/stream e encerrar recursos com prazo.
- **Alternativas rejeitadas:** Exceções/stack traces na rede expõem detalhes e não são contrato; retries ou joins ilimitados impedem terminação.
- **Consequências, riscos e trade-offs:** Sem resposta ERROR se o envelope for inseguro; intenção de consumo sobrevive a indisponibilidade, não a subscrição de uma conexão morta.
- **Impacto:** componentes protocol, transport, app, routing, client; ficheiros `protocol/ErrorCode.java`, `transport/Connection.java`, `app/OttApplication.java`; origem TASK-004, TASK-005, TASK-008, TASK-016, TASK-024.
- **Como validar:** V-004, V-005, V-008, V-016, V-024. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-021"></a>
### ADR-021 — Segurança de laboratório e validação de fronteiras

- **Estado:** Aceite.
- **Contexto e drivers:** O âmbito é laboratório controlado; não há exigência de contas/TLS. Drivers: REQ-021, CON-001, NFR-003.
- **Decisão:** Validar allowlist/contexto HELLO, endpoints UDP, paths de media e comprimentos antes de alocar; não alegar autenticação criptográfica ou confidencialidade.
- **Alternativas rejeitadas:** TLS/contas/chaves próprias acrescentam âmbito; confiar cegamente em mensagens compromete consistência e recursos.
- **Consequências, riscos e trade-offs:** Spoofing em rede hostil fica por resolver; exposição pública exige nova ADR. Bootstrap sem membresia e dados UDP não criam autorização.
- **Impacto:** componentes config, overlay, streaming, server; ficheiros `config/ConfigurationLoader.java`, `overlay/NeighborManager.java`, `streaming/StreamForwarder.java`, `server/VideoSource.java`; origem TASK-003, TASK-007, TASK-019, TASK-020, TASK-021.
- **Como validar:** V-003, V-007, V-019, V-020, V-021. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-022"></a>
### ADR-022 — Observabilidade local e experiências reproduzíveis

- **Estado:** Aceite.
- **Contexto e drivers:** É necessário distinguir RTT, perda de datagramas, frame incompleto e frame não mostrado. Drivers: NFR-005, REQ-008, REQ-023.
- **Decisão:** Registar eventos com nó/instância/stream/request, custos e motivo de troca; expor snapshots de métricas/counters e recolher manifestos RUN-ID, CSV e capturas nas experiências.
- **Alternativas rejeitadas:** Usar apenas FPS visual não atribui causas; uma stack externa de métricas acrescenta dependências sem requisito.
- **Consequências, riscos e trade-offs:** Contadores acumulados precisam de deltas; capturas underlay não contam como transmissões overlay distintas. Sem relógio comum não medir atraso unidirecional.
- **Impacto:** componentes monitoring, app, streaming, experiments; ficheiros `monitoring/LinkMetrics.java`, `app/OttApplication.java`, `streaming/StreamForwarder.java`, `experiments/`; origem TASK-008, TASK-010, TASK-013, TASK-021, TASK-028.
- **Como validar:** V-008, V-010, V-013, V-021, V-028. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-023"></a>
### ADR-023 — Entrega reproduzível, artigo e integração Git

- **Estado:** Aceite.
- **Contexto e drivers:** A entrega tem formato/nome/reprodução próprios e revisão da equipa. Drivers: CON-002, CON-003, CON-004, CON-005, CON-006, CON-007, REQ-022, REQ-023.
- **Decisão:** Produzir artigo até 12 páginas, com o template LaTeX fornecido por Luis em `Projeto/docs/Report` para IMP-030, preservando a identidade visual e PL3/G30. Q-C-66 substitui a adoção interna da classe LNCS pela classe `article` do template. LNCS permanece recomendado pelo enunciado. Validar o ZIP por extração limpa, usar nomes reais, preservar revisão por TASK e integração na base comum. A submissão é humana.
- **Alternativas rejeitadas:** Só entregar JAR omite fontes/configuração; upload automatizado exige credenciais e não substitui confirmação. Trabalhar todos no mesmo checkout mistura alterações.
- **Consequências, riscos e trade-offs:** Gates de PL/grupo/prazo/créditos e submissão permanecem. Branches sugeridas por TASK; commits só quando autorizados.
- **Impacto:** componentes delivery, report, team; ficheiros `README.md`, `docs/team/00-COORDINATION.md`, `experiments/`; origem TASK-009, TASK-018, TASK-029, TASK-030, TASK-031.
- **Como validar:** V-009, V-018, V-029, V-030, V-031. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-024"></a>
### ADR-024 — ADD mestre e incrementos atómicos rastreáveis

- **Estado:** Aceite.
- **Contexto e drivers:** As decisões estavam distribuídas e alguns bolts agregavam tarefas extensas. Drivers: INT-001, INT-002, NFR-005.
- **Decisão:** Construction consulta add.md primeiro; executar uma tarefa IMP S/M por bolt, com dependências, decisões e critérios explícitos; manter aliases TASK/REQ e atualizar índices/validador.
- **Alternativas rejeitadas:** Manter documentos e bolts como autoridades paralelas permite divergência; renumerar os IDs existentes quebra referências.
- **Consequências, riscos e trade-offs:** Mais incrementos e índices derivados; decisões inviáveis exigem parar a parte afetada, propor substituição e aguardar aprovação, sem alterar silenciosamente o âmbito.
- **Impacto:** componentes planning; ficheiros `add.md`, `specs.md`, `memory-bank/bolts`, `scripts/validate-planning.py`; origem TASK-001, TASK-032.
- **Como validar:** V-ADD, V-032. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-025"></a>
### ADR-025 — Sem recuperação automática de falha exclusiva UDP

- **Estado:** Aceite.
- **Contexto e drivers:** Resposta 3B: o controlo TCP pode estar saudável enquanto dados UDP se perdem. Drivers: CON-008, REQ-008, REQ-009.
- **Decisão:** Manter deteção por TCP/sondas; testar bloqueio apenas UDP como limitação assumida. Não adicionar watchdog, feedback de vídeo ou novas mensagens para rerouting.
- **Alternativas rejeitadas:** Deteção de silêncio UDP poderia recuperar mais falhas, mas exigiria política de falsos positivos e novo mecanismo fora da opção aprovada.
- **Consequências, riscos e trade-offs:** Pode ocorrer interrupção indefinida de vídeo com parent TCP ativo. Descarte/counters não significam recuperação; resultado deve constar da avaliação.
- **Impacto:** componentes monitoring, routing, experiments; ficheiros `monitoring/NetworkMonitor.java`, `docs/tasks/PHASE-06/TASK-026.md`; origem TASK-010, TASK-016, TASK-026, TASK-028.
- **Como validar:** V-010, V-016, V-026, V-028. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.

<a id="adr-026"></a>
### ADR-026 — Qualidade sem ferramentas ou limiar percentual novos

- **Estado:** Aceite.
- **Contexto e drivers:** Resposta 4A mantém a estratégia existente; o enunciado não fixa percentagem de cobertura. Drivers: CON-009, REQ-021, NFR-005.
- **Decisão:** Usar Maven/JUnit e validação de artefactos/casos críticos. Não introduzir CI, linter dedicado ou limiar global de cobertura nesta versão.
- **Alternativas rejeitadas:** JaCoCo/linters/CI podem ajudar, mas criam configuração/manutenção e não foram escolhidos para este âmbito.
- **Consequências, riscos e trade-offs:** Execuções e evidência têm de ser feitas/registadas; ausência de pipeline não dispensa regressão, revisão, GUI ou CORE.
- **Impacto:** componentes tests, planning; ficheiros `Projeto/pom.xml`, `scripts/validate-planning.py`; origem TASK-001, TASK-004, TASK-005, TASK-032.
- **Como validar:** V-001, V-004, V-005, V-032, V-ADD. Cumprir os critérios IMP e os oráculos das secções 8–9 com resultado e limites registados.


<a id="adr-033"></a>
### ADR-033 — Descoberta extra por divulgação de vizinhos e cache limitada

> Substituição parcial por [ADR-035 Aceite](#adr-035) para IMP-035.
> As cláusulas históricas abaixo mantêm-se fora do delta de reparação20/
> admissão cooperativa/tipos e máscaras identificado na ADR-035.

> Transporte separado e ativação opcional suspensos pelo utilizador;
> [ADR-034](#adr-034) Aceite substitui esses pontos e o contrato TCP v1. As aprovações e escolhas OTD1 abaixo são históricas. Cache,
> TTL, proveniência e callbacks mantêm-se; gate satisfeito só para Implement de IMP-034.

- **Estado:** Aceite.
- **Contexto e drivers:** O utilizador substituiu o catálogo inicial pela aprendizagem de candidatos através dos vizinhos diretos antes das falhas, mantendo o bootstrap apenas para arranque. Drivers: REQ-025.
- **Decisão:** No modo extra opt-in, propor consultas OTD1 isoladas em TCP na dataPort já anunciada, vinculadas ao HELLO atual; v1 e UDP OTT1 conservam bytes, códigos e caps. Divulgar só adjacências ACTIVE, com geração por sessão, TTL local de 60 s, cache de 128 candidatos e quatro fontes por candidato. A morte do anunciante não apaga claims válidos. Partilhar o orçamento físico TCP existente e limitar frequência, consultas, filas e jobs. Em IMP-035, permitir novas arestas apenas por candidatos aprendidos válidos e admissão explícita; manter o menor nodeId como iniciador do controlo, com intenção de reparação possível por qualquer extremo. Admitir extra.discovery.enabled como única chave adicional à lista de ADR-010/016, apenas nos papéis overlay, sem alterar as 30 chaves/defaults existentes ou permitir afinação de formatos/caps.
- **Alternativas rejeitadas:** Um catálogo global de endpoints no arranque foi substituído pelo utilizador. Consultar novamente o bootstrap foi rejeitado. Reutilizar tipos v1, negociar por payload HELLO modificado ou autodetetar codecs no controlo alteraria o contrato base. Uma nova porta arbitrária exigiria informação adicional de localização. Propagar a cache como adjacência direta ultrapassaria a descoberta local pretendida.
- **Consequências, riscos e trade-offs:** O extra requer TCP livre na dataPort, configuração compatível e aprendizagem anterior às falhas. Não há autenticação criptográfica; o token HELLO correlaciona contexto e não prova honestidade do anunciante. Conflitos ficam indisponíveis, informação expira e saturação pode impedir descoberta. ADR-010/016 conservam a validação estrita e a configuração base, com a única chave opt-in adicional definida aqui. ADR-019 e CP-02/03 conservam a base; a exceção de admissão fora do grafo só pode ser implementada após aprovação desta ADR e dos contratos afetados. IMP-034 não cria arestas; IMP-035 exige o seu contrato de intenção/admissão revisto.
- **Impacto:** config, overlay, app, protocol, transport; TASK-033 e TASK-034. Ficheiros nos IMP-034/035.
- **Como validar:** V-033, V-034, regressão base e integração futura com routing/streaming.

#### Alcance proposto da ADR-033 face à base aceite

ADR-033 e contratos do IMP-034 **Aceites**, com aprovação registada em 2026-11-11T13:57:14Z.
G-EXTRA-ADR satisfeito para IMP-034. O contrato de reparação de IMP-035 mantém
o seu checkpoint próprio. Design e Q-C-17 aprovados pelo utilizador,
com registo em 2026-11-11T13:38:55Z; a aprovação formal ADR/contratos é o próximo
checkpoint antes de Implement. [Revisão ADR](memory-bank/bolts/034-overlay-extra/adr-review.md).
Contrato detalhado: [Design IMP-034](memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md)
e [interfaces propostas](docs/07-API-AND-INTERFACES.md#extra-01--contrato-otd1-proposto).

| Regra aceite | Modo base | Exceção proposta só no extra |
|---|---|---|
| ADR-010/016, lista de configuração | Validação estrita e 30 chaves/defaults existentes. | Apenas extra.discovery.enabled adicional nos papéis overlay; booleana, default false, sem alargar caps ou alterar wire por tuning. |
| ADR-019, grafo/endpoint no HELLO | Admissão limitada aos pares configurados. | IMP-034 só aprende, sem admitir; IMP-035 poderá admitir par fora do grafo a partir de cache válida e contrato próprio aprovado. |
| ADR-019, menor nodeId inicia | Mantido. | Mantido no controlo; uma intenção de reparação pode vir de qualquer extremo e desencadear o iniciador permitido. Não exigir que ambos percam todos os vizinhos. |
| CP-02, regresso de IDs configurados | Mantido, com instância nova e consulta inicial após reinício. | Um ID aprendido pode ser novo na lista local, mas não há entrada arbitrária de ID sem proveniência válida. Não migrar endpoints por anúncio. |
| CP-03, apenas alternativas configuradas | Mantido. | IMP-035 concretiza o extra adiado: S–C e R1–C são arestas realmente novas, após aprendizagem prévia e admissão limitada. |
| Bootstrap / identidade / unicidade | Sem membership, nodeId global, uma sessão por par. | Mantidos; sem redescoberta periódica pelo bootstrap. |

Proposta OTD1 v1: QUERY=1 e SNAPSHOT=2 num namespace isolado, framing u32,
magic OTD1, corpo 76..32768, identidades dos dois extremos, queryId e token do
HELLO atual. Snapshot completo até 63 vizinhos ACTIVE, generation positiva e
roles explícitos; sem TTL remoto, hearsay ou respostas ERROR. QUERY/flush/EOF,
validações e regras de comparação estão no Design. Desativado por default;
`extra.discovery.enabled` ativa apenas a política aprovada. TCP de controlo
continua a aceitar exclusivamente v1; UDP conserva dataPort/OTT1.

Cache: 128 IDs, quatro claims por ID, 60 s desde a consulta local; conflitos
não são utilizáveis e não renovam claims alheios. Cadência: elegibilidade por
vizinho a cada 5 s, saída global no máximo 4 consultas/s, entrada por sessão
no máximo 1/s e pausa de 30 s após falha. Até quatro canais/dials extra físicos
(2+2), fila de um frame mais o frame em escrita e orçamento TCP total comum
C<=64. Jobs DNS/bind continuam limitados e contam até terminação física.

G-EXTRA-ADR exige aprovação **desta ADR e dos contratos afetados** antes de
Implement. IMP-034 só introduz aprendizagem. O futuro contrato de intenção,
admissão e corridas de IMP-035 também precisa de revisão/aprovação antes desse
incremento; a aprovação de Design não o implementa nem fecha automaticamente o gate.


<a id="adr-034"></a>
### ADR-034 — Controlo TCP uniforme v2 e descoberta obrigatória

> Substituição parcial por [ADR-035 Aceite](#adr-035) para IMP-035.
> As cláusulas históricas abaixo mantêm-se fora do delta de reparação20/
> admissão cooperativa/tipos e máscaras identificado na ADR-035.

- **Estado:** Aceite
- **Contexto e drivers:** O utilizador interrompeu OTD1 separado e depois rejeitou a mistura operacional v1/v2. Fixa um programa/versão de JAR em todos os nós e decide migrar todo o controlo TCP, incluindo o bootstrap, para v2. O contrato v1 e as evidências são históricos; mantêm-se framing/caps, aprendizagem e isolamento de falhas. Drivers: REQ-025.
- **Decisão:** Propor um único contrato e codec operacional TCP v2 para REGISTER/REGISTER_OK/ERROR do bootstrap, HELLO/HELLO_OK, mensagens normais e descoberta. MessageType tem 18 códigos ativos explícitos (1,2,4..19), com 3 rejeitado; sem parser/encoder/CodecPolicy/runtime v1, namespace alternativo ou fallback. Conservar ControlMessage e APIs encode/decode/read/write, agora exclusivamente v2; readFrame partilha o mesmo parser e permite rejeição tipada de conteúdo extra. HELLO exige supported=required=selected=1 e bits reservados zero. Todos os overlay exigem descoberta e Q>=2 offline; ausência da antiga chave exige, true é redundante e false é erro agregado; Q=1 genérico/bootstrap permanece. Um TCP persistente por par, FIFO/writer comuns, margem M=1, quota extra enfileirada de um e quatro tickets físicos. Bootstrap mantém só consulta inicial do grafo imutável e fecho após write/flush v2, sem membership. Rejeitar tentativa inválida localmente, sem NeighborUp/FAILED global/FATAL/fim da CLI ou queda de sessões saudáveis; estado/retry por peer limitados com backoff existente. Conteúdo extra completo/corrente pode ser rejeitado atomicamente; framing/truncamento/identidade permanecem terminais no handle afetado. Conservar vetores v2 independentes e migrar testes preservando garantias; por decisão explícita Q-C-19, retirar os arquivos TCP v1 e a variante abandonada após validar a migração. UDP OTT1 de vídeo permanece inalterado. IMP-034 aprende; IMP-035 repara depois com checkpoint próprio.
- **Alternativas rejeitadas:** Misturar bootstrap/mensagens normais v1 com handshake/descoberta v2 foi substituído pela decisão explícita de contrato TCP único. Manter runtime v1, fallback, modo base opcional ou interoperabilidade com JAR antigo contraria o cenário operacional. OTD1 separado, outra fila/writer, negociação escondida em routing e falha global por input inválido de peer foram rejeitados. Atualizar apenas o byte de versão nas fixtures, sem oráculo independente e migração das garantias, não satisfaz a validação.
- **Consequências, riscos e trade-offs:** A migração autorizada abrange MessageCodec/MessageType/ControlMessage, bootstrap servidor/cliente, transporte, testes e recursos; não é só configuração. Assinaturas Java existentes permanecem quando compatíveis com o novo contrato, mas deixam de aceitar/emitir TCP v1. O enum passa de 16 a 18 tipos; HELLO/ACK têm novos payloads; restante semântica e hard caps preservados. TCP v1 é apenas entrada negativa de versão, sem sucesso via decoder legado; a retenção do arquivo foi dispensada explicitamente em Q-C-19. Testes de UTF-8/framing/tipos/EOF/flush/identidade/unicidade/FIFO/shutdown são reexpressos com vetores v2 independentes, sem exclusão ou enfraquecimento. As 50 fixtures TCP v2 independentes e as 16 UDP intactas formam o conjunto operacional. Os arquivos TCP v1 foram retirados no fecho a pedido explícito do utilizador; a origem das expectativas UDP mantém-se num manifesto de 16 vetores extraído da base integrada. Manter cache 128x4, TTL local 60 s, proveniência, gerações e retenção após morte. INCOMPATIBLE é por peer, distinto de ausência temporária, com uma tentativa/agendamento, backoff e reservas físicas existentes; CLI e peers saudáveis continuam. ADR-033 conserva aprovação histórica/políticas residuais; a revisão de transporte/ativação e o contrato misto anterior ficam substituídos só quando ADR-034 for aprovada. Nenhum outro IMP é iniciado.
- **Impacto:** bootstrap, config, overlay, protocol, transport; TASK-033/TASK-034. Âmbito completo em IMP-034; reparação continua no IMP-035.
- **Como validar:** V-033/D01–D12, fixtures v2 independentes, arquivo v1, regressão migrada, V-ADD, manual e revisão; V-034 posterior.

Contrato detalhado no [Design](memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md) e [interfaces](docs/07-API-AND-INTERFACES.md#extra-01-control-v2).
Aprovação explícita do utilizador registada em 2026-11-11T17:55:50Z: Design, ADR-034, 29 caminhos e migração de testes/recursos aceites; G-EXTRA-ADR satisfeito apenas para IMP-034. Retomar só Implement. ADR-033 mantém políticas residuais e aprovação histórica; contrato TCP v1/variante mista não autorizam nova implementação. IMP-035 conserva checkpoint próprio.

<a id="adr-035"></a>
### ADR-035 — Reparação direta na ligação iniciada pelo isolado

- **Estado:** Aceite
- **Contexto e drivers:** REQ-025 exige reparar S–C e S–R1–C com candidatos aprendidos antes das falhas, mesmos sobreviventes e bootstrap parado. O utilizador aprovou Design revisto, política cooperativa Q-C-22 e âmbito de 21 caminhos, pedindo apenas revisão ADR antes de Implement. Driver: REQ-025.
- **Decisão:** Manter HELLO5 no grafo configurado e menor nodeId como iniciador normal; permitir que qualquer isolado inicie REPAIR_HELLO20 e complete com HELLO_OK6 no mesmo TCP. Nas saídas concorrentes ainda pendentes, escolher menor originatorId; entrada escolhida bloqueia nova saída e ACTIVE nunca é substituída por tentativa tardia. Origem valida cache/proveniência/TTL; destino valida handshake, endpoint, identidade, capacidades, colisões e limites sem comprovar aprendizagem remota. Um codec TCP v2, 19 tipos 1,2,4..20 e código3 rejeitado; máscaras3 obrigatórias em HELLO5/20/ACK6, sem subconjunto ou fallback. Preservar framing, snapshots/cache/TTL/UDP, FIFO/flush, barreiras de dial, recursos físicos e shutdown.
- **Alternativas rejeitadas:** Menor ID universal com dial de retorno foi rejeitado pelo utilizador. Permissões/registry e quatro mensagens excedem a política cooperativa aprovada; cache recíproca impede unilateralidade. Sobrecarregar HELLO5 sem finalidade distinta ou substituir uma sessão ACTIVE enfraquece os contratos. Novo pool/listener/codec ou API de terminação não é necessário.
- **Consequências, riscos e trade-offs:** Substituição parcial aceite das ADR-019/033/034, preservando as restantes cláusulas e garantias. Design/política/21 caminhos e revisão ADR aprovados; só Implement autorizado, parando antes de Test. O destino não autentica criptograficamente a aprendizagem; esta confiança de laboratório foi aceite. Quatro fixtures de máscara migradas e 12 independentes acrescentadas: 78 operacionais, 62 TCP v2 e 16 UDP preservadas. V-034, regressão completa JDK21, manual humano com mortes reais, revisão final e integração continuam obrigatórios antes de DONE.
- **Impacto:** Componentes overlay, protocol, app e transport; TASK-034/IMP-035. Os 21 caminhos aprovados constam do IMP-035; sem alteração Java nesta revisão.
- **Como validar:** V-034, V-033, V-ADD; D01–D20/M01–M18, regressão atual, manual humano com mortes reais, revisão final e integração antes de DONE.

[Registo detalhado e substituição parcial](memory-bank/bolts/035-overlay-extra/adr-035-proposal.md); [revisão aprovada](memory-bank/bolts/035-overlay-extra/adr-review.md). ADR-035 Aceite substitui só as cláusulas identificadas de019/033/034. Aprovação registada em 2026-11-11T23:39:43Z; só Implement, parar antes de Test.

<a id="adr-037"></a>
### ADR-037 — Aprendizagem após perda confirmada de redundância

- **Estado:** Aceite
- **Contexto e drivers:** REQ-025/IMP-036 adiam a aquisição de candidatos até uma perda corrente reduzir o grau direto ACTIVE de pelo menos dois para um. As ADR-034/035 descrevem aprendizagem anterior às falhas; a substituição é apenas temporal. APIs reais A01–A08 conferidas e Q-C-61/62/63/64 aprovadas pelo utilizador.
- **Decisão:** Contexto local imutável de perda/sobrevivente no owner; consultas novas correlacionadas após a perda e refresh limitado enquanto a mesma Session for a única ACTIVE. Fechar autorização em redundância, isolamento, substituição ou shutdown sem resetar Peer/watermark nem retirar claims válidos. Preservar watermark de snapshot validado com filtros da cache, TTL original e reservas físicas. Reusar recovery.eligible após DNS e imediatamente antes de connect, só para reparação. Acrescentar DiscoveryAccepted local, imutável e limitado, após commit, com IDs efetivamente AVAILABLE; lista vazia não comprova aprendizagem. Produção em NeighborManager/NeighborDiscovery e seis testes autorizados, sem App/codec/transporte novos.
- **Alternativas rejeitadas:** Aprendizagem saudável/pré-perda contraria o novo limiar; recriar Peer resetaria watermark; transação estrita da cache amplia âmbito sem necessidade; nova CLI/App/owner/fila/transporte, sleeps e inferência por vídeo não satisfazem a prova correlacionada. Uma única consulta por perda foi rejeitada pela recomendação Q-C-62 aprovada.
- **Consequências, riscos e trade-offs:** A aprendizagem depende de uma resposta válida entre as mortes e respeita quotas/cooldown; falta de prova mantém isolamento explícito. Q-C-20, protocolo e admissão cooperativa de ADR-035 preservados. Substituição parcial do momento temporal de ADR-034/035; relatórios antigos/negativos intactos. G-EXTRA-ADR temporal satisfeito apenas para IMP-036; somente Implement autorizado, com V-035/D01–D24, regressões pertinentes/JDK21, manual humano antes de aprovar Test, revisão final e integração futuros.
- **Impacto:** Dois ficheiros de produção overlay e seis testes diretamente afetados; TASK-035/IMP-036.
- **Como validar:** V-035/D01–D24, V-033/V-034 pertinentes, regressão JDK21, V-ADD e manual humano antes de aprovar Test.

[Decisão aceite](memory-bank/bolts/036-overlay/adr-037-aprendizagem-pos-perda.md); [A01–A08](memory-bank/bolts/036-overlay/adr-review.md). Aprovação explícita 2026-12-03T12:23:11Z; parar antes de Test.

## 6. Modelo de dados e contratos

### 6.1. Entidades e invariantes

| Entidade | Identidade/relação | Invariante |
|---|---|---|
| NodeConfiguration/RuntimeConfiguration | nodeId, role, endpoints e opções | Imutáveis; loader sem sockets/instanceId gerado |
| TopologyConfiguration | nodeId → endpoint/papel/vizinhos | Grafo permitido simétrico, sem disponibilidade/membership |
| Neighbor | nodeId/instanceId/connectionId | Uma conexão confirmada; eventos antigos não apagam a nova |
| StreamInfo/StreamKey | streamId, serverId e epoch | Origem fixa por UUID; título não é chave; epoch pertence ao arranque da fonte |
| RouteCandidate | streamId/vizinho | Path simples origem→nó, seq/custo/validade; custo fonte=0 |
| Route | streamId | Selecionado, confirmado e pendente separados; fonte sem parent |
| Subscription | stream/epoch/child/subscriptionId/revision | PENDING até ACK; idempotência, lease e procura agregada |
| StreamPacket | stream/session/frame/fragmentIndex | session=epoch; relay preserva bytes |
| FrameAssembly | stream/session/frame | Metadados coerentes; montagens limitadas; duplicados não estendem deadline |
| Metrics/Counters | nó/stream/direção/vizinho | Monotónicos na execução; analisar deltas por intervalo |

Rotas: UNAVAILABLE/INACTIVE/ACTIVATING/ACTIVE/SWITCHING. Um anúncio cria candidato,
não autorização de dados. Falta de candidato mantém intenção de consumo mas fica
UNAVAILABLE; stop remove intenção e ACK antigo não a reativa. Vizinhos:
DISCONNECTED/CONNECTING/HANDSHAKING/ACTIVE/CLOSED.

O path de um candidato inclui o próprio nó. P, ao receber ACTIVATE de C, remove
o último ID e valida o prefixo contra o seu caminho/época; incompatibilidade gera
PATH_CHANGED e retry limitado. Fonte ou ramo já confirmado compatível responde ACK.
Guardar um candidato por vizinho/stream; rejeitar o próprio ID/repetições/custos
inválidos. Uma cache booleana seen não pode suprimir uma melhoria tardia.
Troca planeada mantém parent antigo até ACK novo, troca snapshot e poda antigo.
Falha TCP ignora histerese; UDP-only não gera rerouting.

A overlay pode ser uma malha; cada stream ativa uma árvore enraizada na sua origem pelos caminhos selecionados e prefixos compatíveis. Não se calcula uma árvore geradora mínima global nem se garante banda disponível. Um candidato sem amostra RTT fica pendente; após medição, o custo local mínimo é 1 µs. A origem mantém custo zero. A nova época de uma origem invalida candidatos/frames anteriores e conserva épocas retiradas num histórico limitado até ao horizonte dos anúncios; UUID de época não é um contador ordenável.

[PRESSUPOSTO] Para configurações de lease diferentes, conceder no máximo
min(pedido, máximo local); renovar a cada min(período configurado, grantedLease/3),
com precisão monotónica sem arredondar para zero. Lease nulo é inválido. V-015
testa esta regra de negociação para não ignorar um lease concedido menor.

**Detalhe aprovado de IMP-008/Q-C-26:** tabela por stream, limitada a64 origens
×256 streams=16384 bindings que persistem na execução; N=min(control.maxConnections,63)
sessões/slots por stream, um watermark por slot, até16384×N slots. Oito épocas
retiradas por origem/512 totais. Mapas alocados por necessidade, sem prealocação
máxima ou evicção de estado protegido. Saturação rejeita atomicamente, preservando
estado saudável. routing.cache.capacity4096 continua a limitar flooding, não rotas.
Candidato vive candidateTtl; watermark vive cacheTtl desde sequência mais recente;
melhoria da mesma geração/duplicado/métrica não renova os prazos. Época retirada
fica protegida por cacheTtl desde a retirada; mudança explícita com CAS invalida
atomicamente só as streams daquela fonte, recusando se faltar histórico protegido.
Proteção termina no horizonte, sem ordenar UUIDs ou prometer memória infinita.
O custo do link vem diretamente de LinkMetrics.costMicros(), já ceil da EWMA em µs,
sem segunda conversão; soma acumulada verificada. Snapshot de seleção INACTIVE/
UNAVAILABLE não autoriza dados, não confirma upstream nem cria destinos.
[Design aprovado](memory-bank/bolts/021-rotas/ddd-02-technical-design.md) e
[revisão ADR aprovada](memory-bank/bolts/021-rotas/adr-review.md); reutiliza
ADR-004/017/018/024, sem nova ADR ou alteração wire. Revisão ADR aprovada;
[Implement aprovado](memory-bank/bolts/021-rotas/implementation-walkthrough.md);
[Test técnico executado](memory-bank/bolts/021-rotas/ddd-03-test-report.md), manual
humano/Test e revisão final Luis aprovados; integração em main 3b7aa745cac62b71ac8ce7e036656bf7ab21692f
comprovada. D22 cumprido; [fecho](memory-bank/bolts/021-rotas/closure-walkthrough.md).
Unidade/fase de rotas continuam em progresso; nenhum outro IMP iniciado.

### 6.2. Interfaces e formato de erros

Não há HTTP. CLI: --role/--config, papel coerente e opções estritas; comandos finais
neighbors/catalog/routes/metrics/play UUID/stop/trace UUID/quit. Um cliente consome
uma stream de cada vez; headless valida receção, não demonstra a janela.
Saídas: 0 normal/help, 2 configuração/CLI inválida, 3 bind/recurso local fatal.

| Interface | Contrato |
|---|---|
| ConfigurationLoader.load/loadDeployment | Records/cópias imutáveis ou ConfigurationException agregada antes de rede |
| NodeConfiguration.runtime() | Novo RuntimeConfiguration com grupos Control/Overlay/Monitoring/Routing/Subscription/Video/Source |
| MessageCodec.read/write/encode/decode | Sem sockets; EOF limpo vazio, truncatura EOFException, formato ProtocolException |
| Transport.connect | CompletableFuture; DNS fora do executor serial |
| Connection.send | ACCEPTED/CLOSED/OVERFLOW/INVALID_MESSAGE; ACCEPTED só enfileira |
| Connection.sendAndFlush | Novo CompletableFuture<Void>, sucesso só após write/flush completos no escritor |
| NeighborManager.snapshot / RoutingTable.forwardingSnapshot | Snapshots imutáveis de estado confirmado |
| RoutingService | Eventos serializados, ACK e ativação assíncronos |
| StreamForwarder.accept | Só upstream confirmado/epoch ativa; fonte injeta localmente |
| VideoSource.nextFrame / FrameAssembler.accept | JPEG limitado ou EOF/erro; montagem só entrega frame completo |
| VideoPlayer.showFrame | Imagem pronta no EDT; rede/decode fora dele e só último frame pronto se GUI lenta |

sendAndFlush mantém send. Validação inválida termina o future com erro de formato;
fecho/overflow/I/O com IOException/razão explícita; cancelamento não promete desfazer
bytes escritos. O prazo do bootstrap fecha a ligação sem bloquear callback. Todos os
futures pendentes terminam em fecho/shutdown; só o escritor resolve sucesso/ordem.
Escrita/flush não é entrega remota/ACK e fila vazia não comprova escrita completa.

O contrato TCP alvo é exclusivamente **v2**, por decisão do utilizador e
[ADR-034/035 Aceites](#adr-035), incluindo bootstrap, handshake, controlo normal e
descoberta. Esta revisão substitui a versão TCP incorporada anteriormente nas
ADR-009/012/secções 3–7 das interfaces; conserva a sua semântica e os caps.
A [retirada autorizada do arquivo TCP v1](memory-bank/bolts/034-overlay-extra/closure-walkthrough.md#limpeza-autorizada),
foi registada em Q-C-19, sem suporte runtime/fallback. [Interfaces v2](docs/07-API-AND-INTERFACES.md)
mantêm u32 big-endian/body 37..65536, envelope version=2/type/requestId/senderId/
senderInstance e UTF-8 estrito. 19 tipos ativos: 1 REGISTER, 2 REGISTER_OK,
4 NODE_LEAVE, 5 HELLO, 6 HELLO_OK, 7/8 PING/PONG, 9 ANNOUNCE, 10 WITHDRAW,
11 ACTIVATE, 12 ACK, 13 DEACTIVATE, 14 RENEW, 15 TRACE, 16 TRACE_RESULT,
17 ERROR, 18 DISCOVERY_QUERY, 19 DISCOVERY_SNAPSHOT,20 REPAIR_HELLO; código3 retirado.
HELLO5/20 e ACK6 exigem máscaras3; contratos de reparação na ADR-035.
Migração IMP-034 validada em V-033 com1065 testes e manual humano Luis/53 checks (histórico). IMP-035 em Implement para revisão; regressão/manual humano de mortes reais pendentes.

UDP: OTT1, versão 1/flags 0, cabeçalho 64, stream/session UUID, frameSeq,
mediaTimeUs, frameLength e fragmentIndex/count. Aplicação ≤1200/payload ≤1136,
fragmentCount=ceil(frameLength/1136), último com resto não nulo; máximo de
protocolo 2 MiB/1847 fragmentos. O ficheiro de cinco dígitos + L JPEG limita
o frame a 99999; FPS vem da configuração. Relay não reagrupa nem descodifica.

Bytes/tamanhos v1 não são overrides. Se o MTU for incompatível, registar o gate
e propor revisão compatível de contrato/fixtures; não mudar fragmentos por nó
silenciosamente. mediaTimeUs é timeline, não horário UTC para latência unilateral.

ERROR: code u16, relatedType bruto e detail curto, correlacionado por requestId.
1 INVALID_MESSAGE; 2 UNSUPPORTED_VERSION; 3 UNAUTHORIZED_NEIGHBOR; 4 DUPLICATE_ID;
5 UNKNOWN_STREAM; 6 NO_ROUTE; 7 PATH_CHANGED; 8 LOOP_DETECTED; 9 STALE_REVISION;
10 TIMEOUT; 11 RESOURCE_LIMIT; 12 SOURCE_UNAVAILABLE. Sem stack traces/paths;
envelope inseguro provoca fecho/razão local sem ERROR.

### 6.3. Parâmetros operacionais opcionais

TASK-032 implementa RuntimeConfiguration imutável e defaults centrais. Identidades,
papéis, hosts/portas e paths continuam nas propriedades obrigatórias existentes.
Ausência das novas chaves preserva os perfis antigos. A composição mapeia Control
para Transport.Options e injeta os outros grupos nos componentes respetivos.
[PRESSUPOSTO] Os nomes/grupos abaixo detalham a opção 2A; são contrato de execução
deste ADD, não requisitos impostos pelo PDF.

| Chave | Default | Papel | Validação | Utilização |
|---|---:|---|---|---|

| `control.connect.timeout.ms` | 2000 | todos | 1..2147483647 ms | timeout do dial |
| `control.shutdown.timeout.ms` | 3000 | todos | 1..2147483647 ms | prazo global do shutdown |
| `control.max.connections` | 64 | todos | 1..64 | reservas incluindo dials |
| `control.queue.capacity` | 256 | todos | 1..256 | frames por saída TCP |
| `bootstrap.query.timeout.ms` | 3000 | todos | 1..2147483647 ms | consulta inicial completa; deadline total após ligação |
| `overlay.hello.timeout.ms` | 3000 | overlay | 1..2147483647 ms | handshake |
| `overlay.retry.initial.ms` | 500 | overlay | 1..2147483647 ms | backoff inicial |
| `overlay.retry.max.ms` | 5000 | overlay | 1..2147483647 ms | teto final incluindo jitter |
| `overlay.retry.jitter.percent` | 10 | overlay | 0..100 inteiro | variação limitada pelo teto |
| `monitor.probe.interval.ms` | 1000 | overlay | 1..2147483647 ms | uma sonda pendente por vizinho |
| `monitor.probe.timeout.ms` | 1000 | overlay | 1..2147483647 ms | timeout por sonda |
| `monitor.probe.failures` | 3 | overlay | 1..2147483647 inteiro | timeouts consecutivos |
| `monitor.ewma.alpha` | 0,2 | overlay | finito; 0 < alpha ≤ 1 | suavização de RTT |
| `routing.announce.interval.ms` | 2000 | overlay | 1..2147483647 ms | geração periódica |
| `routing.candidate.ttl.ms` | 8000 | overlay | 1..2147483647 ms | validade do candidato |
| `routing.cache.capacity` | 4096 | overlay | 1..4096 | chaves de flooding |
| `routing.cache.ttl.ms` | 16000 | overlay | 1..2147483647 ms | expiração da cache |
| `routing.flood.max.per.sec` | 10 | overlay | 1..10 | reenvios por stream/vizinho |
| `routing.activate.timeout.ms` | 3000 | overlay | 1..2147483647 ms | tentativa de ativação |
| `routing.activate.attempts` | 3 | overlay | 1..2147483647 inteiro | tentativas por ronda, sem loop ilimitado |
| `subscription.lease.ms` | 6000 | overlay | 1..2147483647 ms | lease máximo concedido |
| `subscription.renew.ms` | 2000 | overlay | 1..2147483647 ms | período máximo de renovação |
| `routing.switch.improvement.percent` | 20 | overlay | 0..100 inteiro | redução relativa mínima; exigir custo estritamente menor |
| `routing.switch.observations` | 3 | overlay | 1..2147483647 inteiro | observações consecutivas válidas |
| `routing.switch.min.dwell.ms` | 5000 | overlay | 1..2147483647 ms | permanência após última troca |
| `node.events.capacity` | 4096 | overlay | 1..4096 | fila de eventos de controlo |
| `video.egress.capacity` | 256 | overlay | 1..256 | datagramas por saída |
| `video.reassembly.max.frames` | 8 | overlay | 1..8 | montagens por stream |
| `video.reassembly.deadline.ms` | 250 | overlay | 1..2147483647 ms | prazo desde primeiro fragmento |
| `source.max.frame.bytes` | 99999 | SERVER | 1..99999 | limite local do perfil de cinco dígitos |

Nos ficheiros, números usam dígitos decimais e alpha usa ponto: monitor.ewma.alpha=0.2 (a vírgula da tabela é notação portuguesa). Não aceitar separadores de milhares ou unidades dentro do valor.

overlay=SERVER/RELAY/CLIENT; todos inclui BOOTSTRAP. Bootstrap rejeita overrides
overlay/source; os defaults de grupos não aplicáveis podem existir no record
mas não são consumidos. Validar tipos, NaN/infinito, overflow e papel antes de rede.

Relações: retry.initial≤retry.max; candidate.ttl>announce.interval;
cache.ttl≥candidate.ttl; renew<lease. Durações têm unidade explícita e conversão
verificada. Uma sonda pendente impede nova sonda; a seguinte só ocorre após
resposta/timeout e intervalo elegível. Falhas são contadas por sondas concluídas,
não ticks. Backoff final com jitter fica entre 1 ms e o máximo configurado, evitando retry imediato em ciclo.
Melhoria de 0% ainda exige redução estrita, sem dividir por zero na fonte.
Observações são amostras novas e consecutivas de candidato válido, não releituras.

Hard caps preservados: 64 nós/deployment, 256 streams/origem, 32 IDs/path,
65536 bytes/corpo TCP, 1200/64/1136 UDP, 2 MiB/frame de protocolo e janela
dedup de 512 frames. Filas/caches/montagens da tabela podem ser reduzidas;
aumentar hard caps ou alterar bytes exige ADR e compatibilidade explícita.

### 6.4. Contrato revisto de descoberta extra

[ADR-034 Aceite](#adr-034), [Design](memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md)
e [interfaces](docs/07-API-AND-INTERFACES.md#extra-01-control-v2) definem TCP
uniforme v2 com bootstrap inicial v2, handshake obrigatório e descoberta no
controlo persistente/FIFO comuns; UDP OTT1 permanece inalterado. A revisão
substitui OTD1 e a proposta mista v1/v2, conservando cache/TTL/proveniência e
isolamento de falhas. [Q-C-18](docs/construction-duvidas.md#q-c-18--descoberta-no-canal-de-controlo)
regista a decisão; fixtures v1 arquivadas, v2 independentes preparadas offline.
G-EXTRA-ADR permanece pendente antes de Implement, com âmbito de bootstrap/testes
revisto; IMP-035 mantém checkpoint de reparação próprio.

<a id="adr-036"></a>
### ADR-036 — Consumidor integrado no owner e entrega local com contexto capturado

- **Estado:** Aceite.
- **Contexto e drivers:** V-024 exige composição TCP/UDP real. As APIs anteriores não confirmam retirada, não notificam consumidores e entregam apenas UUID/bytes, sem a autorização capturada. Drivers: INT-001, INT-002, REQ-007, REQ-012, REQ-013, REQ-015, REQ-016, REQ-023.
- **Decisão:** Q-C-57 B e Q-C-58 aprovadas: oito caminhos, binding no owner existente, admissão distinta de autorização, retirada confirmada depois de remoção/publicação, ClientGrant opaco na Snapshot e envelope local imutável. ClientRuntime separado coordena assembler/tick sem tráfego, CLI/GUI, filas limitadas e shutdown num orçamento global. Preservar construtores Snapshot4/5/6, factories, wire/caps/configuração e bibliotecas anteriores.
- **Alternativas rejeitadas:** Manter três caminhos não satisfaz integração; polling/reflexão/owner paralelo e cancel void como ACK foram rejeitados. Alterar apenas App/OverlayNode/routing perde proveniência na entrega. Helper grande dentro da App contraria CODESTYLE.
- **Consequências, riscos e trade-offs:** Mais contratos e corridas exigem testes de contexto/compatibilidade/limites. Apenas Implement autorizado; V-024/I01–I24, regressão JDK21, manual humano G-GUI pela integração TCP/UDP real, Waheed e integração para DONE. IMP-023-LOCAL-01/TASK-020 abertas, sem presumir manual/revisão Denji. ADR-025 e R17 sem causa preservados.
- **Impacto:** componentes app, overlay, routing, streaming, client; base de oito caminhos e exceções autorizadas,agora treze entradas de IMP-023,origem TASK-024.
- **Como validar:** V-024/I01–I24 e V-ADD; manter distinção entre planeado, executado e aprovado.

**Revisão Q-C-60 aceite (2026-12-02T21:46:30Z),antes de código:** Q-C-60 aceita: CatalogPolicy.REQUIRE_CATALOG conserva construtores/factories e testes legados. O modo integrado explícito TRUST_CONFIRMED_CONTEXT mantém reprodução já admitida/confirmada apenas com ClientGrant atual,confirmação,Session/época/path e lease válidos. Catálogo continua obrigatório para novas seleções;perda de catálogo isolada não revoga autoridade válida,não cria Play,intenção,T/A nem prolonga lease/reinicia watermark. Revogação real,Stop,substituição deSession/época/path e fecho continuam efetivos. O adapter revalida antes de ofertas e por prazo. Diagnóstico video aditivo authorityValid/clientDetail,limitado e sem nova fila/thread. Auxiliar confirma resposta exata ao Play:requested=false não esperaPLAYING;recusa,evidência posterior de elegibilidade e ativação no prazo são estados distintos,sem inventar causa atómica. Uma só data-limite20s e consultas150ms;diagnóstico secundário não substitui recusa. Nenhuma aprovação Test/I23/G-GUI,LOCAL-01,Waheed,integração ou causa R17/recusa inferida.

## 7. Estrutura do repositório e convenções

```text
add.md / specs.md                       # decisões / requisitos normativos
Projeto/pom.xml
Projeto/src/main/java/pt/uminho/esr/ott/
  app/ config/ bootstrap/ transport/ overlay/
  monitoring/ routing/ streaming/ server/ client/
Projeto/src/main/resources/config/
Projeto/src/test/java/pt/uminho/esr/ott/
Projeto/src/test/resources/protocol/
CORE/topologies/cenario{1,2,3}.xml
docs/                                  # TASK pai, proveniência e estado
memory-bank/intents/001-ott-streaming/units/
memory-bank/bolts/{id}/bolt.md           # um IMP por bolt
memory-bank/architecture-traceability.json # índice derivado do ADD
scripts/validate-planning.py
experiments/construction/{bolt}/
Projeto/docs/Report/                   # fontes e PDF do artigo
report/ / dist/                         # restantes alvos de defesa e entrega
```

Caminhos curtos Java abaixo usam esse pacote; *Test.java vai em src/test/java,
não na produção. Novos diretórios/ficheiros são alvos, não provas já existentes.
Preservar nomes Java/records, enums com códigos explícitos e cópias defensivas.

Git: conservar base/alterações locais; branches sugeridas por TASK conforme
docs/team, por exemplo task-NNN-autor. Revisão por diff local ou PR, com versão
exata e integração antes de usar como dependência. Não criar branches/commits,
publicar ou contactar pessoas por inferência deste plano. Sem forçar histórico.
[PRESSUPOSTO] Commit identifica TASK/IMP e ação; não se impõe Conventional Commits.

## 8. Guia de implementação por dependências

A sequência é topológica, não numérica de bolt. Conservam-se os 18 IDs e
acrescentam-se 15 na base original. EXTRA-01 acrescentou IMP-034/035. A correção
pós-fecho IMP-036 eleva o plano a **36 IMP, 36 bolts, 36 histórias, sete unidades**.
TASK-032 precede TASK-006. TASK-020/025/026/031 são compostas; o pai só fecha
quando todas as partes, critérios originais, revisão e integração estiverem feitos.

S=prova/alteração pequena delimitada; M=um componente/interação e seus testes
com fronteira clara para uma sessão; L tem de ser dividida antes de executar.
Não se prometem horas fixas nem se esconde um gate dentro de uma tarefa dada como
concluída. Os testes são incrementais. Atribuições legadas mantêm-se; TASK-032
é transversal Construction e exige revisor humano distinto a designar antes de DONE.

<a id="imp-001"></a>
### IMP-001 — Verificar a base herdada

- **Descrição/entrega:** Verificar a base herdada. Verificar a base DONE sem a reimplementar.
- **Fase/unidade/tamanho:** BASELINE / 001-base-validada / S.
- **Bolt/origem:** [001-base-validada](memory-bank/bolts/001-base-validada/bolt.md); TASK-001, TASK-002, TASK-003, TASK-004, TASK-005.
- **Ficheiros:** `Projeto/pom.xml`, `Projeto/src/main/java/pt/uminho/esr/ott/config/`, `Projeto/src/main/java/pt/uminho/esr/ott/protocol/`, `Projeto/src/main/java/pt/uminho/esr/ott/transport/`, `Projeto/src/test/`.
- **Dependências:** nenhuma; verificar a base real.
- **ADR:** ADR-001, ADR-002, ADR-007, ADR-008, ADR-009, ADR-010, ADR-012, ADR-014, ADR-020, ADR-021, ADR-024, ADR-026.
- **REQ/NFR/CON/INT:** CON-009, INT-001, INT-002, NFR-004, NFR-005, REQ-001, REQ-003, REQ-004, REQ-012, REQ-013, REQ-016, REQ-021.
- **Testes exigidos:** V-001, V-002, V-003, V-004, V-005, V-ADD. V-001: inspeção do POM efetivo e build limpo com release 21; verificar engine escolhido. Zero testes nesta base não valida funcionalidades; repetir descoberta real em V-003. | V-002: revisão independente dos comprimentos, offsets, exemplos de identidade e tabela de requisitos; evidência de acesso ou falha de recurso, sem execução de streaming. | V-003: fixtures válidas/invalidas com diretório temporário, paths fora do cwd, ID de um carácter e quatro streams; Maven reporta testes executados e falha perante um requisito de configuração violado. | V-004: golden bytes para HELLO/ANNOUNCE/ACTIVATE/ERROR e descoberta, round-trip dos 16 tipos ativos, leituras parciais, concatenação e rejeições sem alocação não limitada. Rejeitar código 3, layout antigo de resposta com lease e vizinhos com instância viva na resposta bootstrap. | V-005: dois endpoints loopback com portas efémeras trocam mensagens simultâneas intactas; parar um gera evento único; reconexão e saturação não deixam threads/sockets abertos.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [ ] Confirmar componentes reais e manter TASK-001–005 DONE, sem os reimplementar.
  - [ ] Conferir 45 fixtures, 16 tipos ativos e o ADD/specs/DAG antes de libertar nova construção.
  - [ ] Executar a regressão existente no ambiente de Construction, guardando um novo log; 149 é total histórico, não resultado atual.

<a id="imp-002"></a>
### IMP-002 — Implementar parametrização operacional

- **Descrição/entrega:** Implementar parametrização operacional. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-02 / 002-overlay / M.
- **Bolt/origem:** [019-overlay](memory-bank/bolts/019-overlay/bolt.md); TASK-032.
- **Ficheiros:** `config/RuntimeConfiguration.java`, `config/NodeConfiguration.java`, `config/ConfigurationLoader.java`, `config/ConfigurationLoaderTest.java`.
- **Dependências:** IMP-001 (001-base-validada).
- **ADR:** ADR-007, ADR-010, ADR-016, ADR-024, ADR-026.
- **REQ/NFR/CON/INT:** CON-009, INT-001, INT-002, REQ-021, REQ-024.
- **Testes exigidos:** V-032. V-032: perfis atuais mantêm os defaults; overrides válidos são preservados;
valores/papéis/relações inválidos produzem ConfigurationException agregada,
sem sockets/estado parcial; regressão de configuração/codec/transporte preservada.
- **Gates:** G-REVIEW-032.
- **Critérios de aceitação:**

  - [ ] Chaves, defaults, papéis e relações correspondem ao ADD secção 6.3.
  - [ ] Carregamento inválido falha antes de rede e sem configuração parcial.
  - [ ] Perfis existentes continuam válidos sem propriedades novas.
  - [ ] V-032 e revisão/integração exigidas têm evidência real.

<a id="imp-003"></a>
### IMP-003 — Descoberta inicial e escrita confirmada

- **Descrição/entrega:** Descoberta inicial e escrita confirmada. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-02 / 002-overlay / M.
- **Bolt/origem:** [002-overlay](memory-bank/bolts/002-overlay/bolt.md); TASK-006.
- **Ficheiros:** `bootstrap/BootstrapServer.java`, `transport/Connection.java`, `transport/Transport.java`, `bootstrap/BootstrapServerTest.java`, `transport/TransportTest.java`.
- **Dependências:** IMP-001 (001-base-validada), IMP-002 (019-overlay).
- **ADR:** ADR-003, ADR-013, ADR-014, ADR-015, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, REQ-002, REQ-003, REQ-004.
- **Testes exigidos:** V-006. V-006: consultas repetidas/concorrentes recebem só os vizinhos configurados, incluindo offline, com instanceId zero e sem lease; duas instâncias do mesmo ID recebem a mesma lista; operações não permitidas são rejeitadas sem alterar a configuração; a conexão fecha após a resposta completa e não existe renovação ou estado vivo no bootstrap.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [ ] Resposta corresponde ao grafo e respeita X por nó.
  - [ ] Resposta independe da disponibilidade e de consultas anteriores; não existem registo vivo, lease, renovação ou monitorização.
  - [ ] IDs e endpoints inválidos são rejeitados sem alterar a configuração ou bloquear outras consultas.
  - [ ] Conexão inicial é fechada após resposta; não há mensagens de saída/renovação para bootstrap.
  - [ ] Confirmação de escrita/flush tem prazo e termina em sucesso ou erro; testes observam resposta completa antes de EOF e não deixam futures pendentes após falha/shutdown.
  - [ ] Validação V-006 executada e evidência ligada no progresso.

<a id="imp-004"></a>
### IMP-004 — Estabelecer e reconectar vizinhos

- **Descrição/entrega:** Estabelecer e reconectar vizinhos. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-02 / 002-overlay / M.
- **Bolt/origem:** [003-overlay](memory-bank/bolts/003-overlay/bolt.md); TASK-007.
- **Ficheiros:** `overlay/Neighbor.java`, `overlay/NeighborManager.java`, `overlay/NeighborManagerTest.java`.
- **Dependências:** IMP-001 (001-base-validada), IMP-003 (002-overlay).
- **ADR:** ADR-012, ADR-013, ADR-018, ADR-019, ADR-021, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-004, REQ-002, REQ-003, REQ-004, REQ-021.
- **Testes exigidos:** V-007. V-007: três nós iniciados em ordens diferentes convergem para o grafo esperado sem duplicados; novo instanceId após reinício não é apagado por callback antigo; vizinho desconhecido é rejeitado; após descoberta, desligar bootstrap e comprovar reconexão direta sem novas consultas.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [ ] Uma conexão confirmada por vizinho.
  - [ ] Entrada tardia e reconexão funcionam.
  - [ ] Endereço UDP só é aceite após handshake.
  - [ ] Validação V-007 executada e evidência ligada no progresso.

<a id="imp-005"></a>
### IMP-005 — Compor CLI e ciclo de processo

- **Descrição/entrega:** Compor CLI e ciclo de processo. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-02 / 002-overlay / M.
- **Bolt/origem:** [020-overlay](memory-bank/bolts/020-overlay/bolt.md); TASK-008.
- **Ficheiros:** `app/OttApplication.java`, `overlay/OverlayNode.java`, `app/OttApplicationTest.java`.
- **Exceção de âmbito autorizada — Q-C-09:** acrescentar extensão mínima aditiva
  de lifecycle em `overlay/NeighborManager.java` e testes próprios em
  `overlay/NeighborManagerLifecycleTest.java`. `send()` de aplicação mantém-se
  inalterado. Novo pedido público de shutdown fecha admissões/retries, notifica
  NODE_LEAVE v1 só a sessões diretas confirmadas, observa escrita local best effort
  no budget global restante e fecha perante falha/timeout. Sem novo transporte,
  ACK, tipo wire, cap ou dependência. Não reabre IMP-004 nem muda o seu fecho/testes.
  Contrato em [07](docs/07-API-AND-INTERFACES.md) e
  [Plan aprovado](memory-bank/bolts/020-overlay/implementation-plan.md);
  [Implement aprovado](memory-bank/bolts/020-overlay/implementation-walkthrough.md);
  [Test aprovado](memory-bank/bolts/020-overlay/test-walkthrough.md), com V-008,
  regressão e V-ADD consolidados. [Fecho com revisão e integração](memory-bank/bolts/020-overlay/closure-walkthrough.md).
- **Dependências:** IMP-001 (001-base-validada), IMP-004 (003-overlay), IMP-002 (019-overlay).
- **ADR:** ADR-013, ADR-014, ADR-016, ADR-017, ADR-019, ADR-020, ADR-022, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-003, REQ-001, REQ-002, REQ-023.
- **Testes exigidos:** V-008. V-008: subprocessos locais iniciam por CLI, mostram vizinhos e terminam; configuração inválida não abre porto; interrupção e erro de um peer não deixam processo preso.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [ ] BOOTSTRAP, SERVER, RELAY e CLIENT arrancam no papel pedido.
  - [ ] Códigos de erro e logs são coerentes.
  - [ ] O fim de um processo não exige reiniciar os restantes.
  - [ ] Validação V-008 executada e evidência ligada no progresso.

<a id="imp-006"></a>
### IMP-006 — Demonstrar o primeiro marco

- **Descrição/entrega:** Demonstrar o primeiro marco. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-02 / 002-overlay / S.
- **Bolt/origem:** [004-overlay](memory-bank/bolts/004-overlay/bolt.md); TASK-009.
- **Ficheiros:** `experiments/milestone-1/`.
- **Dependências:** IMP-001 (001-base-validada), IMP-005 (020-overlay).
- **ADR:** ADR-008, ADR-013, ADR-023, ADR-024.
- **REQ/NFR/CON/INT:** CON-007, INT-001, INT-002, NFR-005.
- **Testes exigidos:** V-009. V-009: outro elemento consegue repetir a demonstração e identificar consulta inicial, handshake, saída e reconexão nos logs; os nós já descobertos reconectam com bootstrap parado, sem tráfego periódico para ele.
- **Gates:** G-ASSESSMENTS.
- **Critérios de aceitação:**

  - [ ] Roteiro repetível e logs datados disponíveis.
  - [ ] Limitações da versão intermédia explicitadas.
  - [ ] Situação da avaliação registada sem datas inventadas.
  - [ ] Validação V-009 executada e evidência ligada no progresso.

<a id="imp-034"></a>
### IMP-034 — Extra — aprender candidatos através dos vizinhos

- **Descrição/entrega:** EXTRA-01, parte A. Divulgar vizinhos diretos e aprender candidatos antes das falhas.
- **Fase/unidade/tamanho:** PHASE-02 / 002-overlay / M.
- **Bolt/origem:** [034-overlay-extra](memory-bank/bolts/034-overlay-extra/bolt.md); TASK-033.
- **Ficheiros:** `overlay/NeighborDiscovery.java`, `overlay/CandidateCache.java`, `overlay/NeighborManager.java`, `overlay/OverlayNode.java`, `protocol/DiscoveryMessage.java`, `protocol/DiscoveryCodec.java`, `config/NodeConfiguration.java`, `config/ConfigurationLoader.java`, `overlay/NeighborDiscoveryTest.java`, `overlay/CandidateCacheTest.java`, `protocol/DiscoveryCodecTest.java`, `transport/Transport.java`, `transport/Connection.java`, `transport/TransportTest.java`, `experiments/overlay-discovery/`, `protocol/MessageType.java`, `protocol/ControlMessage.java`, `protocol/MessageCodec.java`, `protocol/MessageCodecTest.java`, `overlay/NeighborManagerTest.java`, `overlay/NeighborManagerLifecycleTest.java`, `config/ConfigurationLoaderTest.java`, `Projeto/README.md`, `app/OttApplicationTest.java`, `bootstrap/BootstrapServer.java`, `bootstrap/BootstrapServerTest.java`, `Projeto/src/test/resources/protocol/`, `Projeto/docs/protocolos.md`, `scripts/validate-planning.py`.
- **Dependências:** IMP-006 (004-overlay).
- **ADR:** ADR-007, ADR-009, ADR-012, ADR-013, ADR-014, ADR-015, ADR-017, ADR-018, ADR-019, ADR-020, ADR-024, ADR-033, ADR-034. G-EXTRA-ADR satisfeito para IMP-034 por aprovação explícita de ADR-034/Design/âmbito e migração; IMP-035 mantém checkpoint próprio.
- **REQ/NFR/CON/INT:** REQ-025.
- **Testes exigidos:** V-033: TCP v2 em todos os 18 tipos, APIs, bootstrap servidor/cliente, handshake, mensagens normais e descoberta; código 3 e versões antigas rejeitados sem parser/fallback v1. Fixtures v2 independentes, sem gerar o esperado pelo codec de produção; UDP OTT1/16 fixtures intactos face à base integrada. Arquivos TCP v1 retirados por decisão explícita Q-C-19. Todos os overlay exigem descoberta/Q>=2, ausência/true redundante obrigatórios e false/Q=1 agregados offline; genérico/bootstrap Q=1 preservado. Validar versão/identidade/endpoint/capacidade/flush/unicidade, rejeição só da tentativa e estado/retry por peer limitados com backoff; A ACTIVE/CLI/aprendizagem utilizáveis quando B é rejeitado. Bootstrap v2 conserva grafo imutável/offline, instâncias zero na resposta, flush antes de EOF, prazos e shutdown. Cache/TTL/proveniência/gerações/callbacks antigos/conflitos/caps com relógio/transporte/escrita controlados; FIFO/margem/tickets físicos, conteúdo extra recuperável e framing/identidade terminais. Migrar testes sem eliminar as garantias; executar regressão JDK 21, V-ADD, TCP/CLI reais e manual após aprovação.
- **Gates:** G-EXTRA-ADR.
- **Critérios de aceitação:**

  - [x] Aprender endpoints a partir de anúncios limitados de vizinhos diretos em sessões confirmadas, sem pré-carregar um catálogo global.
  - [x] Guardar proveniência e prazo local por candidato; a morte do anunciante não elimina automaticamente os candidatos ainda válidos.
  - [x] Limitar anúncios, cache, filas e frequência; rejeitar informação inválida, obsoleta, conflitante e o próprio nó segundo política aprovada.
  - [x] Migrar todo o controlo TCP para um único contrato/codec v2, incluindo bootstrap, mensagens normais e descoberta; manter framing/hard caps/código 3 rejeitado e garantias anteriores, validar fixtures v2 independentes, com retirada dos arquivos TCP v1 autorizada em Q-C-19, sem runtime v1/fallback ou canal separado.
  - [x] V-033 comprova aprendizagem, retenção após falha do anunciante, expiração, limites e regressão atual.

<a id="imp-035"></a>
### IMP-035 — Extra — reparar ligações com candidatos aprendidos

- **Descrição/entrega:** EXTRA-01, parte B. Reconstruir conectividade com a cache aprendida. Vídeo na integração futura.
- **Fase/unidade/tamanho:** PHASE-02 / 002-overlay / M.
- **Bolt/origem:** [035-overlay-extra](memory-bank/bolts/035-overlay-extra/bolt.md); TASK-034.
- **Ficheiros:** `overlay/OverlayRecovery.java`, `overlay/NeighborManager.java`, `overlay/OverlayNode.java`, `app/OttApplication.java`, `overlay/OverlayRecoveryTest.java`, `overlay/NeighborManagerTest.java`, `app/OttApplicationTest.java`, `experiments/overlay-recovery/`, `overlay/NeighborDiscovery.java`, `overlay/NeighborDiscoveryTest.java`, `protocol/MessageType.java`, `protocol/ControlMessage.java`, `protocol/MessageCodec.java`, `protocol/MessageCodecTest.java`, `overlay/NeighborManagerLifecycleTest.java`, `bootstrap/BootstrapServerTest.java`, `transport/TransportTest.java`, `Projeto/src/test/resources/protocol/`, `scripts/validate-planning.py`, `Projeto/README.md`, `Projeto/docs/protocolos.md`.
- **Dependências:** IMP-034 (034-overlay-extra). Inserir antes de IMP-007 / 005-rotas.
- **Design aprovado:** reparação direta/Q-C-22/política cooperativa e 21 caminhos aprovados pelo utilizador; [revisão ADR](memory-bank/bolts/035-overlay-extra/adr-review.md) antes de Implement. ADR-035 Aceite/G-EXTRA-ADR satisfeito por aprovação explícita. Implement aprovado; Test aprovado e fecho autorizado, versão integrada em main.
- **ADR:** ADR-013, ADR-014, ADR-017, ADR-018, ADR-019, ADR-020, ADR-024, ADR-033, ADR-034, ADR-035 (Aceite). G-EXTRA-ADR satisfeito. Test e aceitação final aprovados pelo utilizador; IMP-035 concluído.
- **REQ/NFR/CON/INT:** REQ-025.
- **Testes exigidos:** V-034: após aprendizagem real, matar sequencialmente os relays nos grafos S–R1–C / S–R2–C e S–R1–R2–C / S–R1–R3–C forma respetivamente S–C e R1–C, com mesmos sobreviventes e bootstrap parado. Testar sessão única, reparação unilateral, callbacks antigos, candidato indisponível, cache vazia ou expirada e shutdown limitado.
- **Gates:** G-EXTRA-ADR.
- **Critérios de aceitação:**

  - [x] Manter descoberta obrigatória e controlo exclusivamente TCP v2 em todos os nós, preservando as garantias e os testes existentes, sem modo base opcional ou fallback.
  - [x] Após aprendizagem pelos vizinhos e morte dos relays, formar S–C no primeiro cenário e R1–C no segundo, preservando S–R1.
  - [x] Candidatos aprendidos, grau, tentativas e temporizadores têm limites verificáveis e uma sessão confirmada por par.
  - [x] Callbacks antigos e reparações concorrentes ou assimétricas não apagam ligações novas nem ultrapassam os limites.
  - [x] Sem candidatos aprendidos válidos, manter estado explícito de isolamento e tentativas limitadas.
  - [x] V-034, regressão atual e ensaio de controlo executados com evidência. A prova de vídeo fica ligada à integração futura de routing e streaming.

<a id="imp-036"></a>
### IMP-036 — Corrigir o momento de aprendizagem de candidatos do overlay

- **Descrição/entrega:** Aprender candidatos novos apenas após uma perda confirmada reduzir o número de vizinhos diretos `ACTIVE` de pelo menos dois para um. O sobrevivente fornece o snapshot pela sessão atual. A reparação autónoma continua a exigir zero `ACTIVE`.
- **Fase/unidade/tamanho:** PHASE-02, correção planeada depois do fecho de EXTRA-01, unidade 002-overlay, M.
- **Bolt/origem:** [036-overlay](memory-bank/bolts/036-overlay/bolt.md), [TASK-035](docs/tasks/PHASE-02/TASK-035.md) e [especificação de origem](memory-bank/intents/001-ott-streaming/units/002-overlay/aprendizagem-tardia-de-candidatos-a-reparacao.md).
- **Ficheiros:** `overlay/NeighborManager.java`, `overlay/NeighborDiscovery.java`, `overlay/NeighborDiscoveryTest.java`, `overlay/NeighborManagerTest.java`, `overlay/OverlayRecoveryTest.java`, `overlay/OverlayNodeMonitoringTest.java`, `routing/RecoveryTest.java`, `integration/MultiStreamIntegrationTest.java`, `app/OttApplicationTest.java` (exceção Q-C-65), `docs/07-API-AND-INTERFACES.md`. Evidência e auxiliares de validação em `experiments/construction/036-overlay/`; sem alteração a produção fora dos dois caminhos.
- **Exceção de âmbito Q-C-65:** Autorizada explicitamente em 2026-12-03T12:51:25Z antes da alteração: nono caminho Java apenas de teste, OttApplicationTest.java, patch exclusivo experiments/construction/036-overlay/implement-01/q-c-65-proposal/resolution.patch. Produção permanece em dois caminhos; demais testes/asserções/prazos/negativos preservados. D11a não pode exigir aprendizagem antes da perda. Só Implement; sem Test/manual/fecho/commits/push.
- **Dependências:** IMP-035 (035-overlay-extra), que depende de IMP-034 (034-overlay-extra). Correção posterior às entregas existentes, sem criar um pré-requisito retroativo para outros incrementos.
- **ADR:** ADR-034, ADR-035 e ADR-037 Aceite. Q-C-61/62/63/64 e revisão A01–A08 aprovadas; substituição apenas temporal, Q-C-20 e protocolo preservados.
- **REQ/NFR/CON/INT:** REQ-025.
- **Testes exigidos:** V-035. Exercitar a transição de grau local, aprendizagem entre perdas, admissão após isolamento, validade antes do dial e regressões V-033/V-034 nos dois grafos e com bootstrap parado.
- **Gates:** G-EXTRA-ADR satisfeito para IMP-036 pela aprovação própria de ADR-037/A01–A08/Q-C-63/64; só Implement autorizado.
- **Estado de execução:** DONE. V-035 aprovado e versão revista integrada em `main` local. [Registo de fecho](memory-bank/bolts/036-overlay/closure-walkthrough.md)
- **Critérios de aceitação:**

  - [x] Antes de uma perda confirmada que deixe exatamente um vizinho direto ACTIVE, o nó não aprende candidatos a novas adjacências, mesmo quando arranca com apenas um vizinho.
  - [x] Após a perda elegível, apenas o vizinho ACTIVE sobrevivente pode fornecer candidatos, através de uma consulta nova e correlacionada. Aprender o candidato não inicia reparação.
  - [x] Quando perde o último vizinho ACTIVE, o nó pode usar o candidato válido pelo IMP-035. Informação ausente, expirada, conflitante ou obsoleta não provoca dial inválido, incluindo expiração durante a resolução.
  - [x] V-035 demonstra os dois grafos com bootstrap parado, aprendizagem entre as mortes, reparação única em isolamento e sessões saudáveis preservadas. Preservar as garantias dos V-033 e V-034, os limites e o protocolo existente.

<a id="imp-007"></a>
### IMP-007 — Medir RTT e detetar falhas TCP

- **Descrição/entrega:** Medir RTT e detetar falhas TCP. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-03 / 003-rotas / M.
- **Bolt/origem:** [005-rotas](memory-bank/bolts/005-rotas/bolt.md); TASK-010.
- **Ficheiros:** `monitoring/NetworkMonitor.java`, `monitoring/LinkMetrics.java`, `monitoring/NetworkMonitorTest.java`.
- **Exceção de composição aprovada (Q-C-23):** acrescentar exclusivamente `overlay/OverlayNode.java` e `overlay/OverlayNodeMonitoringTest.java` aos três caminhos acima. Mesmo owner, manager e sessões existentes; preservar todos os eventos alheios e participar no budget global de shutdown. Sem transporte, executor de estado ou comando CLI novo; fechos anteriores preservados. [Allowlist exata e Design proposto](memory-bank/bolts/005-rotas/ddd-02-technical-design.md).
- **Decisão aprovada Q-C-24:** relógio monotónico local desde criação/admissão da sonda até tratamento do PONG, incluindo filas; reset completo em qualquer nova Session/connectionId, mesmo instanceId; primeira sonda elegível no Up e cadência subordinada à conclusão da pendência, sem bursts. Concretizações aprovadas pelo utilizador, não atribuídas ao enunciado.
- **Extensão de teste aprovada Q-C-25:** acrescentar `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java` exclusivamente para os patches `experiments/construction/005-rotas/q-c-25-proposed.patch` e `q-c-25-discovery-proposed.patch`, ambos autorizados explicitamente pelo utilizador. O peer histórico drena/responde apenas a sondas e queries de descoberta v2 válidas (até8 frames/2500ms), preservando NODE_LEAVE/payload0/exit0 e os oráculos de ERROR/reconexão. Não alterar outros testes históricos nem o comportamento de monitorização para acomodar uma leitura antiga.
- **Dependências:** IMP-006 (004-overlay), IMP-035 (035-overlay-extra).
- **ADR:** ADR-004, ADR-016, ADR-022, ADR-024, ADR-025.
- **REQ/NFR/CON/INT:** CON-008, INT-001, INT-002, REQ-003, REQ-008, REQ-014, REQ-021.
- **Testes exigidos:** V-010. V-010: relógio falso confirma EWMA, reset após nova instância, perda de três sondas e ausência de falso positivo por um timeout; EOF invalida imediatamente.
- **Gates:** nenhum externo adicional.
- **Estado:** concluído por autorização explícita; integração local `f9905038c614612b6f2798d4eca46dd72934743f`, Test1176/manual Francisco/revisão final Fillmore cumpridos. [Fecho e prova](memory-bank/bolts/005-rotas/closure-walkthrough.md).
- **Critérios de aceitação:**

  - [x] RTT é calculado sem comparar relógios de máquinas diferentes.
  - [x] Falhas são correlacionadas à conexão correta.
  - [x] Métrica sem amostra não é publicada como zero confiável.
  - [x] Validação V-010 executada e evidência ligada no progresso.

<a id="imp-008"></a>
### IMP-008 — Modelar candidatos e snapshots

- **Descrição/entrega:** Modelar candidatos e snapshots. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-03 / 003-rotas / M.
- **Bolt/origem:** [021-rotas](memory-bank/bolts/021-rotas/bolt.md); TASK-011.
- **Ficheiros:** `routing/Route.java`, `routing/RouteCandidate.java`, `routing/RouteState.java`, `routing/RouteMetric.java`, `routing/RoutingTable.java`, `routing/RoutingTableTest.java`.
- **Dependências:** IMP-006 (004-overlay), IMP-007 (005-rotas).
- **ADR:** ADR-004, ADR-017, ADR-018, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, REQ-005, REQ-006, REQ-014, REQ-021.
- **Testes exigidos:** V-011. V-011: custos e desempate calculados com fixtures de resultados conhecidos; quatro streams não interferem; alternativa é preservada e snapshot não pode ser alterado por consumidor.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Cada fluxo tem custo, origem, destinos e estado.
  - [x] Empates são reproduzíveis e caminhos inválidos rejeitados.
  - [x] Expirar um candidato não apaga alternativas válidas.
  - [x] Validação V-011 executada e evidência ligada no progresso.

<a id="imp-009"></a>
### IMP-009 — Difundir anúncios e catálogo

- **Descrição/entrega:** Difundir anúncios e catálogo. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-03 / 003-rotas / M.
- **Bolt/origem:** [006-rotas](memory-bank/bolts/006-rotas/bolt.md); TASK-012.
- **Ficheiros:** `routing/RoutingService.java`, `streaming/StreamInfo.java`, `streaming/StreamCatalog.java`, `routing/RoutingServiceTest.java`, `overlay/OverlayNode.java`, `overlay/OverlayNodeRoutingTest.java`.
- **Revisão de âmbito aprovada — Q-C-28 Opção1:** composição de routing no owner e lifecycle existentes de OverlayNode; conservar APIs, observadores e testes anteriores. Os caminhos de teste usam src/test/java e os restantes src/main/java. Sem CLI de catálogo/trace neste IMP.
- **Política aprovada integralmente — Q-C-29:** fonte é dona de epoch/seq; relay publica a geração do candidato selecionado, sem fabricar seq ou renovar TTL por melhoria. W pendente precede ANN novo; alternativa pior ou path diferente com custo/saltos iguais exige retirada e geração nova. K cache/H=cacheTtl, ledger S×N, P=min(K,E), B=min(E,2N); quota F/janela1s por stream/nodeId conservada após Down, timers2/turnos64/16. Saturação local preserva candidatos/estado saudável e os recibos antigos não alteram Root/TTL. [Design aprovado](memory-bank/bolts/006-rotas/ddd-02-technical-design.md); revisão ADR e Q-C-31 aprovadas: recusa local recuperável, OVERFLOW terminal na ligação, owner saturado limpa pelos hooks sem aguardar novo wake.
- **Metadados aprovados — Q-C-30:** oferta local/primeiro candidato remoto admitido fixa title/codec/FPS por UUID/origem/época; conflito rejeitado inteiro sem consumir seq/renovar TTL ou alterar candidato saudável. Referência persiste após expiração total, uma por binding na época corrente≤16384, sem TTL próprio; só confirmEpoch aceite/reinício permite mudança, respeitando Q-C-26.
- **Dependências:** IMP-006 (004-overlay), IMP-008 (021-rotas).
- **ADR:** ADR-004, ADR-016, ADR-017, ADR-018, ADR-020, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, REQ-005, REQ-006, REQ-009, REQ-012, REQ-014, REQ-016.
- **Testes exigidos:** V-012. V-012: grafo em losango e grafo cíclico convergem para custo esperado; segunda chegada melhor é aceite; quatro streams aparecem; retirar uma origem não remove streams da outra; flooding estabiliza.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Catálogo inclui origem e validade dos quatro fluxos.
  - [x] Melhores caminhos e alternativas ficam disponíveis.
  - [x] Cache, seq, epoch e path impedem tempestade e regressão a época retirada.
  - [x] Validação V-012 executada e evidência ligada no progresso.

<a id="imp-010"></a>
### IMP-010 — Diagnosticar percursos pela CLI

- **Descrição/entrega:** Diagnosticar percursos pela CLI. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-03 / 003-rotas / S.
- **Bolt/origem:** [022-rotas](memory-bank/bolts/022-rotas/bolt.md); TASK-013.
- **Ficheiros:** `routing/RoutingService.java`, `app/OttApplication.java`, `routing/RouteTraceTest.java`, `overlay/OverlayNode.java`.
- **Dependências:** IMP-006 (004-overlay), IMP-009 (006-rotas), IMP-005 (020-overlay).
- **ADR:** ADR-004, ADR-022, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, REQ-010, REQ-019, REQ-023.
- **Testes exigidos:** V-013. V-013: duas rotas alternativas produzem visited correto; NO_ROUTE e TTL são explícitos; não há ativação nem saída de vídeo após trace.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Trace reflete a tabela de cada nó.
  - [x] Falhas terminam por erro/timeout em prazo.
  - [x] Diagnóstico não altera subscrições.
  - [x] Validação V-013 executada e evidência ligada no progresso.

**Concretizações aprovadas Q-C-32/33 — 2026-11-14T16:24:54Z:** OverlayNode apenas
expõe requestTrace(UUID), delegando ao RoutingService existente sem revelar
owner/manager/mapas. Mesmas Sessions, eventos e shutdown global; fechos anteriores
preservados. TRACE usa requestId=traceId, Sessions completas de entrada/saída e
retorno pelo contexto guardado; TraceTicket consultável sem callbacks cliente no
owner. TTL inicial32 conta iniciador; TTL0 falha antes de admitir nó, via
ERROR TIMEOUT10/relatedType15/detail TTL_EXHAUSTED. Prazo local3000ms desde
admissão antes da fila, sem renovação. T=min(E,64) contextos,4 locais/4 por Session;
S=min(E,64) reservas físicas trace adicionais, até2 por contexto até callback real.
Uma intenção de resposta/contexto, até16 ações/turno, scheduler existente com
até2 jobs físicos e wake coalescido; sem timer por pedido. CLI até4 tickets,
1 cursor, até16 linhas/turno e4096 caracteres/linha. Sem subscrição/vídeo,
sem mudança de tipos/códigos/bytes/caps, sem novo transporte ou executor de estado.
Detalhes completos no [Plan aprovado](memory-bank/bolts/022-rotas/implementation-plan.md).
Histórico: autorização inicial apenas de interfaces/testes vermelhos; autorização
posterior de comportamentos registada no walkthrough IMP-010. Test e revisão
final aprovados por Luis; fecho autorizado e versão integrada em main 3349d575ae38c772b38496cc08bc1d44ded764ff. [Prova e limites](memory-bank/bolts/022-rotas/closure-walkthrough.md).

<a id="imp-011"></a>
### IMP-011 — Ativar procura com confirmação

- **Descrição/entrega:** Ativar procura com confirmação. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-04 / 004-arvores / M.
- **Bolt/origem:** [007-arvores](memory-bank/bolts/007-arvores/bolt.md); TASK-014.
- **Ficheiros:** `routing/Route.java`, `routing/Subscription.java`, `routing/RoutingService.java`, `routing/ActivationTest.java`.
- **Exceção Q-C-36 autorizada pelo utilizador em 2026-11-17:** exclusivamente o patch apresentado em `Projeto/src/test/java/pt/uminho/esr/ott/overlay/OverlayNodeMonitoringTest.java`. O `until` aguarda conjuntamente snapshot sem N1 e NeighborDown da Session esperada; todas as asserções, prazos e restantes testes mantêm-se. Não alarga o âmbito de produção nem aprova Implement ou a etapa Test.
- **Exceção Q-C-37 autorizada pelo utilizador em 2026-11-17:** exclusivamente o patch apresentado em `Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java` e `Projeto/src/test/java/pt/uminho/esr/ott/overlay/NeighborManagerTest.java`. Acrescenta apenas a guarda de HELLO inicial de saída com canal fechado e o novo teste das três ordens. Sete caminhos autorizados no total; testes/asserções/prazos/evidência anteriores preservados. Verificação incremental autorizada, sem aprovação de Implement/Test ou fecho; qualquer correção adicional exige apresentação prévia.
- **Exceção Q-C-38 autorizada nesta retoma:** exclusivamente `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java`, substituição de `this::read` por `() -> read(input)` no leitor CLI para corrigir a compilação. Oito caminhos autorizados no total; sem outra alteração de aplicação, protocolo ou transporte. Implement permanece pendente; ver evidência `experiments/construction/007-arvores/m07-cancellation-01/`.
- **Dependências:** IMP-010 (022-rotas).
- **ADR:** ADR-005, ADR-018, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, REQ-005, REQ-007, REQ-011, REQ-017, REQ-021.
- **Testes exigidos:** V-014. V-014: dois clientes em tronco comum geram uma subscrição no tronco; ACK atrasado/cancelado não ativa; prefixo incorreto gera PATH_CHANGED; streams independentes mantêm estados separados.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Árvore ativa apenas após confirmação válida.
  - [x] Uma referência agregada a montante por stream.
  - [x] Repetições são idempotentes e erros não deixam PENDING eterno.
  - [x] Validação V-014 executada e evidência ligada no progresso.

**Model aprovado em 2026-11-17T17:02:14Z**, incluindo Q-C-34/35: cancelamento
lógico/validade mínima neste IMP, renovação/poda completas em IMP-012; recusa
de nova adesão por prefixos selecionado/confirmado divergentes preserva ramo
saudável. [Decisões registadas](docs/construction-duvidas.md).
[Design integralmente aprovado](memory-bank/bolts/007-arvores/ddd-02-technical-design.md)
em 2026-11-17T17:30:07Z, incluindo ancoramento dos leases, prazo global T/até A
tentativas, lineagens, capacidades e quotas. Revisão ADR aprovada em
2026-11-17T17:50:02Z; apenas Implement autorizado nos quatro caminhos.
[Código e prova incremental](memory-bank/bolts/007-arvores/implementation-walkthrough.md):
1324 testes verdes na regressão anterior à exceção Q-C-36. Após o patch autorizado,
focado NeighborDown 1/0/0/0; duas regressões 1324/1/0/0 (D11a), com isolado D11a
1/0/0/0, sem correções adicionais. Implement para revisão;14 grupos/V-014 integral
não consolidados/aceites. Sem etapa
Test, fecho, commits/push, outro IMP ou gates externos novos.
[Logs anteriores de NeighborDown preservados](experiments/construction/007-arvores/neighbor-down-baseline/README.md);
[investigação consolidada](experiments/construction/007-arvores/neighbor-down-investigation/README.md)
e Q-C-36 fundamentam a exceção específica agora autorizada e aplicada ao teste
histórico, além dos quatro caminhos originais. Negativos e diagnóstico controlado
preservados; [resultados novos da retoma](experiments/construction/007-arvores/q-c-36/README.md).
Retoma Q-C-37 autorizada/aplicada exclusivamente nos dois caminhos adicionais:
[verificação e preservação](experiments/construction/007-arvores/q-c-37/README.md).
D11b1/0/0/0, D11a1/0/0/0, handshake/lifecycle202/0/0/0 e regressão1325/0/0/0.
Sem resposta, Closed/prazo existente terminam e libertam recursos; TCP real com
zero reservas e awaitTermination confirmado. Implement reapresentado, não aprovado.
Fecho exige V-014, regressão aprovada, manual humano, revisão final Waheed e integração.

**Fecho autorizado:** IMP-011/007-arvores complete, história complete e
implemented=true, TASK-014 DONE. Test1328/0/0/0 aprovado, manual humano
Francisco24 e revisão final Waheed cumpridos; versão revista integrada em
main37fa863ed416017e733e692f9565899fb61285ae e V-ADD da cópia extraída aprovado.
[Fecho/prova](memory-bank/bolts/007-arvores/closure-walkthrough.md). Código/JAR,
Q-C-36–39 e negativos preservados. Unidade004-arvores/PHASE-04 em progresso;
sem Java, target, push ou início de outro IMP no fecho documental.

<a id="imp-012"></a>
### IMP-012 — Renovar e podar subscrições

- **Descrição/entrega:** Renovar e podar subscrições. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-04 / 004-arvores / M.
- **Bolt/origem:** [023-arvores](memory-bank/bolts/023-arvores/bolt.md); TASK-015.
- **Ficheiros:** `routing/Subscription.java`, `routing/RoutingService.java`, `routing/SubscriptionLeaseTest.java`.
- **Dependências:** IMP-011 (007-arvores), IMP-010 (022-rotas).
- **ADR:** ADR-005, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-003, REQ-002, REQ-005, REQ-007, REQ-009, REQ-011, REQ-017.
- **Testes exigidos:** V-015. V-015: sair um de dois consumidores mantém tronco ativo; sair o último remove; relógio falso elimina lease órfão; cancelamento velho não remove ramo novo.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Vídeo só permanece autorizado enquanto há procura efetiva.
  - [x] Ramos órfãos desaparecem por timeout.
  - [x] Outros consumidores e fluxos mantêm-se ativos.
  - [x] Validação V-015 executada e evidência ligada no progresso.

**IMP-012 / TASK-015 concluído**,bolt/história023-arvores complete,implemented=true,
por autorização explícita do utilizador após integração local em main
`4d18d1dd8fb50d14ace02609a9133733c20cabfc`. [Fecho](memory-bank/bolts/023-arvores/closure-walkthrough.md)
e [prova de integração](experiments/construction/023-arvores/integration-proof-01/README.md).
Test1379/0/0/0,19 XML,V-015/L01–L24,V-ADD,manual humano Francisco30 e revisão
final Denji cumpridos. Q-C-40–42,wire/caps,código/JAR/logs e negativos preservados.
Âmbito é controlo/autorização de forwarding,sem alegar vídeo/GUI/CORE/metas.
Unidade004/PHASE-04 em progresso; sem Java/push/outro IMP no fecho documental.

<a id="imp-013"></a>
### IMP-013 — Recuperar falhas do upstream TCP

- **Descrição/entrega:** Recuperar falhas do upstream TCP. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-04 / 004-arvores / M.
- **Bolt/origem:** [008-arvores](memory-bank/bolts/008-arvores/bolt.md); TASK-016.
- **Ficheiros:** `routing/RoutingService.java`, `routing/Route.java`, `routing/RecoveryTest.java`.
- **Dependências:** IMP-010 (022-rotas), IMP-012 (023-arvores).
- **ADR:** ADR-005, ADR-020, ADR-024, ADR-025.
- **REQ/NFR/CON/INT:** CON-008, INT-001, INT-002, NFR-003, REQ-002, REQ-006, REQ-009.
- **Testes exigidos:** V-016. V-016: cortar upstream num losango leva a caminho alternativo sem ciclo; sem alternativa termina UNAVAILABLE; regresso permite recuperar; streams da outra origem continuam.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Há recuperação quando existe caminho até à mesma fonte.
  - [x] Ausência de caminho é visível e não produz laço.
  - [x] Estado antigo não é reativado por mensagens atrasadas.
  - [x] Validação V-016 executada e evidência ligada no progresso.

IMP-013/008-arvores/TASK-016 concluído após integração em main 447ae4b.
Bolt/história complete,implemented=true,TASK-016 DONE. Test1419/0/0/0,20 XML,
V-016/R01–R18,manual humano Luis7etapas/28checks e revisão final Fillmore
aprovados. [Fecho](memory-bank/bolts/008-arvores/closure-walkthrough.md). Código/JAR/hashes/negativos preservados;
R17 inicial continua sem causa estabelecida e métricas controladas não a
demonstram. Unidade004/PHASE-04 em progresso,15 bolts complete/20planned,
nenhum bolt em execução.024-arvores apenas desimpedido,nenhum outro IMP iniciado.
Commit/push autorizados; sem novo código/build/manual ou gate externo.

<a id="imp-014"></a>
### IMP-014 — Trocar parent com histerese

- **Descrição/entrega:** Trocar parent com histerese. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-04 / 004-arvores / M.
- **Bolt/origem:** [024-arvores](memory-bank/bolts/024-arvores/bolt.md); TASK-017.
- **Ficheiros:** `routing/RoutingService.java`, `routing/RouteMetric.java`, `routing/RouteSwitchTest.java`, `overlay/OverlayNode.java`, `app/OttApplication.java` (excepção Q-C-47-B aprovada).
- **Dependências:** IMP-013 (008-arvores), IMP-010 (022-rotas).
- **ADR:** ADR-005, ADR-016, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-001, NFR-003, REQ-009, REQ-014.
- **Testes exigidos:** V-017. V-017: séries temporais predeterminadas não oscilam junto do limiar; melhoria sustentada troca; falha troca sem esperar permanência; troca falhada mantém parent antigo válido.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Política corresponde aos parâmetros documentados.
  - [x] Um upstream é confirmado no snapshot.
  - [x] Tráfego transitório e limites da troca são explicitados.
  - [x] Validação V-017 executada e evidência ligada no progresso.

Estado reconciliado em 2026-11-22T23:10:04Z: **024-arvores/IMP-014 e 009-arvores/IMP-015 complete; TASK-017/018 DONE**, com V-017/S01–S18 e V-018 executadas. Manual humano e Test aprovados; revisão final de Waheed das duas versões confirmada pelo utilizador. Integração em main comprovada pelos PRs #5 (ce76726) e #6 (1ee8db6). Regressão atual JDK21: **1459/0/0/0, 21 XML**. PHASE-04/unidade004 **DONE/complete**, com coordenação de Fillmore e revisão dos três membros confirmadas pelo utilizador. Total: **17 bolts complete, 0 in-progress, 18 planned**; nenhum novo IMP iniciado. Negativos e hashes preservados. R17 inicial continua sem causa estabelecida; a integração com métricas controladas não demonstra a sua causa. G-ASSESSMENTS mantém a pendência de informação docente sobre data/conteúdo; o marco técnico concluído não prova avaliação ou submissão externa. [Evidência e proveniência das confirmações](experiments/construction/024-arvores/closure-reconciliation-01/README.md).


Checkpoint anterior ADR (histórico, substituído por Q-C-47-B)2026-11-21T14:56:21Z: Model/Q-C-45/46 e Design aprovados.
Apenas [revisão ADR](memory-bank/bolts/024-arvores/adr-review.md) autorizada/preparada;
APIs reais conferidas. [Q-C-47](docs/construction-duvidas.md) apresenta impedimento
de observabilidade e propostas não aprovadas. Os três caminhos acima e contratos
normativos mantêm-se, sem aplicação das propostas. Sem Implement/Test/Maven,
alterações Java, commits/push ou outro IMP; V-017/S01–S18 não executados.
Regressão JDK21, manual humano antes da aprovação Test, Waheed e integração
necessários ao fecho; sem gate externo adicional. R17 histórico sem causa estabelecida.

Q-C-47-B/ADR aprovados explicitamente em registo2026-11-21T15:03:15Z: cinco caminhos
autorizados acima. Payload imutável de início/sucesso/falha de troca em
RoutingService.Event, sink explícito em OverlayNode e ligação à fila limitada
console.log de OttApplication. Snapshot/construtores/factories anteriores e
tratamento fatal preservados. Confirmação publicada antes de sucesso/poda.
Sem log por amostra, I/O bloqueante no owner, dependência/thread/fila nova.
Apenas Implement autorizado; sem Test/fecho/commit/push. V-017 ainda por consolidar;
R17 inicial sem causa estabelecida. O checkpoint ADR anterior é histórico.

Checkpoint Implement2026-11-21T15:36:31Z: [walkthrough para revisão](memory-bank/bolts/024-arvores/implementation-walkthrough.md).
Regressão incremental actual1449/0/0/0 JDK21.0.13.1,21 XML:1419 históricos
intactos+30 novos. Q-C-47-B/ADR aprovadas; Implement em cinco caminhos para revisão,
sem avanço a Test, fecho, commits/push ou outro IMP. Snapshot/construtores/factories
preservados; payload/sink e fila limitada verificados até à saída real. Negativo
S13-transfer4vs5 reproduzido/corrigido no âmbito e preservado; R17 histórico sem
causa estabelecida, não explicada pela integração controlada. V-017 formal,
clean verify/JAR de entrega, regressão aprovada, manual humano antes de aprovar
Test, Waheed e integração pendentes; sem gate externo adicional.

<a id="imp-015"></a>
### IMP-015 — Demonstrar o segundo marco

- **Descrição/entrega:** Demonstrar o segundo marco. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-04 / 004-arvores / S.
- **Bolt/origem:** [009-arvores](memory-bank/bolts/009-arvores/bolt.md); TASK-018.
- **Ficheiros:** `experiments/milestone-2/`.
- **Dependências:** IMP-010 (022-rotas), IMP-014 (024-arvores).
- **ADR:** ADR-008, ADR-023, ADR-024.
- **REQ/NFR/CON/INT:** CON-007, INT-001, INT-002, NFR-005.
- **Testes exigidos:** V-018. V-018: reprodução independente da ativação/poda/failover usando logs e snapshots; revisão do material contra os critérios de gestão de fluxos e controlo do PDF.
- **Gates:** G-ASSESSMENTS.
- **Critérios de aceitação:**

  - [x] Demonstração mostra isolamento entre fluxos e procura agregada.
  - [x] Falha e alteração de RTT têm evidência verificável.
  - [x] Conteúdo e estado do marco estão registados.
  - [x] Validação V-018 executada e evidência ligada no progresso.

Estado reconciliado em 2026-11-22T23:10:04Z: **024-arvores/IMP-014 e 009-arvores/IMP-015 complete; TASK-017/018 DONE**, com V-017/S01–S18 e V-018 executadas. Manual humano e Test aprovados; revisão final de Waheed das duas versões confirmada pelo utilizador. Integração em main comprovada pelos PRs #5 (ce76726) e #6 (1ee8db6). Regressão atual JDK21: **1459/0/0/0, 21 XML**. PHASE-04/unidade004 **DONE/complete**, com coordenação de Fillmore e revisão dos três membros confirmadas pelo utilizador. Total: **17 bolts complete, 0 in-progress, 18 planned**; nenhum novo IMP iniciado. Negativos e hashes preservados. R17 inicial continua sem causa estabelecida; a integração com métricas controladas não demonstra a sua causa. G-ASSESSMENTS mantém a pendência de informação docente sobre data/conteúdo; o marco técnico concluído não prova avaliação ou submissão externa. [Evidência e proveniência das confirmações](experiments/construction/024-arvores/closure-reconciliation-01/README.md).


<a id="imp-016"></a>
### IMP-016 — Codificar datagramas e fragmentos

- **Descrição/entrega:** Codificar datagramas e fragmentos. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [010-video](memory-bank/bolts/010-video/bolt.md); TASK-019.
- **Ficheiros:** `streaming/StreamPacket.java`, `streaming/StreamPacketTest.java`.
- **Dependências:** IMP-015 (009-arvores).
- **ADR:** ADR-002, ADR-006, ADR-007, ADR-009, ADR-021, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-001, REQ-010, REQ-015, REQ-018, REQ-021.
- **Testes exigidos:** V-019. V-019: fixtures de bytes confirmam offsets 0–64; recombinação manual dos payloads recupera exatamente o frame; nenhum datagrama excede 1200 bytes; inputs inválidos são rejeitados.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [ ] Formato coincide com contrato v1.
  - [ ] Limites são impostos antes de alocar.
  - [ ] Fragmentação cobre todas as fronteiras sem bytes perdidos.
  - [ ] Validação V-019 executada e evidência ligada no progresso.

<a id="imp-017"></a>
### IMP-017 — Preparar quatro conteúdos distintos

- **Descrição/entrega:** Preparar quatro conteúdos distintos. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [011-video](memory-bank/bolts/011-video/bolt.md); TASK-020 parte A.
- **Ficheiros:** `Projeto/src/main/resources/media/`, `experiments/media/manifest.json`.
- **Dependências:** IMP-015 (009-arvores), IMP-016 (010-video).
- **ADR:** ADR-006, ADR-009, ADR-021, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-001, REQ-012, REQ-013, REQ-015, REQ-018.
- **Testes exigidos:** V-020-A. V-020-A: inspeção de todos os registos/JPEG e comparação de conteúdos/hashes; recurso indisponível mantém gate G-MEDIA.
- **Gates:** G-MEDIA.
- **Critérios de aceitação:**

  - [ ] Quatro conteúdos identificáveis, dois por origem, preparados no perfil de cinco dígitos/JPEG.
  - [ ] Proveniência, parâmetros de preparação, hashes e FPS registados; cópias idênticas não contam como vídeos distintos.
  - [ ] Cada JPEG respeita o limite e é descodificável; condições de redistribuição ainda pendentes ficam explícitas para TASK-030.

<a id="imp-018"></a>
### IMP-018 — Ler o perfil MJPEG confirmado

- **Descrição/entrega:** Ler o perfil MJPEG confirmado. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [025-video](memory-bank/bolts/025-video/bolt.md); TASK-020 parte B.
- **Ficheiros:** `server/VideoSource.java`, `server/VideoSourceTest.java`.
- **Dependências:** IMP-015 (009-arvores), IMP-017 (011-video).
- **ADR:** ADR-006, ADR-009, ADR-021, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-001, REQ-012, REQ-013, REQ-015, REQ-018.
- **Testes exigidos:** V-020-B. V-020-B: ficheiros de dois frames, leituras parciais, cada truncatura e limite; teste de ImageIO sem GUI.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Ler L bytes após cinco dígitos ASCII; EOF só é limpo entre registos.
  - [x] Prefixo inválido/parcial, zero, excesso de tamanho, truncatura e JPEG inválido têm erro localizado antes de publicação.
  - [x] Fixtures independentes produzem os bytes esperados e o leitor fecha recursos.

Checkpoint documental 2026-11-25T15:32:21Z: IMP-018/025-video iniciado apenas em Model.
[Model para revisão](memory-bank/bolts/025-video/ddd-01-domain-model.md),
LOCAL-01/02 propostos,sem alteração normativa. M01–M14/V-020-B por executar;
sem Design/ADR/Java/Implement/Test/Maven,commits/push ou novo gate externo.
Dois caminhos acima preservados;TASK-020 parte A concluída eB/C pendentes.

Checkpoint documental 2026-11-25T15:46:47Z: Model/IMP-018-LOCAL-01/02 aprovados,
[Design de025-video para revisão](memory-bank/bolts/025-video/ddd-02-technical-design.md),sem contrato/API implementado.
Dois caminhos preservados;sem pacing/loop/emissão/configuração/protocolo.
M01–M14/V-020-B não executados;seis problemas V-ADD pendentes antes do fecho,
validação não aprovada. Sem Java/Implement,commits/push ou gate externo novo.

Checkpoint documental 2026-11-25T16:00:22Z: Design/guardas aprovados,apenas
[revisão ADR de025-video](memory-bank/bolts/025-video/adr-review.md) para
aprovação. APIs reais conferidas,sem impedimento de âmbito identificado;
A05/A06 propõem precisões de propagação/cleanup antes de código.
Dois caminhos e limites aprovados mantidos;sem Implement,alteração de
config/protocolo,commits/push. M01–M14/V-020-B por executar;seis erros V-ADD
pendentes antes do fecho,não aprovados. Sem gate externo adicional.

Checkpoint documental 2026-11-25T16:28:55Z: ADR/A05/A06 aprovados;
[Implement de025-video para revisão](memory-bank/bolts/025-video/implementation-walkthrough.md), apenas dois caminhos.
45 testes novos M01–M14 e regressão incremental JDK21 de1582/0/0/0,23 XML.
V-020-B consolidado/Test pendentes. Sem leitura integral dos quatro vídeos
pelo novo leitor (checkout contém ponteiros LFS, sem materialização).
Guardas aprovadas mantidas;16MiB apenas raster, não JVM/decoder total.
Negativo inicial de compilação, históricos e remoções da demo preservados;
seis problemas V-ADD pendentes antes do fecho, sem validação aprovada.
Sem Test, fecho, commits/push, IMP-019 ou gate externo adicional.

Checkpoint documental 2026-11-25T16:50:39Z: Implement aprovado; [Test em curso](memory-bank/bolts/025-video/ddd-03-test-report.md).
Clean verify JDK21 com1582/0/0/0,23 XML e JAR novo/SHA-256. M01–M14 locais
passam; V-020-B pendente de prova dos quatro conteúdos completos pelo novo
leitor e manual humano aplicável. Binários ausentes (LFS/cache), sem aprovação
Test pedida. Patch documental V-ADD de3 paths apresentado/autorizado/aplicado,
validação0 erros; código aprovado, validador, negativos e remoções preservados.
Sem fecho, commits/push ou IMP-019; Denji/integração e A/B/C mantidos.

Checkpoint 2026-11-25T17:06:50Z: quatro binários completos recuperados/verificados,
[prova nova](experiments/construction/025-video/test-02/full-content-consolidation.json)
com22687 frames, hashes/EOF/cleanup. Negativo pessoal preservado; o utilizador
delegou execução em Codex e autorizou commit/fecho condicional, satisfeito pela
nova run automática saída0. Não se declara manual humano concluído. Denji
aprovou a versão, confirmado pelo utilizador; integrar localmente antes de025 DONE.
Sem rebuild/push/IMP-019; TASK-020 só fecha apósA/B/C.

Fecho 2026-11-25T17:11:00Z: IMP-018/025-video complete, [prova e fecho](memory-bank/bolts/025-video/closure-walkthrough.md).
Test aceite por condição expressa após delegação em Codex, sem manual humano
fictício; Denji aprovado e código integrado localmente maine896643.
Sem rebuild/push/IMP-019; TASK-020 apenasA/B concluídas, C pendente.

<a id="imp-019"></a>
### IMP-019 — Emitir fontes com pacing e procura

- **Descrição/entrega:** Emitir fontes com pacing e procura. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [026-video](memory-bank/bolts/026-video/bolt.md); TASK-020 parte C.
- **Ficheiros:** `server/StreamingServer.java`, `server/StreamingServerTest.java`, `app/OttApplication.java`, `overlay/OverlayNode.java`, `routing/RoutingService.java`, `overlay/OverlayNodeRoutingTest.java`, `routing/RoutingServiceTest.java`, `app/OttApplicationTest.java`, `routing/RouteTraceTest.java`.
- **Dependências:** IMP-015 (009-arvores), IMP-018 (025-video).
- **ADR:** ADR-006, ADR-009, ADR-021, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-001, REQ-012, REQ-013, REQ-015, REQ-018.
- **Testes exigidos:** V-020-C. V-020-C: relógio/scheduler falso demonstra pacing, suspensão/retoma, loop, EOF e isolamento.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Emitir só com procura confirmada, ao FPS configurado, sem catch-up ilimitado.
  - [x] Streams mantêm posição/seq/timeline independentes; loop preserva monotonia e EOF sem loop retira só essa stream.
  - [x] Stop e shutdown cancelam emissão e fecham fontes sem afetar a outra origem.

Checkpoint documental 2026-11-28T14:54:27Z: 026-video iniciado apenas em Model por seleção
explícita do utilizador. [Model proposto](memory-bank/bolts/026-video/ddd-01-domain-model.md), Q-C-48/49 para aprovação,
sem alteração normativa ou de código. P01–P20/V-020-C planeados/não executados;
três caminhos acima preservados. Sem leitura de fontes, Design/Implement/Maven,
commits/push ou novo gate externo;TASK-020 C apenasModel, pai IN PROGRESS.

Checkpoint 2026-11-28T15:18:50Z: Model eQ-C-48/49 aprovados; [Design proposto](memory-bank/bolts/026-video/ddd-02-technical-design.md).
Políticas aprovadas mantidas, com cadência/timeline exatas, fronteiras de procura,
qualificação, W/filas/fairness/reservas e shutdown global detalhados para revisão.
APIs de integração não presumidas; A01–A08 para futura conferência emADR.
Três caminhos acima preservados;sem fontes/Java/Implement/Maven, commits/push.
P01–P20/V-020-C continuam por executar, sem gates externos adicionais.

Checkpoint 2026-11-28T15:33:45Z: Design aprovado; [revisão ADR](memory-bank/bolts/026-video/adr-review.md)
A01–A08 conferida nos fontes reais. Impedimento: faltam acesso ao owner,
notificações de procura/revogação e delegação de disponibilidade local.
**Q-C-50 é proposta pendente**, de três para oito caminhos, não ampliação aplicada:
acrescentar OverlayNode.java, RoutingService.java e os testes existentes
OverlayNodeRoutingTest.java, RoutingServiceTest.java, OttApplicationTest.java.
Âmbito normativo acima continua nos três caminhos; sem código/Implement,
commits/push ou outro IMP. UNWIRED recusado, sem alegar UDP; P01–P20 por executar.

Checkpoint 2026-11-28T15:48:00Z: Revisão ADR e Q-C-50 aprovadas pelo utilizador;
âmbito normativo ampliado para os 8 caminhos acima antes de iniciar Implement.
current_stage=implement; P01–P20/V-020-C por executar na etapa Implement.

Checkpoint 2026-11-28T19:55:07Z: utilizador aprovou Test, fecho do bolt e commit.
OpenJDK 21.0.13.1/Maven 3.6.3: foco t14–t16 5/5, suíte pertinente 150/150,
completa 1599/1599. JaCoCo 0.8.12: bundle 7573/8252 (91,77%), linhas
executáveis adicionadas 673/825 (81,58%), ambos acima de 80%.
[Relatório](memory-bank/bolts/026-video/ddd-03-test-report.md);
026-video complete e história 008 complete/implemented=true. TASK-020 continua
IN PROGRESS: este checkpoint conclui somente o bolt da parte C, sem marcar
DONE o pai ou PHASE-05 e sem alegar manual humano, revisão Denji ou integração.

Adenda 2026-11-28T16:15:00Z: `routing/RouteTraceTest.java` autorizado como 9.º caminho,
estritamente para dotar os fixtures de `CliGraph` com ficheiros `.Mjpeg` mínimos
válidos para `t14`–`t16`; sem alteração de produção fora dos oito caminhos e sem
validar `implement`.

<a id="imp-020"></a>
### IMP-020 — Encaminhar datagramas pela árvore

- **Descrição/entrega:** Encaminhar datagramas pela árvore. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [012-video](memory-bank/bolts/012-video/bolt.md); TASK-021.
- **Ficheiros de produção implementados e aprovados:**
  - `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java` — admissão OTT1, autorização contra snapshot, deduplicação, entrega local, fan-out, FIFO egress partilhada por sessão downstream e counters.
  - `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java` — novo transporte exclusivamente de datagramas de vídeo OTT1; bind em `advertised.host:data.port`, receção/envio não bloqueantes e fecho limitado. Não altera `Transport.java`.
  - `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java` — compõe transporte e forwarder para papéis overlay, liga a entrada UDP e a `StreamingServer.FramePort` local, e gere o ciclo de vida conjunto. Controlo permanece TCP.
- **Ficheiros de teste autorizados para Test:**
  - `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java` — autorização, deduplicação/fan-out, counters, injeção local e drop-oldest cruzado numa FIFO partilhada, com capacidade configurada.
  - `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java` — novo teste de bind, receção/envio UDP loopback, limites de datagrama e fecho de recursos.
  - `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java` — composição de portas de vídeo e ciclo de vida UDP/TCP.
  - `Projeto/src/test/java/pt/uminho/esr/ott/integration/VideoForwardingIntegrationTest.java` — novo V-021, com composição real e UDP loopback entre origem, relay e dois sinks.
- Autorização adicional específica: `Projeto/src/test/java/pt/uminho/esr/ott/routing/RouteTraceTest.java` foi alterado apenas para substituir sockets que ocupavam `data.port` por observação UDP com `strace`; nenhum ficheiro de produção fora da allowlist foi alterado.
- **Fronteiras:** vídeo usa socket UDP próprio OTT1; mensagens de controlo continuam no TCP existente. Não alterar `Projeto/src/main/java/pt/uminho/esr/ott/transport/Transport.java`, formato/configuração OTT1, routing owner, ou qualquer outro ficheiro Java. A composição usa snapshots publicados pelo owner e a porta `FramePort` existente; não criar um segundo owner.
- **Dependências:** IMP-015 (009-arvores), IMP-016 (010-video).
- **ADR:** ADR-002, ADR-006, ADR-016, ADR-017, ADR-021, ADR-022, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-001, NFR-002, REQ-007, REQ-010, REQ-011, REQ-015, REQ-021.
- **Decisão Q-C-51:** opção 1, aceite explicitamente em 2026-11-28T20:25:27Z. A fila é agregada por sessão downstream, com capacidade total `video.egress.capacity` (1..256); saturação remove o item mais antigo da FIFO, independentemente do `streamId`, e admite o mais recente. A perda cruzada é aceite; não criar quotas/filas por stream nem multiplicar o limite.
- **Decisão Q-C-52:** hostnames ASCII continuam suportados; a resolução dos peers ocorre em background, fora dos percursos de ingress e envio UDP. Por hostname ativo, executar três tentativas totais por ciclo: imediata, retry após 500 ms e retry após 1 s, ambos com jitter até 10% e teto de 5 s. Após três falhas, aguardar cooldown de 5 s antes de novo ciclo. Estado/retries são por host; falhas DNS não são globais nem fatais para o serviço/TCP. Warmup considera apenas confirmações visíveis em `clock.getAsLong()` e respetivos upstream/downstreams válidos. Host ausente de todas as rotas visíveis é removido do cache e retries pendentes cancelados; resultado em curso é ignorado se a entrada deixou de ser ativa ou foi substituída; reentrada inicia ciclo novo imediato.
- **Testes exigidos:** V-021 usa UDP loopback real através da composição de produção (não substitui UdpTransport/integração por fakes). Para F fragmentos, observa exatamente F datagramas OTT1 por aresta origem→relay e F em cada ramo relay→sink, uma cópia por `(streamId, sessionId, frameSeq, fragmentIndex)` e bytes inalterados. Origem não autorizada e epoch retirada/antiga produzem zero entregas/envios. Saturação determinística de uma saída com capacidade C mantém a FIFO em C, descarta exatamente o item globalmente mais antigo mesmo quando pertence a outra stream, admite o mais recente e atribui o descarte à stream do item removido; outras saídas continuam e o controlo TCP responde dentro do timeout configurado. Fecho encerra sockets/workers dentro do orçamento de shutdown.
- **Warmup e prova:** pacotes UDP podem ser descartados até o hostname ativo estar resolvido. Esta perda de arranque deve ser registada, mas não conta como prova V-021 nem substitui as contagens exatas no intervalo medido após resolução.
- **Gates:** Implement aprovado em 2026-11-28T22:45:21Z; Test autorizado em 2026-11-28T22:47:24Z e aceite pelo utilizador em 2026-11-28T23:36:35Z. O utilizador instruiu o fecho local sem alegar revisão independente por Fillmore, reprodução manual ou merge em `main`.
- **Critérios de aceitação:**

  - [x] A composição de produção liga UDP OTT1 de ingress/egress e origem local através de `StreamForwarder`, mantendo controlo TCP e sem alterar `Transport.java`.
  - [x] Envios correspondem apenas ao snapshot ativo; origem não autorizada, stream/epoch antiga e sessão substituída não chegam a sinks.
  - [x] Em estado estável, existe uma cópia por datagrama/fragmento para cada downstream confirmado; bytes OTT1 permanecem idênticos.
  - [x] Cada sessão downstream tem uma FIFO agregada limitada por `video.egress.capacity`; saturação aplica drop-oldest global por ordem de admissão, inclusive entre streams.
  - [x] Counters distinguem descarte (incluindo saturação atribuído ao item removido), sucesso local de envio e aceitação da entrega local.
  - [x] UDP saturado não bloqueia processamento/controlo TCP nem a progressão de outra saída.
  - [x] DNS de peers não bloqueia ingress/envio UDP; falhas e retries são por host e hosts fora de rotas visíveis são removidos do cache.
  - [x] Encerramento termina sockets/workers UDP dentro do orçamento configurado.
  - [x] V-021 executada e evidência ligada no progresso; aceite explicitamente pelo utilizador.
- **Critérios legados rastreáveis, cumpridos e detalhados acima:**
  - [x] Envios correspondem apenas ao snapshot ativo.
  - [x] Replicação é única por destino em estado estável.
  - [x] Counters distinguem descarte, envio e entrega local.
  - [x] Validação V-021 executada e evidência ligada no progresso.
- **Resultado Test:** IMP-020 66/66, `RouteTraceTest` 41/41, suíte completa 1612/1612 sem falhas/erros/skips; JaCoCo 0.8.12 bundle 8105/9037 linhas (89,69%, gate >80%). Evidência: [relatório](memory-bank/bolts/012-video/ddd-03-test-report.md).

<a id="imp-021"></a>
### IMP-021 — Reconstituir frames com prazo

- **Descrição/entrega:** Reconstituir frames com prazo. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [027-video](memory-bank/bolts/027-video/bolt.md); TASK-022.
- **Ficheiros:** `client/FrameAssembler.java`, `client/FrameAssemblerTest.java`.
- **Dependências:** IMP-015 (009-arvores), IMP-020 (012-video).
- **ADR:** ADR-002, ADR-006, ADR-016, ADR-018, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, NFR-001, NFR-003, REQ-015, REQ-018, REQ-021.
- **Testes exigidos:** V-022. V-022: permutações determinísticas recuperam frame; perda expira; duplicado não aumenta memória nem deadline; flood não supera oito montagens; epoch novo limpa buffers. O teste de JPEG corrompido pertence ao decoder/player em V-023.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [x] Reordenação não corrompe frames completos.
  - [x] Perda e overflow têm fim e razão observáveis.
  - [x] Não existe espera ilimitada por um fragmento.
  - [x] Validação V-022 executada e evidência ligada no progresso.

Checkpoint documental 2026-11-30T16:24:02Z: 027-video iniciado apenas em Model por seleção1.
[Modelo proposto](memory-bank/bolts/027-video/ddd-01-domain-model.md), Q-C-53/54 por aprovar;
nenhuma política normativa/ADR alterada. Dois caminhos acima preservados,
F01–F20/V-022 por executar. V-ADD interrompido por erro pré-existente de parse,
não aprovado; LOCAL-01 preserva o diagnóstico. Sem leitura de fontes/código,
Design/Implement/Maven, commits/push ou gates externos adicionais.

Checkpoint 2026-11-30T16:41:23Z: Model/Q-C-53/54 aprovados; [Design para revisão](memory-bank/bolts/027-video/ddd-02-technical-design.md).
Ordem M→D→O, contexto/tempo/saída e limites concretizados; APIs reais a conferir
emADR, sem scheduler/integração presumidos. Dois caminhos preservados, sem
fontes Java/Implement/Maven/commits/push. F01–F20/V-022 continuam por executar;
LOCAL-01 e negativos preservados, correção documental proposta sem aplicação;
V-ADD real não aprovado, sem gates externos adicionais.

Fecho aprovado e executado: [027-video/IMP-021](memory-bank/bolts/027-video/closure-walkthrough.md), TASK-022 DONE.
V-022/F01–F20:40/40, regressão JDK21 preservada1652/0/0/0, manual pessoal Luis7/7;
revisão final Waheed confirmada e versão revista integrada localmente em main.
Biblioteca autónoma: sem integração App/player/scheduler ou vídeo alegados;
R17 inicial sem causa estabelecida. Históricos/negativos/originais preservados,
sem novo build, push, início de outro IMP ou gates externos adicionais.

<a id="imp-022"></a>
### IMP-022 — Apresentar catálogo e vídeo Swing

- **Descrição/entrega:** Apresentar catálogo e vídeo Swing. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [013-video](memory-bank/bolts/013-video/bolt.md); TASK-023.
- **Ficheiros:** `client/StreamingClient.java`, `client/VideoPlayer.java`, `client/VideoPlayerTest.java`.
- **Dependências:** IMP-015 (009-arvores), IMP-021 (027-video).
- **ADR:** ADR-006, ADR-024.
- **REQ/NFR/CON/INT:** INT-001, INT-002, REQ-015, REQ-016, REQ-018.
- **Testes exigidos:** V-023. V-023: testar presenter e frame sink sem GUI; na bancada gráfica verificar vídeo, seleção e fecho manualmente, registando imagem/roteiro. Ausência de display é erro explicativo, não sucesso GUI.
- **Gates:** G-GUI.
- **Critérios de aceitação:**

  - [ ] Janela reproduz frames de conteúdo identificável.
  - [ ] Seleção e stop respeitam uma subscrição local.
  - [ ] Rede e descodificação não bloqueiam EDT.
  - [ ] Validação V-023 executada e evidência ligada no progresso.

Checkpoint 2026-12-01T13:32:43Z: Plan/Q-C-55 alternativa A/Q-C-56 aprovados, apenas Implement
nos três caminhos. [Walkthrough](memory-bank/bolts/013-video/implementation-walkthrough.md): presenter/decoder/vista por portas explícitas,
retirada confirmada e contexto/recursos limitados; UNWIRED recusado. Integração
App/UDP/assembler/tick fica IMP-023, com conferência prévia de contratos/âmbito.
U01–U19/31 testes e regressão JDK21 final1683/0/0/0; U20/manual gráfico/G-GUI
não executados e V-023 consolidado/Test pendentes. Implement para revisão, sem
fecho/commits/push/outro IMP. Fillmore/integração para DONE; sem gate externo novo.

<a id="imp-023"></a>
### IMP-023 — Integrar duas origens e quatro streams

- **Descrição/entrega:** Integrar duas origens e quatro streams. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-05 / 005-video / M.
- **Bolt/origem:** [028-video](memory-bank/bolts/028-video/bolt.md); TASK-024.
- **Ficheiros:** `app/OttApplication.java`, `app/ClientRuntime.java`, `overlay/OverlayNode.java`, `routing/RoutingService.java`, `streaming/StreamForwarder.java`, `server/StreamingServer.java`, `Projeto/src/test/java/pt/uminho/esr/ott/app/ClientRuntimeTest.java`, `Projeto/src/test/java/pt/uminho/esr/ott/integration/`, `Projeto/src/test/resources/`, `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java`, `client/StreamingClient.java`, `client/VideoPlayer.java`, `Projeto/src/test/java/pt/uminho/esr/ott/client/VideoPlayerTest.java`.
- **Dependências:** IMP-015 (009-arvores), IMP-022 (013-video), IMP-019 (026-video).
- **ADR:** ADR-006, ADR-008, ADR-020, ADR-024, ADR-036.
- **REQ/NFR/CON/INT:** INT-001, INT-002, REQ-007, REQ-012, REQ-013, REQ-015, REQ-016, REQ-023.
- **Testes exigidos:** V-024. V-024: duas origens anunciam e fornecem quatro vídeos; sinks confirmam stream/session/conteúdo; partilha e isolamento são medidos; GUI reproduz pelo menos uma amostra de cada UUID com evidência.
- **Gates:** G-GUI.
- **Critérios de aceitação:**

  - [ ] Quatro fluxos distintos são utilizáveis.
  - [ ] Partilha e isolamento passam a validação local.
  - [ ] Versão integrada encerra sem threads/sockets pendentes.
  - [ ] Validação V-024 executada e evidência ligada no progresso.

**Contratos aprovados Q-C-57 B/Q-C-58/ADR-036:**

- Binding único de consumidor no owner real; callbacks internos apenas publicam slots imutáveis/sinalização, sem I/O/EDT/callback arbitrário. Nenhum owner paralelo ou polling de tickets/projeções.
- ADMITTED só depois de intenção local efetiva, independentemente do ACK upstream. Sem grant antes de confirmação válida. Intenção admitida sobrevive a UNAVAILABLE; não duplicar T/A ou retry espontâneo.
- RELEASED só depois de remover stream/token/geração de índices/ordens/procura e publicar forwarding sem esse token. Não esperar árvore global vazia/PRUNE remoto; preservar outros consumidores. Cancel void mantém semântica antiga.
- Comando/recibo únicos e correlacionados; reservar capacidade física até conclusão/cleanup real. Projeção coalescida não apaga recibos/prova terminal. controlStopped apenas após limpeza efetiva das intenções.
- ClientGrant opaco emitido pelo owner, na mesma Snapshot de forwarding; vinculado a intenção/token/geração/época/Session/linhagem. Revogar em perda de confirmação/retirada; recuperação emite nova identidade. Renovação compatível conserva contexto e watermark da mesma época. Preservar construtores Snapshot4/5/6 e APIs anteriores.
- Envelope local imutável transporta bytes limitados e grant/confirmação da Snapshot que validou o remetente. Revalidar antes de reservar/copiar/montar/oferecer; contexto antigo nunca recebe grant novo por UUID/época iguais. Factory nomeada aditiva preserva LocalDeliveryPort antiga.
- ClientRuntime separado, um coordenador CLIENT em substituição do worker warmup nesse papel. Um slot de projeção/comando/recibo/terminal; fila local≤egressCapacity≤256 de até1200bytes;1 assembler≤8 frames,2MiB/frame,terminal512. Slots do presenter preservados; isto não limita toda a heap.
- Fairness: controlo/recibos/terminal/prazos antes de até16 datagramas. Um próximo despertar por nextDeadline/grant/DNS, advanceTime mesmo sem tráfego, relógio monotónico/aritmética sem wrap. Não usar warmup DNS como polling de negócio.
- Um presenter partilhado CLI/GUI. Com display: Swing EDT; headless explícito HEADLESS_NO_GUI com decoder real, nunca G-GUI. UNWIRED recusa; sem fallback silencioso se falha janela declarada.
- Shutdown num orçamento global desde primeira solicitação: revogar entrada, retirar intenção mantendo owner vivo até ACK/limpeza terminal real, sinalizar todos os recursos e esperar fora EDT/owner. Timeout/cancel lógico não prova libertação; primária/secundária verificáveis, RuntimeException/Error preservados.

Aprovação registada em 2026-12-02T15:01:49Z; só Implement autorizado nos oito caminhos. V-024/I01–I24/Test/G-GUI ainda não executados; manual humano antes de aprovar Test, Waheed/integração para DONE. IMP-023-LOCAL-01/TASK-020 mantêm-se abertas. Secção de proposta abaixo é histórica.

**Checkpoint de Plan IMP-023 (2026-12-02T14:51:04Z), proposta sem autorização de código:**
[Plan](memory-bank/bolts/028-video/implementation-plan.md) e [ADR-036 proposta local](memory-bank/bolts/028-video/adr-proposal.md),
Q-C-57/58 por aprovar. O allowlist acima permanece vigente. Há proposta explícita
de oito caminhos para owner/retirada/notificações, grant e envelope local,
ClientRuntime separado e testes; não está aplicada. Sem Java/POM/Implement,
V-024 ou GUI executados. Após aprovação, atualizar decisão/contratos/índices
antes de código; não alterar validador ou fundações por inferência.

**Q-C-59 aprovada — exceção exclusiva de nono caminho:** `server/StreamingServer.java`, apenas o patch em experiments/construction/028-video/implement-01/q-c-59-proposal/resolution.patch. EOF/END do VideoSource já libertou a entrada; closeHandle pode classificá-lo CLOSED após close, mantendo FAILED/CLOSE_FAILED intactos. Provar fecho CLOSED do handle substituto e ausência de recursos antes de shutdown completo. Testes/asserções/prazos/negativos preservados; TASK-020/LOCAL-01 abertas. Sem Test/fecho/commits/push/outro IMP.

**Exceção de âmbito autorizada — décimo caminho (2026-12-02T17:09:29.047835+00:00):** `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java`, exclusivamente o patch [resolution.patch](experiments/construction/028-video/implement-budget-01/forwarder-proposal/resolution.patch). A condição de espera observa também metrics.sent, mantendo senderCount, todas as asserções,50 iterações de10ms e timeout15s. Registada antes da aplicação; nenhuma alteração de produção/outros testes nesta correção. Executar teste afetado,classe e novo clean verify JDK21, em evidência separada; apenas build aprovado pode fornecer JAR das fontes corrigidas. Implement permanece pendente; I23/G-GUI humano,TASK-020/LOCAL-01,Waheed e integração pendentes. Sem Test,fecho,commits,push ou outro IMP.

**Q-C-60 aprovada — âmbito treze/Implement apenas (2026-12-02T21:46:30Z):** Q-C-60 aceita: CatalogPolicy.REQUIRE_CATALOG conserva construtores/factories e testes legados. O modo integrado explícito TRUST_CONFIRMED_CONTEXT mantém reprodução já admitida/confirmada apenas com ClientGrant atual,confirmação,Session/época/path e lease válidos. Catálogo continua obrigatório para novas seleções;perda de catálogo isolada não revoga autoridade válida,não cria Play,intenção,T/A nem prolonga lease/reinicia watermark. Revogação real,Stop,substituição deSession/época/path e fecho continuam efetivos. O adapter revalida antes de ofertas e por prazo. Diagnóstico video aditivo authorityValid/clientDetail,limitado e sem nova fila/thread. Auxiliar confirma resposta exata ao Play:requested=false não esperaPLAYING;recusa,evidência posterior de elegibilidade e ativação no prazo são estados distintos,sem inventar causa atómica. Uma só data-limite20s e consultas150ms;diagnóstico secundário não substitui recusa. Nenhuma aprovação Test/I23/G-GUI,LOCAL-01,Waheed,integração ou causa R17/recusa inferida. Patches exclusivos:[library-contract.patch](experiments/construction/028-video/test-diagnosis-01/proposal/library-contract.patch) e[auxiliary.patch](experiments/construction/028-video/test-diagnosis-01/proposal/auxiliary.patch). Registar contratos/índices antes de aplicar;histórico anterior preservado. [Design aceite](memory-bank/bolts/028-video/design-q-c-60.md).

**Autorização adicional exclusiva U13 (2026-12-02T21:56:18Z):** apenas [resolution.patch](experiments/construction/028-video/implement-q-c-60-01/u13-proposal/resolution.patch) emclient/VideoPlayerTest.java,U13. Não amplia as13entradas nem altera produção/contratos:espera pelo registo físico deRELEASE e partilha os2s originais decleanup. Todas as asserções/outros testes/prazos/negativos preservados. Registada antes da aplicação. Apenas Implement,sem Test/manual/fecho/commits/push/outro IMP.

<a id="imp-024"></a>
### IMP-024 — Preparar ambiente e mapa CORE

- **Descrição/entrega:** Preparar ambiente e mapa CORE. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-06 / 006-core / M.
- **Bolt/origem:** [014-core](memory-bank/bolts/014-core/bolt.md); TASK-025 parte A.
- **Ficheiros:** `CORE/topologies/cenario1.xml`, `experiments/scenario-1/config/`, `experiments/scenario-1/environment.md`.
- **Dependências:** IMP-023 (028-video).
- **ADR:** ADR-001, ADR-008, ADR-011, ADR-024.
- **REQ/NFR/CON/INT:** CON-001, INT-001, INT-002, NFR-004, REQ-011, REQ-020, REQ-023.
- **Testes exigidos:** V-025-A. V-025-A: preflight e arranque/terminação dos processos; não alegar cópia única nesta preparação.
- **Gates:** G-CORE, G-GUI.
- **Critérios de aceitação:**

  - [ ] JDK/JAR/volumes/display verificados em sessão CORE real.
  - [ ] Mapa S/R/C1/C2 e bootstrap, IPs/interfaces/portas e rotas IP documentados; advertised UDP pertence ao nó.
  - [ ] Perfis válidos e reachability confirmada sem substituir o XML por defeito.

<a id="imp-025"></a>
### IMP-025 — Medir partilha no cenário de quatro nós

- **Descrição/entrega:** Medir partilha no cenário de quatro nós. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-06 / 006-core / M.
- **Bolt/origem:** [029-core](memory-bank/bolts/029-core/bolt.md); TASK-025 parte B.
- **Ficheiros:** `experiments/scenario-1/`, `experiments/scenario-1/metrics.csv`.
- **Dependências:** IMP-024 (014-core), IMP-023 (028-video).
- **ADR:** ADR-001, ADR-008, ADR-011, ADR-024.
- **REQ/NFR/CON/INT:** CON-001, INT-001, INT-002, NFR-004, REQ-011, REQ-020, REQ-023.
- **Testes exigidos:** V-025-B. V-025-B: cruzar (stream,session,frame,index) no tronco e nas saídas; distinguir warm-up e transição.
- **Gates:** G-CORE.
- **Critérios de aceitação:**

  - [x] Duas saídas recebem a mesma stream com uma cópia por chave no tronco estável sem perda configurada.
  - [x] Parar um consumidor preserva o outro; depois do último stop a poda remove vídeo no prazo medido.
  - [x] Capturas e contadores correspondem a ligações lógicas e manifestos identificam a versão/condições.

- **Estado de execução:** DONE após Test, parecer final de Denji e integração local. [Evidência](memory-bank/bolts/029-core/closure-walkthrough.md).

<a id="imp-026"></a>
### IMP-026 — Validar falhas TCP e limitação UDP

- **Descrição/entrega:** Validar falhas TCP e limitação UDP. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-06 / 006-core / M.
- **Bolt/origem:** [015-core](memory-bank/bolts/015-core/bolt.md); TASK-026 parte A.
- **Ficheiros:** `experiments/scenario-2/failures/`, `experiments/scenario-2/config/`.
- **Dependências:** IMP-023 (028-video), IMP-025 (029-core) e IMP-036 (036-overlay, versão integrada, para o subensaio V-035/D22 no CORE).
- **ADR:** ADR-008, ADR-011, ADR-024, ADR-025.
- **REQ/NFR/CON/INT:** CON-001, CON-008, INT-001, INT-002, NFR-003, REQ-006, REQ-009, REQ-014, REQ-020.
- **Testes exigidos:** V-026-A. V-026-A: três repetições, caminho antes/depois e interrupção; ensaio UDP-only em janela finita com perda/frames e parent observado.
- **Subensaio técnico aprovado:** V-035/D22 no CORE, separado de A1–A6 e da apresentação. Usar `cenario2.xml` com o perfil S–R2–C1 / S–R3–C1, R1 em trânsito IP e C2 fora do overlay deste perfil. Com BOOT parado, matar um relay e exigir aprendizagem após a perda em S e C1, correlacionada com a consulta e a sessão sobrevivente, até 12 s. Só depois matar o outro relay, dentro do TTL original de 60 s. Verificar reparação direta e retoma do vídeo sem novo Play numa janela de 30 s. Fazer três repetições independentes em Test e medir separadamente overlay e vídeo. [ADR-037](#adr-037) · [Plan](memory-bank/bolts/015-core/implementation-plan.md)
- **Gates:** G-CORE.
- **Critérios de aceitação:**

  - [x] Morte de processo e quebra TCP recuperam por alternativa até à mesma origem, quando existe; partição fica UNAVAILABLE.
  - [x] Bloqueio apenas UDP com sondas TCP saudáveis é registado como limitação, sem exigir recuperação ou troca de parent.
  - [x] Ensaios têm deadline e cronologia; recuperação IP é distinguida da recuperação aplicacional.
  - [x] Subensaio V-035/D22 no CORE prova aprendizagem nos dois extremos antes da segunda morte, uma ligação direta em isolamento e retoma do vídeo com a mesma intenção e época.

D22 aprovado tecnicamente (3/3). [Prova de Test](memory-bank/bolts/015-core/test-walkthrough.md#d22-em-core-real)

Test, G-CORE e revisão final confirmados. Luis dispensou a repetição manual
completa. [Aprovação e arquivo](experiments/construction/015-core/test-approval-01/README.md)

- **Estado de execução:** DONE após Test, aprovação de G-CORE, parecer de Waheed e integração local. [Evidência](memory-bank/bolts/015-core/closure-walkthrough.md).

<a id="imp-027"></a>
### IMP-027 — Medir adaptação por RTT e estabilidade

- **Descrição/entrega:** Medir adaptação por RTT e estabilidade. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-06 / 006-core / M.
- **Bolt/origem:** [030-core](memory-bank/bolts/030-core/bolt.md); TASK-026 parte B.
- **Ficheiros:** `experiments/scenario-2/adaptation/`, `experiments/scenario-2/metrics.csv`.
- **Dependências:** IMP-026 (015-core), IMP-023 (028-video).
- **ADR:** ADR-008, ADR-011, ADR-024, ADR-025.
- **REQ/NFR/CON/INT:** CON-001, CON-008, INT-001, INT-002, NFR-003, REQ-006, REQ-009, REQ-014, REQ-020.
- **Testes exigidos:** V-026-B. V-026-B: condições fixas/invertidas e ruído; cruzar logs/snapshots, clocks locais e frames.
- **Gates:** G-CORE.
- **Critérios de aceitação:**

  - [ ] Inverter atraso sustentado altera parent só após melhoria/observações/permanência válidas.
  - [ ] Ruído junto do limiar não provoca oscilação; falha TCP ignora histerese.
  - [ ] Três repetições mostram custos, motivo e interrupção, com limites/metas avaliados sem resultados inventados.

O IMP-027 está DONE por confirmação de Luis de que os testes passaram e por
decisão expressa de fecho. Os resultados por condição de V-026-B e o
parecer final de Waheed ficam por documentar.
[Registo de fecho](memory-bank/bolts/030-core/closure-walkthrough.md)

<a id="imp-028"></a>
### IMP-028 — Validar quatro streams e cinco clientes

- **Descrição/entrega:** Validar quatro streams e cinco clientes. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-06 / 006-core / M.
- **Bolt/origem:** [016-core](memory-bank/bolts/016-core/bolt.md); TASK-027.
- **Ficheiros:** `experiments/scenario-3/`, `CORE/topologies/cenario3.xml`.
- **Dependências:** IMP-023 (028-video), IMP-027 (030-core).
- **ADR:** ADR-008, ADR-011, ADR-024.
- **REQ/NFR/CON/INT:** CON-001, INT-001, INT-002, NFR-002, REQ-007, REQ-012, REQ-013, REQ-020.
- **Testes exigidos:** V-027. V-027: quatro conteúdos identificáveis são recebidos de duas origens; cinco clientes funcionam dentro da capacidade configurada; falhas de uma origem não corrompem a outra; partilha no tronco tem evidência.
- **Gates:** G-CORE.
- **Critérios de aceitação:**

  - [ ] Mínimo de dois servidores com dois vídeos cada demonstrado no CORE.
  - [ ] Cinco clientes e rotas alternativas têm evidência.
  - [ ] Falhas e isolamento são descritos com limites.
  - [ ] Validação V-027 executada e evidência ligada no progresso.

<a id="imp-029"></a>
### IMP-029 — Consolidar métricas e limites

- **Descrição/entrega:** Consolidar métricas e limites. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-06 / 006-core / M.
- **Bolt/origem:** [031-core](memory-bank/bolts/031-core/bolt.md); TASK-028.
- **Ficheiros:** `experiments/metrics/`, `experiments/results/`.
- **Dependências:** IMP-028 (016-core), IMP-023 (028-video).
- **ADR:** ADR-008, ADR-022, ADR-024, ADR-025.
- **REQ/NFR/CON/INT:** CON-001, CON-008, INT-001, INT-002, NFR-001, NFR-002, NFR-005, REQ-008, REQ-011, REQ-023.
- **Testes exigidos:** V-028. V-028: auditoria cruzada entre capturas, contadores e eventos de rota; tabela reproduzível de condições/resultados; análise distingue perda de datagrama, frame incompleto e frame não mostrado.
- **Gates:** G-CORE.
- **Critérios de aceitação:**

  - [ ] Resultados são reais, datados e repetíveis.
  - [ ] Critérios de eficiência e adaptação têm evidência.
  - [ ] Limitações e desvios de metas estão documentados.
  - [ ] Validação V-028 executada e evidência ligada no progresso.

<a id="imp-030"></a>
### IMP-030 — Produzir e rever o artigo

- **Descrição/entrega:** Produzir e rever o artigo. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-07 / 007-entrega / M.
- **Bolt/origem:** [017-entrega](memory-bank/bolts/017-entrega/bolt.md); TASK-029.
- **Ficheiros:** `Projeto/docs/Report/report-pi.tex`, `Projeto/docs/Report/bibliography.bib`, `Projeto/docs/Report/ESR-TP2-PL3-G30-Rel.pdf`. Reutilizar o recurso existente `Projeto/docs/Report/universidade.png`. A decisão Q-C-66 substitui os caminhos anteriormente planeados em `report/`.
- **Dependências:** IMP-029 (031-core).
- **ADR:** ADR-023, ADR-024.
- **REQ/NFR/CON/INT:** CON-002, CON-003, INT-001, INT-002, NFR-005, REQ-022.
- **Testes exigidos:** V-029. V-029: revisão por checklist do enunciado; correspondência de figuras/tabelas com dados; contagem de páginas do PDF até 12; protocolo no artigo corresponde aos bytes e comportamento implementados.
- **Gates:** nenhum externo adicional.
- **Critérios de aceitação:**

  - [ ] Artigo cobre arquitetura, protocolos, implementação e avaliação.
  - [ ] Até 12 páginas no ficheiro final.
  - [ ] Todas as afirmações experimentais têm evidência e limites.
  - [ ] Validação V-029 executada e evidência ligada no progresso.

<a id="imp-031"></a>
### IMP-031 — Validar o pacote de entrega

- **Descrição/entrega:** Validar o pacote de entrega. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-07 / 007-entrega / M.
- **Bolt/origem:** [018-entrega](memory-bank/bolts/018-entrega/bolt.md); TASK-030.
- **Ficheiros:** `dist/`, `README.md`, `experiments/delivery-manifest.json`.
- **Dependências:** IMP-030 (017-entrega), IMP-029 (031-core).
- **ADR:** ADR-023, ADR-024.
- **REQ/NFR/CON/INT:** CON-003, CON-004, CON-005, INT-001, INT-002, REQ-023.
- **Testes exigidos:** V-030. V-030: arquivo abre sem paths absolutos/escape; extração limpa passa instruções e testes; PDF abre e continua até 12 páginas; nomes e hashes correspondem ao manifesto.
- **Gates:** G-MEDIA-DISTRIBUTION, G-DELIVERY.
- **Critérios de aceitação:**

  - [ ] PDF e ZIP usam turno/grupo reais.
  - [ ] Entrega é reproduzível a partir da extração.
  - [ ] Não há segredos, caches ou dependências locais não documentadas.
  - [ ] Validação V-030 executada e evidência ligada no progresso.

<a id="imp-032"></a>
### IMP-032 — Preparar e ensaiar a defesa

- **Descrição/entrega:** Preparar e ensaiar a defesa. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-07 / 007-entrega / S.
- **Bolt/origem:** [032-entrega](memory-bank/bolts/032-entrega/bolt.md); TASK-031 parte A.
- **Ficheiros:** `experiments/defense/`, `docs/defesa-final.md`.
- **Dependências:** IMP-031 (018-entrega), IMP-029 (031-core).
- **ADR:** ADR-023, ADR-024.
- **REQ/NFR/CON/INT:** CON-005, CON-006, CON-007, INT-001, INT-002, NFR-005.
- **Testes exigidos:** V-031-A. V-031-A: ensaio cronometrado e revisão da correspondência versão defendida/pacote.
- **Gates:** G-ASSESSMENTS, G-DELIVERY.
- **Critérios de aceitação:**

  - [ ] Ensaio cobre critérios de avaliação, decisões, demonstrações intermédias e limites conhecidos.
  - [ ] Roteiro identifica exatamente PDF/ZIP e versão validados e possui fallback de evidência real.
  - [ ] Prazo/grupo/artefactos conhecidos ou pendências explícitas; preparação não equivale a upload.

<a id="imp-033"></a>
### IMP-033 — Registar a submissão humana

- **Descrição/entrega:** Registar a submissão humana. Produzir este incremento e a sua prova, preservando os restantes componentes.
- **Fase/unidade/tamanho:** PHASE-07 / 007-entrega / S.
- **Bolt/origem:** [033-entrega](memory-bank/bolts/033-entrega/bolt.md); TASK-031 parte B.
- **Ficheiros:** `experiments/submission-confirmation.md`.
- **Dependências:** IMP-029 (031-core), IMP-032 (032-entrega).
- **ADR:** ADR-023, ADR-024.
- **REQ/NFR/CON/INT:** CON-005, CON-006, CON-007, INT-001, INT-002, NFR-005.
- **Testes exigidos:** V-031-B. V-031-B: inspeção humana da submissão e do manifesto; enquanto faltar confirmação, estado permanece pendente.
- **Gates:** G-SUBMISSION, G-DELIVERY.
- **Critérios de aceitação:**

  - [ ] A equipa confirma upload no grupo correto com nomes reais antes do prazo conhecido.
  - [ ] Registar data, versão/hashes e confirmação sem credenciais; IA não automatiza login nem presume upload.
  - [ ] TASK-031 e este bolt só ficam DONE/complete após essa confirmação humana.


## 9. Estratégia de qualidade

Cobertura mínima é **todos os critérios aplicáveis e casos críticos**, não uma
percentagem de linhas/ramos. Maven/JUnit e verificação documental mantêm-se;
sem JaCoCo, linter dedicado ou CI novos (4A). failIfNoTests=true permanece no POM.
Documento/relatório usa inspeção de artefactos em vez de unitário artificial.

| Camada | Casos exigidos |
|---|---|
| Configuração | Defaults/overrides, tipos/papéis/relações, duplicadas, erros agregados e nenhum socket |
| Codec | Fixtures, leituras parciais/concatenadas, truncatura, limites/overflow e bytes inválidos |
| Transporte | Full-duplex, concorrência, peer lento, overflow localizado, flush/cancelamento/shutdown |
| Métricas/rotas | Relógio falso, EWMA, três timeouts, melhoria tardia, loop, alternativa, epoch/expiração |
| Árvores | Procura agregada, ACK tardio/prefixo/revisão, lease/cancelamento, recuperação TCP/histerese |
| Vídeo | Perfil real, pacing, perda/reordenação/duplicação, montagem limitada, decode e EDT |
| GUI/CORE | Processos/janela reais e três XML; headless/loopback não os substituem |
| Entrega | Matriz/links/DAG, PDF ≤12 páginas, ZIP limpo, nomes/hashes e confirmação de upload |

V-001–032 são oráculos dos pais. V-020-A/B/C, V-025-A/B, V-026-A/B e V-031-A/B
são provas parciais descritas nos IMP; todas são necessárias para fechar o V pai.
V-ADD verifica as 13 secções, IDs/aliases, drivers/alternativas, cobertura,
ligações, etapas e DAG. Os relatórios distinguem planeado, executado e aprovado.

```sh
# Raiz: validação de artefactos, sem testes Java
python3 scripts/validate-planning.py
# Dentro de Projeto/, durante Construction
mvn -B -ntp clean verify
```

O build Java não foi executado para escrever este ADD. Registar RUN-ID,
commit/JAR, versões, config/media/hashes, operador/seed, condições e dados brutos.
Medir FPS completos/apresentados, descartes por razão, RTT/idade, filas máximas,
bytes/datagramas, custos/motivo de troca e interrupção com relógio local.
Capturas usam (streamId,sessionId,frameSeq,fragmentIndex) por ligação lógica;
excluir warm-up/transição da prova de cópia única. Sem relógio comum, não alegar
atraso unidirecional a partir de mediaTimeUs.

UDP-only: apresentar perda/frames e parent observado. Reproduzir/documentar a
limitação pode passar o teste da limitação; a perda de serviço continua a ser um
resultado negativo da solução, não prova de recuperação automática.

DoD de IMP/bolt: output/critérios/testes, revisão e integração exigidos, estados
e evidência coerentes. Pai composto só fecha com todas as partes; fase só após
todos os pais e integração. GUI/CORE/revisão em falta continuam pendentes mesmo
com unitários verdes. TASK-031 e último bolt exigem confirmação humana do upload.

## 10. Riscos, pressupostos e dívida técnica

| ID | Risco/pressuposto | Mitigação/limite |
|---|---|---|
| R-01 | Vídeo pode parar indefinidamente com UDP falhado/TCP saudável | Aceite em 3B/ADR-025; ensaio separado e crítica explícita |
| R-02 | RTT não mede capacidade/perda UDP/atraso unidirecional | Medir frames/filas/banda/capturas e distinguir métricas |
| R-03 | Oscilação/ciclo/prefixo obsoleto | EWMA/histerese, paths, ACK/revisão/epoch e testes tardios |
| R-04 | Fonte única por conteúdo | UNAVAILABLE nessa origem, isolamento das outras; sem réplica presumida |
| R-05 | Media final/créditos por preparar/verificar | G-MEDIA em TASK-020 e G-MEDIA-DISTRIBUTION em TASK-030 |
| R-06 | Runtime CORE/GUI/IP/MTU não validados aqui | Preflight/mapa/capturas reais; não mascarar incompatibilidades |
| R-07 | Sem CI/linter/cobertura percentual novos | 4A; regressão/DoD e revisão por incremento |
| R-08 | Datas, PL/grupo/prazo desconhecidos | Gates corretos; não inventar nem bloquear trabalho independente |
| R-09 | Revisor humano da TASK-032 por designar | Designar pessoa distinta antes de DONE |
| A-01 | [PRESSUPOSTO] Laboratório controlado | Fonte docs/10; rede pública/hostil requer nova ADR de segurança |
| A-02 | [PRESSUPOSTO] Nomes novos de classes/chaves/interfaces/commits | Detalhamento mínimo do ADD para não adivinhar; não imposição do PDF |
| A-03 | [PRESSUPOSTO] Metas e tuning iniciais adequados | Medir/calibrar; alterações não mudam bytes ou hard caps |
| A-04 | [PRESSUPOSTO] Negociação de lease de 6.1 | Testar configurações diferentes; concedido positivo e renovado a tempo |

### Gates e momento de resolução

| Gate | Critério e momento |
|---|---|
| G-MEDIA | Conteúdos reais preparados/validados na parte A de TASK-020; leitor/emissão não fingem media disponível |
| G-MEDIA-DISTRIBUTION | Proveniência/condições da versão incluída, antes de fechar TASK-030 |
| G-GUI | Reprodução identificável numa janela real para os critérios visuais de TASK-023/024 |
| G-CORE | Runtime/IP/mapeamento e medições reais nas TASK-025–028 |
| G-ASSESSMENTS | Datas/conteúdo reais ou situação pendente explicitamente registada; não inventar informação docente |
| G-EXTRA-ADR | Satisfeito para IMP-034 por aprovação explícita de ADR-034/Design/29 caminhos/migração v2; IMP-035 mantém aprovação própria de admissão/reparação |
| G-DELIVERY | PL/grupo/prazo reais antes de nomes/entrega finais |
| G-SUBMISSION | Confirmação humana de upload para concluir TASK-031/último bolt |
| G-REVIEW-032 | Pessoa distinta designada e revisão/integração registadas antes do DONE de TASK-032 |

Um gate de evidência/fecho não impede por si só preparar trabalho independente
já autorizado. Não marcar a prova afetada como concluída enquanto faltar.

## 11. Regras para os agentes de implementação

1. Ler ADD/specs/IMP selecionado e estado real. Aplicar precedência da secção 2;
   bolts/standards são índices derivados, não decisões concorrentes.
2. Não contrariar ADR Aceite nem introduzir dependência/âmbito sem nova ADR.
   Uma propriedade não altera wire, política ou hard cap.
3. Decisão inviável: parar a parte afetada, recolher evidência/impacto, propor ADR
   de substituição e **aguardar aprovação**. Trabalho independente autorizado só
   avança se não contornar o gate.
4. Ambiguidade material: perguntar. Questões menores são [PRESSUPOSTO] justificado,
   nunca requisito ou sucesso inventado.
5. Um IMP S/M por vez, respeitando partes e revisão. Uma parte não fecha o pai.
   Não forçar ordem numérica de TASK/bolt nem reabrir fundações DONE.
6. Validar durante a construção, com limites/recursos libertados e evidência.
   Não apagar testes ou relaxar obrigações para obter verde.
7. Manter ADD/specs, índice, histórias/bolts, TASK e progresso coerentes. Timestamps
   e relatórios de execução só após execução; atualizar changelog.
8. Não contactar pessoas, criar/publicar commits, fazer deploy ou upload só por
   este plano. A submissão final é humana; não pedir credenciais.

## 12. Matriz de rastreabilidade

Critérios completos e aliases em specs.md. O JSON de rastreabilidade é um índice
derivado do ADD para verificação, não uma segunda arquitetura. Teste na matriz
é oráculo, não execução presumida.

| REQ/NFR/CON/INT | Alias | ADR | Componente | Tarefa IMP | Teste |
|---|---|---|---|---|---|

| REQ-001 | RF-001 | ADR-010, ADR-017, ADR-020 | app, client, config, overlay, protocol, routing, streaming, transport | IMP-001, IMP-005 | V-001, V-002, V-003, V-004, V-005, V-008, V-ADD |
| REQ-002 | RF-002 | ADR-013, ADR-019 | bootstrap, overlay, transport | IMP-003, IMP-004, IMP-005, IMP-012, IMP-013 | V-006, V-007, V-008, V-015, V-016 |
| REQ-003 | RF-003 | ADR-002, ADR-014, ADR-019 | client, overlay, streaming, transport | IMP-001, IMP-003, IMP-004, IMP-007 | V-001, V-002, V-003, V-004, V-005, V-006, V-007, V-010, V-ADD |
| REQ-004 | RF-004 | ADR-003, ADR-010, ADR-013, ADR-015, ADR-019 | bootstrap, config, overlay, transport | IMP-001, IMP-003, IMP-004 | V-001, V-002, V-003, V-004, V-005, V-006, V-007, V-ADD |
| REQ-005 | RF-005 | ADR-004, ADR-017, ADR-018 | app, config, monitoring, overlay, routing, streaming | IMP-008, IMP-009, IMP-011, IMP-012 | V-011, V-012, V-014, V-015 |
| REQ-006 | RF-006 | ADR-004 | monitoring, routing, streaming | IMP-008, IMP-009, IMP-013, IMP-026, IMP-027 | V-011, V-012, V-016, V-026, V-026-A, V-026-B |
| REQ-007 | RF-007 | ADR-005, ADR-036 | routing | IMP-011, IMP-012, IMP-020, IMP-023, IMP-028 | V-014, V-015, V-021, V-024, V-027 |
| REQ-008 | RF-008 | ADR-022, ADR-025 | app, experiments, monitoring, routing, streaming | IMP-007, IMP-029 | V-010, V-028 |
| REQ-009 | RF-009 | ADR-025 | experiments, monitoring, routing | IMP-009, IMP-012, IMP-013, IMP-014, IMP-026, IMP-027 | V-012, V-015, V-016, V-017, V-026, V-026-A, V-026-B |
| REQ-010 | RF-010 | ADR-005 | routing | IMP-010, IMP-016, IMP-020 | V-013, V-019, V-021 |
| REQ-011 | RF-011 | ADR-005 | routing | IMP-011, IMP-012, IMP-020, IMP-024, IMP-025, IMP-029 | V-014, V-015, V-021, V-025, V-025-A, V-025-B, V-028 |
| REQ-012 | RF-012 | ADR-010, ADR-018, ADR-036 | config, overlay, routing, streaming | IMP-001, IMP-009, IMP-017, IMP-018, IMP-019, IMP-023, IMP-028 | V-001, V-002, V-003, V-004, V-005, V-012, V-020, V-020-A, V-020-B, V-020-C, V-024, V-027, V-ADD |
| REQ-013 | RF-013 | ADR-010, ADR-018, ADR-036 | config, overlay, routing, streaming | IMP-001, IMP-017, IMP-018, IMP-019, IMP-023, IMP-028 | V-001, V-002, V-003, V-004, V-005, V-020, V-020-A, V-020-B, V-020-C, V-024, V-027, V-ADD |
| REQ-014 | RF-014 | ADR-004 | monitoring, routing, streaming | IMP-007, IMP-008, IMP-009, IMP-014, IMP-026, IMP-027 | V-010, V-011, V-012, V-017, V-026, V-026-A, V-026-B |
| REQ-015 | RF-015 | ADR-002, ADR-006, ADR-036 | client, server, streaming, transport | IMP-016, IMP-017, IMP-018, IMP-019, IMP-020, IMP-021, IMP-022, IMP-023 | V-019, V-020, V-020-A, V-020-B, V-020-C, V-021, V-022, V-023, V-024 |
| NFR-001 | RNF-001 | ADR-002, ADR-016 | app, client, config, monitoring, routing, streaming, transport | IMP-014, IMP-016, IMP-017, IMP-018, IMP-019, IMP-020, IMP-021, IMP-029 | V-017, V-019, V-020, V-020-A, V-020-B, V-020-C, V-021, V-022, V-028 |
| NFR-002 | RNF-002 | ADR-005 | routing | IMP-020, IMP-028, IMP-029 | V-021, V-027, V-028 |
| NFR-003 | RNF-003 | ADR-004, ADR-005, ADR-014, ADR-015, ADR-018, ADR-019, ADR-020, ADR-021 | app, bootstrap, client, config, monitoring, overlay, protocol, routing, server, streaming, transport | IMP-005, IMP-012, IMP-013, IMP-014, IMP-021, IMP-026, IMP-027 | V-008, V-015, V-016, V-017, V-022, V-026, V-026-A, V-026-B |
| NFR-004 | RNF-004 | ADR-001, ADR-007, ADR-011, ADR-017 | CORE, app, config, experiments, overlay, protocol, routing, streaming, transport | IMP-001, IMP-004, IMP-024, IMP-025 | V-001, V-002, V-003, V-004, V-005, V-007, V-025, V-025-A, V-025-B, V-ADD |
| NFR-005 | RNF-005 | ADR-008, ADR-009, ADR-012, ADR-022, ADR-024, ADR-026 | app, experiments, monitoring, overlay, planning, protocol, server, streaming, tests, transport | IMP-001, IMP-006, IMP-015, IMP-029, IMP-030, IMP-032, IMP-033 | V-001, V-002, V-003, V-004, V-005, V-009, V-018, V-028, V-029, V-031, V-031-A, V-031-B, V-ADD |
| CON-001 | RC-001 | ADR-008, ADR-011, ADR-021 | CORE, config, experiments, overlay, server, streaming, tests | IMP-024, IMP-025, IMP-026, IMP-027, IMP-028, IMP-029 | V-025, V-025-A, V-025-B, V-026, V-026-A, V-026-B, V-027, V-028 |
| CON-002 | RC-002 | ADR-023 | delivery, report, team | IMP-030 | V-029 |
| CON-003 | RC-003 | ADR-023 | delivery, report, team | IMP-030, IMP-031 | V-029, V-030 |
| CON-004 | RC-004 | ADR-023 | delivery, report, team | IMP-031 | V-030 |
| CON-005 | RC-005 | ADR-023 | delivery, report, team | IMP-031, IMP-032, IMP-033 | V-030, V-031, V-031-A, V-031-B |
| CON-006 | RC-006 | ADR-023 | delivery, report, team | IMP-032, IMP-033 | V-031, V-031-A, V-031-B |
| CON-007 | RC-007 | ADR-023 | delivery, report, team | IMP-006, IMP-015, IMP-032, IMP-033 | V-009, V-018, V-031, V-031-A, V-031-B |
| REQ-016 | RP-001 | ADR-004, ADR-036 | monitoring, routing, streaming | IMP-001, IMP-009, IMP-022, IMP-023 | V-001, V-002, V-003, V-004, V-005, V-012, V-023, V-024, V-ADD |
| REQ-017 | RP-002 | ADR-005 | routing | IMP-011, IMP-012 | V-014, V-015 |
| REQ-018 | RP-003 | ADR-006, ADR-009 | client, protocol, server, streaming, tests | IMP-016, IMP-017, IMP-018, IMP-019, IMP-021, IMP-022 | V-019, V-020, V-020-A, V-020-B, V-020-C, V-022, V-023 |
| REQ-019 | RP-004 | ADR-004 | monitoring, routing, streaming | IMP-010 | V-013 |
| REQ-020 | RP-005 | ADR-008, ADR-011 | CORE, experiments, tests | IMP-024, IMP-025, IMP-026, IMP-027, IMP-028 | V-025, V-025-A, V-025-B, V-026, V-026-A, V-026-B, V-027 |
| REQ-021 | RP-006 | ADR-001, ADR-007, ADR-008, ADR-009, ADR-010, ADR-012, ADR-014, ADR-015, ADR-016, ADR-017, ADR-020, ADR-021, ADR-026 | app, bootstrap, client, config, experiments, monitoring, overlay, planning, protocol, routing, server, streaming, tests, transport | IMP-001, IMP-004, IMP-007, IMP-008, IMP-011, IMP-016, IMP-020, IMP-021 | V-001, V-002, V-003, V-004, V-005, V-007, V-010, V-011, V-014, V-019, V-021, V-022, V-ADD |
| REQ-022 | RP-007 | ADR-023 | delivery, report, team | IMP-030 | V-029 |
| REQ-023 | RP-008 | ADR-022, ADR-023, ADR-036 | app, delivery, experiments, monitoring, report, streaming, team | IMP-005, IMP-010, IMP-023, IMP-024, IMP-025, IMP-029, IMP-031 | V-008, V-013, V-024, V-025, V-025-A, V-025-B, V-028, V-030 |
| REQ-024 | — | ADR-016 | app, config, monitoring, routing, streaming | IMP-002 | V-032 |
| CON-008 | — | ADR-025 | experiments, monitoring, routing | IMP-007, IMP-013, IMP-026, IMP-027, IMP-029 | V-010, V-016, V-026, V-026-A, V-026-B, V-028 |
| CON-009 | — | ADR-026 | planning, tests | IMP-001, IMP-002 | V-001, V-002, V-003, V-004, V-005, V-032, V-ADD |
| INT-001 | — | ADR-013, ADR-024, ADR-036 | bootstrap, overlay, planning | IMP-001, IMP-023, IMP-028, IMP-032, IMP-033 | V-001, V-002, V-003, V-004, V-005, V-024, V-027, V-031, V-031-A, V-031-B, V-ADD |
| INT-002 | — | ADR-016, ADR-024, ADR-036 | app, config, monitoring, planning, routing, streaming | IMP-001, IMP-002 | V-001, V-002, V-003, V-004, V-005, V-032, V-ADD |


**Cobertura documental:** 40/40 entradas com ADR/componente/tarefa/teste;
26/26 ADR com driver/alternativa/validação; 33/33 IMP com bolt/história.
**Por cobrir documentalmente: nenhuma entrada.** Implementação/provas continuam
pendentes nos gates: cobertura de plano não significa conformidade técnica.

| REQ-025 | Extra | ADR-033, ADR-034, ADR-035, ADR-037 | config, overlay, app, protocol, transport | IMP-034, IMP-035, IMP-036 | V-033, V-034, V-035 |

## 13. Questões em aberto e changelog

| Questão | Resolução ou gate |
|---|---|
| Q-01 specs.md ausente | Resolvida 1A: consolidado sem perder aliases/critérios |
| Q-02 parâmetros sem suporte no loader | Resolvida 2A: ADR-016, TASK-032 e contrato 6.3 |
| Q-03 falha exclusiva UDP | Resolvida 3B: limitação assumida, sem watchdog/rerouting novo |
| Q-04 ferramentas/cobertura extra | Resolvida 4A: sem CI/linter ou percentagem global novos |
| CP-01 identidade no bootstrap | Aprovada: manter nodeId e REGISTER/REGISTER_OK; IP não substitui identidade nem consulta |
| CP-02 falha e regresso de nó | Aprovada: nós já configurados, incluindo entrada tardia; TASK-007/016, sem admissão de IDs desconhecidos |
| CP-03 novas arestas e extras | Aprovada: recuperar alternativas configuradas; novas vizinhanças fora do grafo adiadas como extra |
| Fecho de Inception e extras posteriores | Aprovado pelo utilizador: fechar o âmbito atual e retomar Inception para criar bolts quando os extras forem pedidos |
| Media/licença da versão final | Gates de TASK-020/030 |
| GUI/CORE reais | Gates de execução, sem sucesso presumido |
| Revisor de TASK-032 | Pessoa distinta a designar antes do DONE |
| Datas docentes, PL/grupo/prazo e upload | Equipa nos gates de avaliação/entrega/submissão |
| Q-C-34 — fronteira de ativação/cancelamento com IMP-012 | Aprovada pelo utilizador em 2026-11-17T17:02:14Z: invalidação lógica e validade mínima em IMP-011; renovação/poda completas em IMP-012 |
| Q-C-35 — seleção e prefixo confirmado divergentes | Aprovada pelo utilizador em 2026-11-17T17:02:14Z: adesão exige prefixos selecionado e confirmado compatíveis; PATH_CHANGED sem trocar parent ou remover ramo saudável |
| Q-C-36 — sincronização do teste histórico NeighborDown, exceção de âmbito | Autorizada pelo utilizador e aplicada exclusivamente como apresentada; `until` aguarda snapshot e evento da Session esperada, conservando asserções/prazos/restantes testes. Resultados novos preservados separadamente; Implement continua por aceitar |
| Q-C-37 — D11a, negociação HELLO e continuação de escrita | Autorizada e aplicada exclusivamente como apresentada em NeighborManager.java + NeighborManagerTest.java, dois caminhos adicionais. Verificação incremental e caso sem resposta exigidos; Implement por aceitar. Sequência histórica exata não reconstruída |
| Q-C-43 — IMP-013, intenção e interesse de filho | Aprovada pelo utilizador em 2026-11-20T11:07:54Z: intenção local persiste; interesse remoto limitado à Session/época/prazo; novo path exige renegociação sem grant implícito |
| Q-C-44 — IMP-013, ronda finita e rearme | Model aprovado em 2026-11-20T11:07:54Z. Clarificação explícita: RESOURCE_LIMIT temporário permite crédito de ANN validado posterior à falha e acima do watermark, mesmo Session/época/path, respeitando capacidade/T/A/cadência. Callback sozinho e duplicados não rearmam; R13 acrescentado, Design por aprovar |

| Data | Alteração | Motivo |
|---|---|---|
| 2026-11-17T17:50:02Z | Aprovar revisão ADR de IMP-011; autorizar apenas Implement nos quatro caminhos | Sem Test/fecho/commits/push/outro IMP; investigação de NeighborDown antes da aceitação e apresentação prévia de correções fora do âmbito |
| 2026-11-17T18:36:18Z | Registar Implement incremental1324/0/0/0 e investigação/Q-C-36 proposta | Código nos quatro caminhos; negativos preservados, correção de teste fora do âmbito ainda não aplicada; fecho e V-014 integral pendentes |
| 2026-11-17T17:30:07Z | Aprovar Design completo de IMP-011 e iniciar apenas revisão ADR | Instrução explícita: conferir APIs/projeções/lifecycle nos quatro caminhos; NeighborDown pendente e negativos preservados; sem Java/Implement/commits/push |
| 2026-11-17T17:02:14Z | Model de IMP-011 e Q-C-34/35 aprovados; apenas Design autorizado | Instrução explícita; preservar logs de NeighborDown, manter investigação pendente e M01–M14 por executar; sem gates externos novos |
| 2026-11-17T15:35:13Z | Iniciar Model de IMP-011/007-arvores; registar Q-C-34/35 como propostas | Seleção explícita do utilizador; sem decisão nova aceite, alteração wire ou implementação |
| 2026-11-02T15:45:31Z | Criar specs/ADD 1.0.0, 40 entradas e 26 ADR | Pedido de documento mestre e respostas 1A/2A/3B/4A |
| 2026-11-02T15:45:31Z | ADR-003 Substituída por ADR-013; preservar IDs | Histórico sem dois contratos bootstrap |
| 2026-11-02T15:45:31Z | Acrescentar TASK-032 e parametrização validada | Lacuna aprovada em 2A |
| 2026-11-02T15:45:31Z | Limitação UDP/qualidade existente explícitas | Evitar promessas ou ferramentas não escolhidas |
| 2026-11-02T15:45:31Z | Reformular 18 bolts/acrescentar 15 | Um IMP S/M por bolt e gates por parte |
| 2026-11-03T14:50:15Z | ADD 1.0.1: esclarecer CP-01–03 em ADR-013/019 e âmbito | Utilizador aprovou manter nodeId, regresso configurado e adiar novas vizinhanças; sem novos requisitos/ADR/bolts |
| 2026-11-03T20:54:11Z | ADD 1.0.2: fecho aprovado de Inception e retoma futura para extras | Instrução explícita do utilizador; manter 33 bolts e planear os extras quando forem pedidos |

As escolhas 1A/2A/3B/4A e CP-01/02/03 estão aprovadas. O utilizador aprovou
também o fecho de Inception e dos artefactos revistos do âmbito atual em
2026-11-03T20:54:11Z. Os apontamentos e a justificação das CP estão no
[relatório do checkpoint](docs/checkpoint_REPORT.md); o
[registo de fecho](memory-bank/intents/001-ott-streaming/inception-log.md)
preserva a autorização e o resumo dos sete units/33 bolts. Não há escolha
pendente que impeça o fecho desta base. Os extras aguardam pedidos concretos
e planeamento posterior, sem apagar a base aprovada. Não se presume aprovação
de código, medição de metas, execução de bolt ou submissão; gates de execução
permanecem nas tarefas responsáveis. Alterar âmbito, hard caps ou contrato
aplica a secção 11, considerando a autorização futura que o utilizador fornecer.

### Retoma de Inception — EXTRA-01

Registo de 2026-11-11T12:11:34Z. O utilizador pediu o extra antes de 005-rotas.
Confirmou catálogo inicial de candidatos e implementação imediata da overlay,
com validação do vídeo após routing/streaming. Os 33 bolts anteriores mantêm
os IDs. Novo bolt 034-overlay-extra / IMP-034 / TASK-033, V-033. A seleção,
admissão e concorrência detalhadas ficam para revisão do Model e ADR-033.

### EXTRA-01 — Mudança para descoberta entre vizinhos

Registo de 2026-11-11T12:26:03Z. Por instrução do utilizador, a opção anterior de catálogo
global inicial foi substituída por anúncios dos vizinhos diretos e cache
limitada aprendida durante a execução. IMP-034 trata aprendizagem e protocolo,
IMP-035 trata reparação. Ordem 004-overlay → 034-overlay-extra →
035-overlay-extra → 005-rotas. Os IDs existentes são preservados.
A extensão binária e as regras de negociação/admissão aguardam Design/ADR.

### EXTRA-01 — Model aprovado, Design proposto

Registo de 2026-11-11T12:49:29Z: aprovação explícita de Model do IMP-034 e autorização apenas
para Design. OTD1 isolado e as políticas concretas foram propostos em ADR-033,
secção 6.4 e Q-C-17. ADR-019/CP-02/03 conservam o comportamento base. Nenhum
Java foi alterado e V-033/V-034 permanecem por executar. Parar para revisão
antes da etapa ADR e sem iniciar Implement/Test.

### EXTRA-01 — Design aprovado, revisão ADR preparada

Registo de 2026-11-11T13:44:19Z. O utilizador aprovou explicitamente Design e Q-C-17 do
IMP-034, autorizando apenas ADR. A [revisão](memory-bank/bolts/034-overlay-extra/adr-review.md)
confere isolamento OTD1, confiança limitada, retenção e recursos partilhados.
ADR-033 explicita a única chave adicional face a ADR-010/016; as decisões
aceites e o âmbito dos IMP-034/035 mantêm-se. ADR-033 continua Proposta,
G-EXTRA-ADR e contratos afetados pendentes de aprovação. Sem Implement/Test.

### EXTRA-01 — revisão de transporte pedida pelo utilizador

Registo de 2026-11-11T14:26:58Z. OTD1 separado interrompido; trabalho/evidência preservados.
ADR-034 propõe substituição parcial do transporte da ADR-033, mantendo políticas
de aprendizagem. Design/contratos e âmbito IMP-034 revistos, G-EXTRA-ADR reaberto.
Sem continuação Java até aprovação e sem início de outro IMP.

### EXTRA-01 — capacidade requerida em vez de fallback

Registo de 2026-11-11T15:15:24Z. Decisão explícita: normal todos os overlay com extra ativo,
Q>=2 antes de I/O, negociação requerida; sem modo base automático. Base/APIs
antigos Q=1 preservados. Design/ADR-034/REQ-025/oráculos atualizados para revisão;
conteúdo recuperável e margem mantidos. Implement não continuado.

### EXTRA-01 — alteração de requisito sem modo opcional

Registo de 2026-11-11T15:35:59Z. Confirmação do utilizador: todos os nós overlay exigem a
capacidade, sem ativação opcional, defaults desligados ou ACTIVE_BASE. Configuração,
Design/ADR-034/REQ-025/oráculos revistos; plano de migração de testes justifica
as expectativas alteradas e conserva bytes v1/UDP/invariantes. Fonte/evidências
preservadas, sem código ou outro IMP antes de aprovação.

### Fecho IMP-034 e limpeza Q-C-19 — 2026-11-11T19:45:51Z

Test aceite após manual humano Luis (53 checks/saída 0), revisão técnica final do agente validador concluída e versão f650be02f2af10b95328f5b50c3d6941e2e75c15 integrada em main local antes do fecho. TASK-033/bolt/história DONE/complete; unidade e extensão EXTRA-01 permanecem em curso para IMP-035, ainda planned. A instrução explícita Q-C-19 dispensa os arquivos TCP v1; conserva testes negativos de versão e UDP OTT1. Sem push.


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

Registo de retoma IMP-011 em 2026-11-17T18:56:41Z: Q-C-36 explicitamente autorizada pelo
utilizador, aplicada exclusivamente como apresentada em OverlayNodeMonitoringTest.java.
[Resultados novos](experiments/construction/007-arvores/q-c-36/README.md): focado
NeighborDown 1/0/0/0, duas regressões 1324/1/0/0 (D11a), isolado D11a 1/0/0/0.
Asserções/prazos/restantes testes e negativos/diagnóstico preservados. Nenhuma
aprovação de Implement/Test, fecho, commits, push ou outro IMP; sem gate externo novo.

Retoma IMP-011 em 2026-11-17T21:49:25Z: utilizador autorizou Q-C-37 exclusivamente em
NeighborManager.java e NeighborManagerTest.java; dois caminhos adicionais,
sete no total. Patch exato aplicado, testes/asserções/prazos/evidências anteriores
preservados. [Resultados novos](experiments/construction/007-arvores/q-c-37/README.md):
D11b1/0/0/0, D11a1/0/0/0, handshake/lifecycle202/0/0/0, regressão1325/0/0/0;
Closed/prazo existente e libertação física verificados. Implement para revisão,
sem aprovação, Test, fecho, commits, push, outro IMP ou gates externos novos.

Registo 2026-11-20T11:02:06Z:008-arvores/IMP-013 selecionado explicitamente apenas em
Model, dependências concluídas. Modelo e Q-C-43/44 propostos para revisão,
18 grupos V-016 planeados. Sem fontes lidas/analisadas/alteradas, Maven,
Design/ADR/Implement/Test, commits, push, outro IMP, ADR nova ou gate externo.


Registo 2026-11-20T11:07:54Z: Model do IMP-013 e Q-C-43/44 aprovados; apenas Design
autorizado. Concretizar rearme/rondas/filhos automáticos sem estender prazos antigos,
sem ampliar os três caminhos, Implement, commits ou push. V-016/R01–R18 não
executados; fecho mantém testes/JDK21/manual/Fillmore/integração e nenhum gate externo novo.

Registo 2026-11-20T11:21:05Z: Design do IMP-013 preparado para revisão, mantendo os três
caminhos e decisões de Model aprovadas. Novidade/rearme, rondas e filhos sem
intervenção humana concretizados; nenhum prazo antigo estendido por espera.
V-016/R01–R18 por executar, sem fontes lidas/alteradas, ADR/Implement/Test,
Maven, commits/push/outro IMP ou gate externo adicional.


Registo 2026-11-20T11:34:53Z: utilizador clarifica exclusivamente Q-C-44/RESOURCE_LIMIT
transitório. ANN validado de geração posterior à falha permite reavaliar admissão
com Session/época/path iguais, sujeito a capacidade/watermark/T/A/cadência;
libertar callback sozinho e duplicados não rearmam. R13 concretiza o percurso
saturação→UNAVAILABLE→capacidade livre sem retry→ANN novo→recuperação limitada.
Design reapresentado, não aprovado; sem ADR/Implement/Java, commits/push ou gates
novos. V-016, regressão JDK21, manual humano, Fillmore e integração obrigatórios.
