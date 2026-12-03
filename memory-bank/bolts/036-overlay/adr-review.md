---
unit: "002-overlay"
bolt: "036-overlay"
stage: "adr"
status: "accepted"
created: "2026-12-03T12:08:23Z"
updated: "2026-12-03T12:08:23Z"
---
# IMP-036 — revisão A01–A08 nas APIs reais

## Resultado e decisões por aprovar

**Revisão preparada; não aprovada.** Model/Q-C-61/62 e Design aprovados.
LOCAL-01 validada resolvida. G-EXTRA-ADR temporal continua pendente da aprovação
própria desta revisão. Não houve Implement, alteração Java, execução de testes,
build, fecho, commits ou push.

A implementação temporal e a guarda após DNS são viáveis dentro dos dois
caminhos de produção previstos: **NeighborManager.java e NeighborDiscovery.java**.
Não é necessário alterar CandidateCache, OverlayRecovery, transporte ou codec.
Há duas concretizações que se apresentam **antes de código**, para resolução
na aprovação desta revisão:

- **Q-C-63:** preservar a semântica real de watermark após um snapshot válido,
  distinguindo validação atómica de conteúdo dos filtros por candidato na cache.
- **Q-C-64:** observabilidade local limitada, dentro dos mesmos dois caminhos,
  e três testes consumidores adicionais. A CLI real não expõe a cache nem emite
  Received para 18/19; o ensaio App/JVMs não dispõe hoje de uma barreira explícita
  de aceitação entre as duas mortes. Não substituir essa prova por sleep ou
  sucesso presumido. A proposta não foi aplicada.

[ADR-037 proposta](adr-037-aprendizagem-pos-perda.md) define o delta temporal
parcial de ADR-034/035; não as substitui ainda no ADD.

## Evidência e alcance

[Inventário A01–A08](../../../experiments/construction/036-overlay/adr-review-01/API-inspection.json),
[50 excertos numerados](../../../experiments/construction/036-overlay/adr-review-01/source-excerpts.md)
e [APIs compiladas](../../../experiments/construction/036-overlay/adr-review-01/compiled-API-inspection.json).
HEAD e os 79 hashes fonte/POM estão fixados na entrada. O JAR990156…e6e3d0
corresponde a esses mesmos hashes; `javap -p` confirmou as assinaturas internas
existentes, sem rebuild ou execução da aplicação. Isto é revisão estática,
**não V-035 nem uma regressão executada**.

Os links de fonte abaixo apontam à versão conferida; os hashes e linhas
congelados nos excertos permitem verificar a evidência se a árvore mudar.

## A01 — perda corrente e atualização serial

**Confirmado; delta local necessário e viável.**
[post](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L354)
executa a ação no SerialOwner. `finish()` valida o Context corrente e só
retira a sessão se `p.context == c`; `current(Session)` compara a Session inteira.
NODE_LEAVE remoto chega a `finish(..., Reason.LEAVE, ...)` em
[handle](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L637).
`draining`/`stopping` e Reason.SHUTDOWN já distinguem a paragem local.

A ordem atual em [finish](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L891)
é: retirar Context/fechar canal, `learner.down(old)`, limpar Peer.session,
`publish()`, recovery.onNeighborDown e NeighborDown. Em
[activate](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L850),
instala Session, chama learner.up, publica e depois notifica recovery/NeighborUp.
**Ainda não existe autorização pós-perda.**

Encaixe proposto: capturar grau e SourceKey perdidos antes de retirar a fonte;
cometer a remoção e publicar a vista pós-perda; instalar/fechar a autorização
na descoberta no mesmo turno, antes de recovery/NeighborDown e de qualquer
manutenção. Em Up, atualizar só o fecho/preservação antes de recovery/NeighborUp.
Nenhum Up abre crédito. Não usar uma leitura assíncrona de snapshot como gatilho.
Revalidar `stopping/draining` após efeitos que possam terminar o nó, sem mudar
o tratamento fatal existente do observer. Nenhum callback velho abre contexto.

## A02 — ponte local, tick e watermark

**Confirmado; não exige owner, fila ou API pública novos.**
[Host](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L32)
é interno ao pacote; Manager e Discovery já comunicam sincronicamente no mesmo
owner. O tick existente chama `maintain()` e depois `recoveryTick()` em
[start](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L152).

`Peer` guarda session/hello/SourceKey, watermark, geração e limitadores.
[up](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L177)
cria outro Peer; [retire](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L204)
marca claims como retirados na cache. **Nenhum dos dois serve para fechar ou
reabrir uma janela na mesma Session**: o primeiro zera watermark; o segundo
impede aceitar novas observações dessa fonte retirada.

Proposta de integração interna, não implementada:

| Ponto | Contrato necessário nos dois ficheiros |
| --- | --- |
| Identificar fonte | Acesso package-private ao SourceKey do Peer cuja Session coincide; não alterar SourceKey pública. |
| LossContext | Objeto imutável local: SourceKey perdida/sobrevivente e instante da perda; identidade por ocorrência, sem mapa/counter novo. |
| Aplicar autorização | Chamada síncrona Manager→Discovery com referência nova ou fechada; conservar o Peer, watermark, eligibleAt e incomingEligibleAt. |
| Query | Acrescentar referência final ao contexto capturado, além de id/started existentes. |
| Fecho por política | Remover só query lógica afetada, sem fail/cooldown novo, sem retire da fonte ou ticket físico libertado. |

O filtro da janela aplica-se à parte **de saída** de maintain, depois de
expirar cache/consultas/respostas. Não parar o tick quando a janela fecha:
recovery precisa de continuar a correr precisamente em zero ACTIVE.

## A03 — correlação, geração, tempo e Q-C-63

**APIs confirmadas; clarificação Q-C-63 pendente.**
[Query](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L51)
tem UUID novo e started final. [receive/rejected](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L233)
separam identidade, token e requestId; o token velho não consome a consulta nova.
[learn](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L308)
já verifica query.id, watermark e prazo 2 s antes de validar o conteúdo.
O callback de escrita captura o objeto Query e só falha `p.query == query`.
Adicionar a mesma correlação por LossContext e sobrevivente não exige novo wire.

Âncoras reais verificadas em maintain/learn/fail/respond:

- query.started é capturado antes de `host.enqueue`;
- refresh é now+5 s após sucesso; fail define now+30 s;
- globalAt só avança após enqueue ACCEPTED; **recusa não o avança**;
- a frequência recebida usa incomingEligibleAt, independente da saída;
- fecho de janela não pode reiniciar essas datas ou watermark.

### Q-C-63 — proposta recomendada: conservar a aceitação real

[CandidateCache.accept](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/CandidateCache.java#L167)
devolve **void**. Depois da validação completa do snapshot, filtra entradas
self/configuradas/colisões/capacidade por candidato. Pode não guardar nenhuma
ou guardar parte das entradas válidas, sem resposta transacional ao chamador.
O código atual avança `p.watermark` após esse processamento e conclui a query.

Recomendação para aprovação: «aceitação completa» no Design significa
**snapshot inteiro correlacionado e validado antes de processar a cache**;
não significa transação tudo-ou-nada de todos os claims. Manter watermark de
snapshot válido mesmo quando os filtros não criam candidatos. Não o avançar
por resposta velha, inválida, fora de prazo ou de autorização fechada.

Oráculo futuro na classe já prevista NeighborDiscoveryTest: snapshot válido
com entradas todas filtradas avança geração de protocolo; replay dessa geração
com outro alvo não aprende; geração seguinte válida pode aprender. Separar
esse êxito lógico da presença de um alvo AVAILABLE na prova da reparação.

Alternativa de transação estrita requer novo resultado/contrato em CandidateCache
e seus testes, fora dos dois caminhos, e mudaria semântica histórica. Não se
propõe essa ampliação nem se presume autorizada a clarificação recomendada.

## A04 — responder sem autorização de aprendizagem

**Confirmado.** [respond](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java#L348)
usa host.active, quota lógica 2, respostas físicas até 4, prazo 2 s, frequência 1 s
e geração com guarda Long.MAX_VALUE. Não consulta cache nem LossContext.
Manager.Host.active devolve activeView confirmada; nenhum candidato é retransmitido.

Manter esse caminho fora do filtro de aprendizagem. A nova autorização não
desativa negociação obrigatória/máscaras, leitura, parsing ou resposta. O
esgotamento de geração já tem diagnóstico GENERATION_EXHAUSTED/cooldown,
sem wrap ou nova ligação forçada; não precisa de correção em fundação.

## A05 — prova original e retenção

**Confirmado; sem alteração em CandidateCache/OverlayRecovery.**
[RepairAttempt](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java#L53)
já captura SourceKey, geração, queryStartedNanos, ttlNanos e selectedAtNanos.
[eligible](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java#L160)
requer tentativa corrente, isolamento, prazo original 10 s/TTL e endpoint
atualmente AVAILABLE igual ao selecionado. Não exige fonte viva ou janela aberta.

A [seleção](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java#L280)
captura a Provenance; um refresh não troca a âncora do RepairAttempt.
`CandidateCache.retire` só marca a fonte; snapshot conserva provas não expiradas.
O teste existente D15_originalClaimDeadlineDoesNotExtendAfterCacheRefresh
exprime o contrato, mas **não foi executado nesta revisão**.

Reusar o predicado atual; não exigir igualdade da geração antiga com o último
watermark da fonte e não substituir a seleção por prova nova durante DNS.
Fechar a autorização de aprendizagem não pode tornar a cache inútil ao recovery.

## A06 — lacuna exata depois de DNS

**Confirmada dentro do ficheiro autorizado; não corrigida nesta etapa.**
Em [resolve](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L497),
o resultado DNS é postado ao owner; verifica live, erro/prazo de conexão e
capacidade, regista nativeDials e chama network.connect. Falta a conferência
de `recovery.eligible(a.repair, now())` antes dessa admissão. Já existe antes
de [beginOutbound/HELLO](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L577)
e [activate](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L861).

Delta futuro: somente para `a.repair != null`, depois do resultado DNS ainda
atual e imediatamente antes de reservar/submeter o dial, validar a tentativa
original via eligible e lifecycle. Se falso, não inserir nativeDials nem chamar
connect; terminar só o contexto atual pelo fluxo terminal existente. O predicado
é booleano, não devolve um motivo: não inventar causa específica a partir dele
nem permitir que uma conclusão velha termine uma tentativa nova. Há APIs
package-private `isCurrent/onAttemptTerminal/maintain/cancelRepairAttempt` para
preservar diagnóstico e término, sem alteração da biblioteca recovery.

A [Network real](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L1278)
delega em [Transport.connect](../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/Transport.java#L185),
que reserva o Socket e lança o worker. Esse é o ponto lógico de admissão; não
existe guarda de cache no transporte e não se acrescenta uma por inferência.
Expiração anterior ao ponto recusa; depois de admissão válida a operação é
física em curso, sem liberação antecipada e sem HELLO/Up com prova expirada.

Os portos reais Resolver/Network e FakeIo.holdDns/jobs/dials permitem concluir
DNS com o relógio no TTL exato **sem tick** e contar zero connect. Também
permitem testar erro, contexto substituído, perda de isolamento e opened/future
nas duas ordens. São capacidades inspecionadas, não testes novos executados.

## A07 — recursos físicos e lifecycle

**Confirmado; nenhuma mudança de transporte requerida.**
[Connection.trySendExtension](../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/Connection.java#L305)
adquire a quota global 4 antes de encoding; só admite na FIFO com margem livre2
e queuedExtra0. Retorna vista mínima da conclusão, sem delegar a posse física
da escrita à query lógica. [Writer](../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/Connection.java#L450)
devolve a reserva após write/flush ou término terminal, não por timeout lógico.

[nativeDials/barrier](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java#L517)
permanece até dialResult reconciliar o recurso; `retire(Attempt)` não o retira
antecipadamente. Resolver.retire mantém a reserva física de lookup em curso.
`requestShutdown/beginShutdown/requestClose/awaitTermination` já coordenam
draining, learner.close/recovery.close, TCP/timers/owner e orçamento restante.

Policy-close não chama learner.close: este é terminal, cancela tick, retira
fontes e limpa mapas. A janela fechada mantém descoberta/recovery operacionais;
paragem real usa o fluxo existente e não reclama sucesso físico por mapas vazios.

## A08 — observabilidade e Q-C-64

**Impedimento de prova identificado; proposta apresentada antes de código.**
Node/Manager expõem candidates(), snapshot(), recoveryStatus() e Observer,
logo os testes TCP em-processo podem observar a cache e a origem da tentativa.
Contudo, a App real só tem neighbors/recovery/routes/catalog/metrics/trace/video:
não tem comando candidates. Os frames18/19 são consumidos pelo learner em
handle sem emitir Received. A prova de aprendizagem entre mortes não pode ser
extraída de uma mensagem de routing ou de mera continuidade de vídeo.

### Q-C-64 — proposta recomendada de contrato e testes

Acrescentar **apenas nos dois ficheiros de produção já previstos** uma observação
local limitada de snapshot aceito e candidatos efetivamente AVAILABLE:

| Elemento proposto | Contrato preciso a aprovar |
| --- | --- |
| Evento aditivo DiscoveryAccepted | SourceKey, queryId, lostConnectionId, lossAtNanos, queryStartedNanos, learnedNanos, generation e availableCandidateIds. Não é mensagem de rede. |
| Limites/imutabilidade | Lista copiada, IDs únicos válidos≤32 chars e≤63 itens; sem endpoints/hosts, payloads, imagens, cache inteira ou histórico de perdas. |
| Semântica | Emitido no owner só após validar/admitir snapshot e cometer watermark/query; IDs obtidos da vista da cache com prova correspondente a SourceKey/geração/queryStarted e estado AVAILABLE. Lista vazia não comprova alvo aprendido. |
| Fluxo | Callback interno aditivo de Host em Discovery e emissão via Manager.Observer. Construtores/projeções/eventos existentes preservados. Sem fila/thread/dependência nova. |
| Frequência e saída | Uma observação por snapshot aceito, dentro dos limitadores atuais; não por frame/probe/amostra. Event.toString segue o Console.log limitado já existente, sem I/O bloqueante no owner. |
| Consumidores reais | OverlayNode encaminha qualquer Event no finally; monitor/routing usam instanceof; App já regista genericamente EVENT. Não requer mudar essas produções. |

O evento usa só metadados curtos. A lista máxima63×32 e campos UUID/long deixam
a representação abaixo do MAX_LOG_CHARS4096 atual; o contrato deve testar esse
limite na implementação. Não prometer entrega de log se a fila existente o
recusar: o ensaio só avança para a segunda morte com prova observada; falta de
evento é negativo preservado, nunca sleep ou sucesso fictício. Preservar o
tratamento fatal de falha de Observer existente, sem engolir falha para verde.

O parent das JVMs compara os tempos **da mesma origem local**, não relógios de
JVMs diferentes. Usa cursor do log posterior à primeira perda, identidades da
sessão perdida/sobrevivente e o alvo em availableCandidateIds. Um snapshot
anunciado, só escrito ou filtrado pela cache não satisfaz a barreira.

#### Três consumidores adicionais diretamente afetados

| Caminho proposto, apenas teste | Evidência atual e migração necessária |
| --- | --- |
| overlay/OverlayNodeMonitoringTest.java | repairedHello20SessionGetsFreshMetricsWithoutBootstrapOrNewTransport espera cache C/S antes de matar ambos. Mover aprendizagem para entre mortes; preservar sampleCount da sessão reparada, identidades, zero falhas e Timeout30 s. |
| routing/RecoveryTest.java | r17TcpSequentialRelayFailuresConsumeExistingSourceClientRepairWithoutBootstrap espera cache antes da primeira perda. Aprender entre perdas; conservar token, forwarding, epoch, ACTIVATE, poda/portas e Timeout45 s. Não atribuir causa ao negativo histórico R17. |
| integration/MultiStreamIntegrationTest.java | I21_I22_realRelayDeathsRecoverVideoDirectlyWithoutBootstrapOrNewPlay mata R2/R4 depois de observar vídeo, sem prova de cache nova. Esperar DiscoveryAccepted correlacionado em C1/C2 antes dessas mortes; conservar App real, TCP/UDP, epoch/frames, Play único, isolamento/cleanup, Timeout120 s e prazos atuais. |

Estes caminhos ficam **propostos, não acrescentados silenciosamente ao ADD**.
As três classes previstas já precisam de pré-condições pós-perda nos seus rigs;
os D07e mantêm requestId/token/geração antigos contra a query nova.

No grafo assimétrico, a expectativa histórica de cache recíproca em R1 também
é incompatível: R1 passa3→2 na primeira perda e não aprende C. Migrar os testes
temporais de Discovery/Recovery para exigir aprendizagem em C e admissão
unilateral em R1, preservando S–R1, conexão final e todas as garantias de sessão.
Não remover o oráculo funcional nem transformar reciprocidade em requisito.

Alternativas: alterar a App para expor candidates ampliaria produção, não é a
recomendação; usar auxiliar que inicia só OverlayNode não substitui a regressão
App/UDP existente; sleep fixo/espera por PLAYING não prova aceitação na cache.
Sem uma resolução explícita, A08 permanece pendente e não se pode declarar a
prova App/JVMs sincronizada ou iniciar mudanças fora da allowlist.

## Âmbito e checkpoint

Produção continua2 caminhos; **Q-C-63 e Q-C-64 não estão aprovadas**. Nenhum
patch Java aplicado, teste excluído ou prazo alterado. O ADD e docs/07 não
recebem as propostas como decisões aceites nesta etapa.

Após aprovação própria: incorporar a decisão temporal e os contratos/allowlist
aprovados nos documentos normativos antes de qualquer Implement autorizado.
Até lá, permanecer em ADR. V-035/D01–D24, regressões pertinentes/V-033/V-034,
clean verify JDK21, manual humano antes de aprovar Test, revisão final e integração
continuam obrigatórios. Não inferir revisor de outro IMP. LOCAL-01 resolvida;
R17 e recusa original sem causa exata estabelecida. Sem fecho, commits ou push.

## Aprovação A01–A08 e resoluções — 2026-12-03T12:21:17Z

Revisão/ADR-037/Q-C-63/64 aprovados explicitamente. Dois caminhos de produção
e seis de teste; migrações temporais autorizadas preservam asserções e prazos.
Somente Implement; observabilidade aditiva e watermark conforme recomendações.
