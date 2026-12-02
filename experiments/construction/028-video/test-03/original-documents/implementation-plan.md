---
stage: plan
bolt: "028-video"
status: complete
accepted_at: "2026-12-02T15:01:49Z"
created: "2026-12-02T14:39:29Z"
---

**Aprovado pelo utilizador em 2026-12-02T15:01:49Z. Texto da proposta histórica preservado abaixo; apenas Implement autorizado nos oito caminhos, após incorporação no ADD. LOCAL-01/TASK-020 permanecem abertas.**

# IMP-023 — integração das duas origens e quatro streams: Plan para revisão

A seleção1 autoriza apenas Plan. Tipo simple-construction-bolt: Plan→Implement→Test,
com aprovação entre etapas. Nenhum Java/POM foi alterado; nenhum Maven, teste,
processo OTT ou janela foi executado nesta etapa. V-024/I01–I24 e G-GUI estão
por executar. Q-C-57/58 e a proposta ADR-036 abaixo **não estão aprovadas**.

## Objetivo e entregáveis

Compor o controlo TCP v2, procura/ativação/leases, fontes MJPEG com pacing,
forwarding UDP OTT1, montagem e presenter/Swing já entregues. Duas origens
reais, duas streams por origem, relays e clientes em localhost, cada um com
portas explícitas/distintas. Catálogo de quatro UUID, Play/Stop/fecho com efeito
na procura real, confirmação do caminho antes dos dados, partilha e isolamento.

Não reproduzir novamente a biblioteca por portas fictícias do IMP-022 como se
fosse integração. A prova de V-024 deve atravessar as composições de produção,
TCP/UDP e ficheiros reais; o ensaio gráfico identifica os quatro conteúdos.
CORE/medição experimental/artigo são fases seguintes, sem alegar execução.

## Dependências conferidas e impedimentos

009-arvores/IMP-015,013-video/IMP-022 e026-video/IMP-019 estão complete. Os
componentes012-video/IMP-020 e027-video/IMP-021 também estão entregues. Inception
complete, unidade005/PHASE-05 in-progress. Baseline: HEAD0102115, regressão
aceite JDK21 1686/0/0/0,29XML; é evidência anterior, não execução nova de Plan.

[Inspeção das APIs reais](../../../experiments/construction/028-video/plan-01/api-inspection.json), com hashes/linhas/excertos:

1. App já prepara fontes, liga procura no owner, pacer, forwarder e UDP. Porém,
   play responde NOT_IMPLEMENTED e a entrega local devolve false.
2. OverlayNode só expõe snapshots/trace e binding de fontes. Não expõe uma
   ligação de consumidor local, com admissão/retirada e publicação de contexto.
3. RoutingService tem requestSubscription/retrySubscription; SubscriptionTicket
   tem operationId/result/cancel. Cancel marca flag e acorda o owner; a remoção
   ocorre depois no sweep. Cancel retornado não prova retirada, nem SUCCESS
   deve ser confundido com admissão inicial antes do ACK de ativação.
4. Snapshot publica catálogo, seleção, forwarding e recuperação, mas não possui
   notificações de consumidor. Observer de eventos/switch não é um observador
   de todas as publicações. LocalSourceListener é para fontes locais, não uma
   ponte de cliente que se possa presumir existente.
5. LocalDeliveryPort recebe só UUID/bytes. A confirmação validada pelo forwarder
   não acompanha a entrega. Acrescentar um contexto por consulta posterior
   pode atribuir a um datagrama antigo a revisão de um caminho novo.
6. FrameAssembler é autónomo, exige contexto e advanceTime/nextDeadline. Não
   existe tick composto; callbacks UDP e de controlo não podem mutá-lo em paralelo.
7. StreamingClient exige Reply ADMITTED/RELEASED efetiva e Context opaco, revisão
   monotónica e geração/token. VideoPlayer cria o presenter no EDT; não liga App.

### Pendência herdada — IMP-023-LOCAL-01 / TASK-020

Embora os bolts dependentes estejam complete, TASK-020 permanece IN PROGRESS.
O fecho de026 aceita Test/parteC, mas declara que não confirma manual humano,
revisão Denji ou fecho do pai. O commit9cabc12 já é ancestral da main local;
a integração de versão não confirma os outros requisitos do pai. [Inspeção](../../../experiments/construction/028-video/plan-01/dependency-parent-inspection.json).
Não reabrir026, marcar TASK-020 DONE, inferir dispensa ou inventar execução.
Plan pode preparar a composição independentemente; antes de alegar dependência
pai satisfeita/aceitação integrada, reconciliar o estado com evidência ou decisão
expressa do utilizador. É pendência de obrigações existentes, não gate externo
novo. A seleção1 não autorizou fechar ou alterar esse pai.

## Q-C-57 — proposta de âmbito antes de código

O ADD atual permite três entradas: OttApplication.java, integração/ e recursos
de teste/. Não permite as pontes externas necessárias. [Lista exata proposta](../../../experiments/construction/028-video/plan-01/scope-proposal.json)
e [diff proposto, não aplicado](../../../experiments/construction/028-video/plan-01/scope-proposal.patch).

**A — manter os três caminhos:** não satisfaz V-024 integrado com os contratos
atuais. Não trocar o objetivo por outra prova com controlo fictício, polling,
reflexão ou owner paralelo. Implement ficaria sem autorização para as pontes.

**B — recomendada, oito caminhos:** cinco ficheiros de produção, um teste
específico e dois diretórios de testes/recursos; uma única tarefa de integração.

- `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java`: composição, comandos, UI e fecho global.
- `Projeto/src/main/java/pt/uminho/esr/ott/app/ClientRuntime.java` (novo): adaptador com visibilidade de pacote, coordenação/assembler/portas limitadas.
- `Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayNode.java`: binding do consumidor ao owner real, mantido com o nó.
- `Projeto/src/main/java/pt/uminho/esr/ott/routing/RoutingService.java`: admissão/retirada observáveis, notificações e contexto emitido pelo owner.
- `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java`: entrega local com a autorização que validou o datagrama; API anterior preservada.
- `Projeto/src/test/java/pt/uminho/esr/ott/app/ClientRuntimeTest.java` (novo): oráculos determinísticos de composição, concorrência, recursos e CLI.
- `Projeto/src/test/java/pt/uminho/esr/ott/integration/`: testes reais TCP/UDP/processos, compatibilidade e quatro streams.
- `Projeto/src/test/resources/`: perfis/topologias e fixtures independentes; não alterar fixtures históricas para obter verde.

A classe auxiliar separada segue [CODESTYLE.md](../../../docs/style/CODESTYLE.md),
em vez de alojar um adaptador grande como classe interna da App. Ler esse
estilo antes de qualquer Java. Nenhum novo ficheiro de produção fora da lista.
StreamingClient/VideoPlayer/FrameAssembler/StreamingServer/UdpTransport/config/
protocolo/POM permanecem fora da proposta. Se um contrato obrigar a tocá-los,
apresentar reprodução/necessidade e âmbito adicional antes de alterar.

A [proposta ADR-036](adr-proposal.md) documenta as novas pontes, alternativas,
compatibilidade e drivers. Não foi incorporada como ADR aceite no ADD ou no
índice. Após aprovação, atualizar primeiro ADD/contratos/índices derivados com
o âmbito/decisão aprovados, antes de Java; não enfraquecer V-ADD para o acomodar.

## Q-C-58 — contratos novos propostos, não APIs existentes

### Controlo e contexto confiado

- **RoutingService.LocalClientAccess/LocalClientListener** (nomes propostos):
  binding único, registado no owner real. Comandos tipados por operação,
  stream/token/geração, sem importar classes Swing/presenter para routing.
  Listener interno apenas publica dados imutáveis em slots reservados e sinaliza
  o coordenador; não executa callbacks do utilizador, EDT, leitura ou I/O no owner.
- **Admissão:** ADMITTED só depois de a intenção estar efetivamente em tree.locals
  e nos índices do owner, dentro das quotas existentes. Não espera o ACK upstream;
  enquanto não houver confirmação válida, não há autorização de dados/contexto.
  Pedido duplicado do mesmo token não cria outra intenção/ronda. Intenção admitida
  sobrevive a UNAVAILABLE; não emitir retrySubscription espontâneo nem duplicar T/A.
- **Retirada:** novo comando owner remove exatamente stream/token/geração dos
  índices/ordens/procura local, publica forwarding sem esse token e só então
  disponibiliza o recibo RELEASED. Preserva outros consumidores e ramos; não
  exige árvore global vazia nem espera PRUNE remoto para confirmar remoção local.
  cancel() anterior continua void, com semântica anterior; não vira ACK por inferência.
- **Operações:** um comando/recibo pendente, UUID correlacionado e entrega única.
  Refused/Closed/owner rejeitado não são RELEASED. Reserva física persiste até
  conclusão/limpeza real; timeout lógico não permite admitir B antes de retirar A.
  Fecho do owner só permite controlStopped após remover efetivamente as intenções.
- **Publicação:** ClientProjection com revisão monotónica e estados da intenção,
  catálogo e autorização do consumidor; notificações após a publicação atómica.
  Catálogo/revisão independente de capturedAtNanos; timestamps não são contadores.
  Último snapshot pode ser coalescido, recibos e prova terminal não podem perder-se.
- **ClientGrant opaco e imutável:** emitido apenas pelo owner para uma intenção
  admitida cuja confirmação contém o token e lease válida. Identifica stream,
  época, token/geração e linhagem. Sem grant durante ativação/recuperação sem ACK.
  Revogar em perda de confirmação/Session/época/caminho/retirada; recuperação
  emite geração nova. Renovação compatível conserva o contexto e atualiza o
  prazo na confirmação publicada, sem reiniciar watermark da mesma época.
- **Snapshot:** proposta de campo imutável de grants locais na mesma publicação
  que forwarding. Preservar todos os construtores anteriores de4/5/6 argumentos,
  atribuindo coleção vazia ao campo novo; Route/catálogo continuam seleção.
  Não alterar records/wire TCP/UDP ou obter grant de campos recebidos na rede.
- **OverlayNode.LocalClientBinding** (nome proposto): factory aditiva mantém
  construtores/factories anteriores e binding das fontes. Empresta o owner ao
  adaptador, nunca transfere ownership nem cria outro owner de routing.

### Entrega de dados e montagem

Propor factory nomeada aditiva do forwarder para **TrustedLocalDeliveryPort**,
sem ambiguidade com lambdas/construtores anteriores. O payload imutável leva
bytes limitados/copiados, confirmação e ClientGrant da mesma Snapshot usada
para validar o remetente/época/lease/token. A API UUID+bytes anterior permanece
compatível para os consumidores existentes; não será usada na composição nova.

ClientRuntime compara o grant capturado com o grant atual, token/geração,
Session/linhagem, lease visível e estado da seleção **antes de reservar/copiar,
antes de montar e antes de oferecer o Frame**. Um callback velho não adquire o
grant novo por consultar apenas UUID/época iguais. Após enfileirar, repetir a
validação; contexto revogado/Stop/fecho descarta trabalho pendente e imagem.
Só FrameAssembler produz o Frame opaco por fragmentos reais; não fabricar Frame
com reflexão/Unsafe, nem substituir UDP por oferta direta de JPEG no V-024.

Um assembler por seleção ativa e processo cliente, acesso serializado pelo
coordenador. installContext/revoke e StreamingClient.confirm/revoke são ligados
à autorização do owner, com revisão monotónica própria da ligação (não copiar
cegamente revision da Route, que pertence a outro domínio). Mesma época conserva
watermark/horizonte512; época substituta pode reiniciar sequência. Não ordenar
UUIDs. Esgotamento em Long.MAX_VALUE falha explicitamente sem wrap ou identidade
reutilizada. Cópias e memória verificadas antes de reservar.

### Ownership, limites, tempo e fairness

- Um coordenador de integração por CLIENT, fora do EDT/owner/receiver UDP. O
  warmup de endpoints já tem uma thread por VideoRuntime: propor o coordenador
  substituir esse worker no CLIENT, preservando DNS/Q-C-52/cooldown; não acumular
  dois loops independentes. SERVER/RELAY mantêm o lifecycle atual do vídeo.
- Slots: uma projeção coalescida, um comando, um recibo e uma prova terminal;
  fila de datagramas local limitada por video.egress.capacity (1–256), com
  até1200bytes por item e um item em processamento. Fila cheia recusa sem bloquear
  o sender/receiver; sinalização coalescida, sem futures/tasks ilimitados.
- Um assembler, video.reassembly.max.frames≤8, deadline configurado (default250ms),
  frame≤2097152bytes/1847 fragmentos; terminal512. Payload retido≤8×2MiB, mais
  fila≤256×1200bytes e cópias em processamento. Não é limite da heap total.
  Preservar slots/worker/decode/raster de IMP-022, sem libertar capacidade física
  por cancelamento/timeout. Não criar um worker por stream/seleção.
- Fairness por volta: terminal/recibos/comando, última projeção e prazos, até16
  datagramas, depois reavaliar controlo/prazos. Flood UDP não pode impedir Stop
  ou lease expiry. Sem polling de RoutingService/tickets para descobrir mudanças.
- Usar relógio monotónico; próximo despertar=min(nextDeadline do assembler,
  validade restante do grant e prazo DNS já existente). advanceTime mesmo sem
  datagramas, acordar na troca de contexto e recalcular depois de cada operação.
  Uma espera/prazo por coordenador, sem alarme por fragmento. Expiração/control
  revogation não espera pelo próximo datagrama. Aritmética por duração/elapsed,
  sem somas saturadas a fingir prazo válido em fronteiras MAX.
- A leitura de snapshots já existente no warmup DNS não é mecanismo de notificação
  de catálogo/intenção; não usá-la para preencher APIs ausentes. Não mudar a
  política de recuperação: falha exclusiva UDP com TCP ativo é limitação ADR-025.

### App, CLI, GUI e shutdown

Proposta: um único StreamingClient por CLIENT, partilhado por CLI/GUI, uma
intenção admitida de cada vez. Play UUID válido usa o catálogo real; Stop pede
retirada real; quit/X inicia fecho do cliente. Parser/portas de configuração,
BOOTSTRAP/SERVER/RELAY e comandos de diagnóstico anteriores preservados.

No CLIENT, criar VideoPlayer no EDT quando existe display. Em modo headless,
criar o presenter/decoder real com vista sem janela, identificar HEADLESS_NO_GUI
na saída e nunca satisfazer G-GUI. Não usar UNWIRED como adaptador de produção;
se binding faltar/rejeitar, recusar explicitamente. CLI Play e botão Play usam
a mesma seleção; CLI Stop e botão Stop a mesma retirada. Não acrescentar flags
ou propriedades. Um erro ao abrir a janela com display declarado é falha
explicada, não fallback silencioso nem sucesso fictício.

Fecho com **um orçamento global**, contado desde a primeira solicitação, sem
recomeçar timeout por recurso: impedir novas operações/ofertas, revogar contexto,
retirar intenção no owner real, sinalizar paragem de client/assembler/coordenador/
UDP/forwarder/fontes/overlay e só depois aguardar fora do EDT/owner. Manter o
owner vivo até cumprir retirada ou produzir prova real da sua limpeza terminal.
Deadline esgotado não prova terminação; relatar quais recursos não terminaram.
Preservar erro primário e tornar cleanup secundário verificável, sem autosupressão;
RuntimeException/Error não desaparecem como descarte normal. Se a futura ponte
não conseguir esta prova dentro dos caminhos propostos, parar e apresentar o
impedimento antes de alargar código. Não chamar controlStopped fictício.

## Incrementos de Implement propostos

1. Pontes owner/projeção/retirada e compatibilidade, com relógio/owner controlados.
2. Grant e entrega local imutável no forwarder; corridas de mudança de linhagem.
3. ClientRuntime: filas, assembler, tick inativo, presenter, limites/falhas/fecho.
4. Composição App e CLI/GUI, preservando diagnóstico, DNS e fontes já integrados.
5. Integração real por sockets/JVMs e conteúdo; repetir regressão JDK21 pertinente.
6. Em Test, fixar JAR/fontes por SHA, consolidar V-024 e repetir manual gráfico
   humano antes de pedir aprovação Test. Sem antecipar essa etapa em Implement.

## Plano de validação V-024 — I01–I24 (NÃO EXECUTADO)

| Caso | Oráculo proposto |
| --- | --- |
| I01 | Binding usa o owner real; sem execução de negócio/EDT/I/O no callback |
| I02 | ADMITTED só após intenção efetiva, antes do ACK não autoriza dados |
| I03 | RELEASED só após remoção/publicação; cancel retornado não satisfaz retirada |
| I04 | Idempotência, geração/token/operação antiga e recibos correlacionados |
| I05 | Construtores/factories e Snapshot4/5/6 anteriores compilam e conservam semântica |
| I06 | Publicação atómica grant/forwarding; callback antigo não ganha contexto novo |
| I07 | TTL/lease sem novos datagramas revoga disponibilidade e expira READY/incompletos |
| I08 | Troca de Session/caminho/época, mesma época conserva watermark, MAX não dá wrap |
| I09 | Pacote malformado cru passa codec real; remetente/época não autorizados recusados |
| I10 | Fragmentos UDP reais reordenados/duplicados/perdidos, reconstrução e bytes/conteúdo |
| I11 | Fila cheia, mailboxes coalescidas e recusa do sink preservam quotas/capacidade |
| I12 | Fairness sob flood: Stop, recibo e próximo prazo não ficam bloqueados |
| I13 | CLI Play/Stop e GUI usam uma intenção; headless explícito não é G-GUI |
| I14 | Arranque parcial/binding recusado/owner rejeitado não devolvem sucesso fictício |
| I15 | Erro primário/secundário, cleanup RuntimeException/Error e recursos físicos |
| I16 | SERVER/RELAY/BOOTSTRAP, DNS/Q-C-52, fontes e diagnósticos anteriores preservados |
| I17 | Duas origens e catálogo4 UUID por TCP real, sem snapshots de routing fabricados |
| I18 | Dois clientes mesma stream: procura agregada e uma cópia por aresta/seq/fragmento |
| I19 | Stop de um consumidor mantém o outro; último Stop poda e desliga emissão |
| I20 | Quatro streams em simultâneo, UUID/época/conteúdo/session sem cruzamento |
| I21 | Falha real de upstream e recuperação: nova confirmação/contexto antes dos dados |
| I22 | EXTRA-01: morte sequencial R1/R2, S–C formada; ligar percurso/ACK/vídeo observado |
| I23 | G-GUI humano: amostra identificável dos quatro UUID por integração TCP/UDP real |
| I24 | quit/X/shutdown parcial, orçamento global e prova de terminação de threads/sockets/fontes |

I01–I16 com relógio/owner/portas controlados distinguem-se de I17–I24 integrados.
Fixtures pequenas independentes podem suportar testes automáticos; não provam
conteúdo dos quatro binários completos. Negativos são resultados guardados,
não tentativas descartadas. Sem relaxar asserções/prazos históricos ou repetir
até verde. Se falhar uma fundação fora da lista, apresentar reprodução/patch.

Bancadas previstas: localhost6 JVMs (bootstrap,S1,S2,R,C1,C2) para catálogo,
quatro seleções e partilha;8 JVMs com C1–C4 para quatro UUID simultâneos;7 JVMs
(bootstrap,S1,S2,R1,R2,C1,C2) para falha/EXTRA-01. Configurações geradas a partir
de perfis válidos, portas distintas, processos/cleanup identificados. Capturar
contadores por stream e datagramas reais; contador de envio agregado não prova
uma cópia por aresta. Nenhuma fixture direta da tabela ativa conta como controlo
integrado. Não confundir localhost com execução CORE.

Os quatro conteúdos completos A/B/C/D devem coincidir com os hashes aprovados
no [manifesto fixado de IMP-022](../../../experiments/construction/013-video/test-01/fixed-artifact.json).
Registar hashes/UUID/origem/época, conteúdo recebido e recursos; comparação
integral histórica500/5965/8880/7342 não substitui a receção/reprodução integrada.
LFS/fixtures ou ficheiro indisponível mantêm a prova respetiva pendente.

## Critérios, riscos e checkpoints

- [ ] Quatro fluxos utilizáveis através da composição real, catálogo e conteúdo identificados.
- [ ] Partilha/isolamento e retirada sem afetar consumidores restantes demonstrados.
- [ ] Expiração sem datagramas, troca de contexto e recursos físicos comprovados.
- [ ] V-024/I01–I24 consolidado e G-GUI pessoal aprovado antes de aprovação Test.
- [ ] Regressão JDK21, manual humano aplicável, revisão final Waheed e integração para DONE.

Riscos: snapshot sem lineage, ACK de cancel fictício, recibo perdido na coalescência,
paragem do owner cedo, starvation por UDP, timer ausente, GUI a alegar FPS/pinturas
pelo contador presented. Mitigações nos contratos e oráculos acima;16MiB limita
raster, não a memória total do decoder/JVM. Preservar os negativos de IMP-022,
a confirmação pessoal posterior separada, remoções da demo e **R17 inicial sem
causa estabelecida**; métricas controladas/regressão verde não explicam R17.

Plan aguarda aprovação explícita de Q-C-57 alternativa B/ADR proposta e Q-C-58.
Não há novo gate externo. status=in-progress, current_stage=plan,
stages_completed=[], completed=null; história006 planned, TASK-024 IN PROGRESS.
Sem Implement, Test, fecho, alterações Java/POM, commits, push ou outro IMP.

## Q-C-60 aprovada — revisão antes de código (2026-12-02T21:46:30Z)

Q-C-60 aceita: CatalogPolicy.REQUIRE_CATALOG conserva construtores/factories e testes legados. O modo integrado explícito TRUST_CONFIRMED_CONTEXT mantém reprodução já admitida/confirmada apenas com ClientGrant atual,confirmação,Session/época/path e lease válidos. Catálogo continua obrigatório para novas seleções;perda de catálogo isolada não revoga autoridade válida,não cria Play,intenção,T/A nem prolonga lease/reinicia watermark. Revogação real,Stop,substituição deSession/época/path e fecho continuam efetivos. O adapter revalida antes de ofertas e por prazo. Diagnóstico video aditivo authorityValid/clientDetail,limitado e sem nova fila/thread. Auxiliar confirma resposta exata ao Play:requested=false não esperaPLAYING;recusa,evidência posterior de elegibilidade e ativação no prazo são estados distintos,sem inventar causa atómica. Uma só data-limite20s e consultas150ms;diagnóstico secundário não substitui recusa. Nenhuma aprovação Test/I23/G-GUI,LOCAL-01,Waheed,integração ou causa R17/recusa inferida.

Âmbito10→13:StreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java
acrescentados exclusivamente. Apenas patcheslibrary-contract.patch/auxiliary.patch
de test-diagnosis-01/proposal. RevisãoADR-036/ADD/Design/contratos/índices
formalizada antes da aplicação. Histórico preservado;somente Implement.
