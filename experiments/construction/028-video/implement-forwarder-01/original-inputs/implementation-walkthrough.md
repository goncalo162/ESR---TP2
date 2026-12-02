---
stage: implement
bolt: "028-video"
status: in-progress
created: "2026-12-02T15:01:49Z"
---
# IMP-023 — Implement para revisão

## Summary

Plan, Q-C-57 B, Q-C-58 e ADR-036 aprovados; ADD/índices/contratos incorporados e
V-ADD passou antes de Java. Q-C-59 acrescentou apenas StreamingServer.java como
nono caminho, exclusivamente com o patch autorizado de cleanup END. O âmbito
inclui seis ficheiros de produção, um teste específico e dois diretórios.

Cliente composto com intenção real no owner, retirada confirmada, autorização
capturada no datagrama, montagem/tick e presenter real. CLI/GUI usam a mesma
intenção; CLIENT sem display anuncia HEADLESS_NO_GUI, sem alegar G-GUI.
Implement permanece por aprovar. Sem avanço a Test, fecho, commits, push ou
outro IMP. TASK-020/IMP-023-LOCAL-01 continuam abertas.

## Structure Overview

O owner de OverlayNode continua a ser o único owner de routing. O binding do
consumidor publica projeções imutáveis e recibos correlacionados para slots
limitados; nunca chama o presenter/EDT nem I/O do utilizador no owner. Admissão
local e autorização de dados são estados diferentes. RELEASED só é publicado
depois de remover a intenção e o token da vista de forwarding.

ClientGrant opaco e envelope imutável conservam a confirmação utilizada pelo
forwarder; a composição revalida o grant contra a vista atual de autorização,
a seleção/token/geração e a lease. Uma consulta atual de autorização serve
apenas para revalidar entrada/entrega; não é polling para descobrir catálogo ou
subscrições. Catálogo chega por notificações e preserva a projeção do owner.

Snapshot mantém exatamente seis componentes e os construtores4/5/6. O accessor
aditivo clientGrants lê a parte de grants da projeção privada e imutável de
forwarding, publicada atomicamente com as confirmações. Não há registry global
ou mutable state por snapshot. A revisão de ClientProjection identifica
publicações; igualdade de Snapshot continua a ter a forma de legado.

Um coordenador CLIENT substitui o worker de warmup nesse papel. Serializa
assembler/contexto e prazos, com uma projeção coalescida, comando/recibo únicos,
prova terminal separada e fila de até256 datagramas1200bytes. Fairness até16
itens por volta; prazos/controlo precedem dados. O decoder continua no worker
próprio de StreamingClient, fora do EDT/owner/receiver. Limites anteriores do
assembler/presenter e DNS/Q-C-52 preservados.

O próximo despertar considera montagem/grant/DNS, mesmo sem datagramas. Um
catálogo selecionável não é autorização de dados; perda de confirmação retira
o contexto, preservando a intenção admitida. Renovação compatível conserva o
grant; nova linhagem emite outro. Contexto antigo não obtém um grant novo.

## Completed Work

- [x] [OttApplication.java](../../../Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java): composição CLIENT, Play UUID/Stop/video, janela real quando há display, recusa/estado explícitos e orçamento global de shutdown; SERVER/RELAY/BOOTSTRAP e diagnósticos preservados.
- [x] [ClientRuntime.java](../../../Projeto/src/main/java/pt/uminho/esr/ott/app/ClientRuntime.java): classe de pacote separada, binding, coordenador, filas, contexto/assembler/tick, vista/headless e prova de recursos/erros.
- [x] [OverlayNode.java](../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayNode.java): factory aditiva withLocalClient, empréstimo do owner e lifecycle; factories anteriores mantidas.
- [x] [RoutingService.java](../../../Projeto/src/main/java/pt/uminho/esr/ott/routing/RoutingService.java): admissão/retirada no owner, recibos/projeções, grant opaco e publicação atómica; construtores e tickets anteriores preservados. Construtor com relógio/scheduler passou a ser público para a fronteira controlável, sem mudar os chamadores anteriores.
- [x] [StreamForwarder.java](../../../Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java): factory nomeada aditiva e envelope limitado/imutável com grant/confirmação capturados; porta UUID+bytes anterior preservada.
- [x] [StreamingServer.java](../../../Projeto/src/main/java/pt/uminho/esr/ott/server/StreamingServer.java): só patch Q-C-59, que aceita END como entrada já fechada; FAILED/CLOSE_FAILED intactos.
- [x] [ClientRuntimeTest.java](../../../Projeto/src/test/java/pt/uminho/esr/ott/app/ClientRuntimeTest.java): relógio/owner/portas controlados, ticks sem tráfego, contexto antigo/seqMAX, limites/fairness, primária/secundária e terminação física.
- [x] [Integração](../../../Projeto/src/test/java/pt/uminho/esr/ott/integration/): MultiStreamIntegrationTest com JVMs reais, TreeSharingIntegrationTest com controlo TCP/dados UDP reais e captura por aresta/seq/fragmento, SourceLoopLifecycleTest determinístico para EOF/handle substituto.
- [x] Recursos de teste autorizados não precisaram de alteração. Perfis válidos, ficheiros independentes e logs são gerados por ensaio e preservados em experiments/construction/028-video/implement-01/process-runs; fixtures históricas intactas.

## Key Decisions

- **Admissão e confirmação:** uma intenção só é ADMITTED quando existe no owner. ACTIVATE/ACK, leases e recuperação existentes continuam responsáveis pela autorização; não há retry ou T/A paralelos.
- **Retirada:** remover a seleção exata, publicar e confirmar, conservando os outros consumidores/ramos. Stop não é equivalente ao retorno de cancel void.
- **Proveniência:** bytes e contexto da mesma validação; grant inválido rejeitado antes da retenção/montagem/oferta. Watermark da mesma época e reservas físicas do presenter conservados.
- **Catálogo:** consumir a projeção publicada pelo owner. visibleAt serve para envelhecer vistas e retira a métrica de seleção remota; não pode ser usado aqui como uma projeção de elegibilidade nova.
- **Shutdown:** impedir entradas, retirar intenção mantendo o owner vivo até recibo/limpeza terminal, sinalizar recursos e esperar fora do EDT/owner dentro do orçamento restante. Timeout não prova libertação; não se chama controlStopped sem cleanup real.
- **Falhas:** primária estável e secundária verificável, incluindo RuntimeException/Error em callbacks de falha/cleanup; nunca converter em sucesso ou JPEG inválido recuperável.

## Deviations from Plan / justificações das substituições

Q-C-59 foi a única ampliação posterior: um caminho e patch exato, autorizados
antes da alteração. O estado END do leitor já libertou a entrada; classificá-lo
como cleanup incerto deixava o handle substituto de loop OPEN. A reprodução
controlada negativa e o patch permanecem preservados.

Snapshot conserva a aridade6 exigida pelo teste histórico, além dos construtores
prometidos; grants ficam na projeção de autorização imutável. Não se alterou o
teste para admitir a aridade7. O log global de diagnóstico temporário foi
retirado por perturbar os dois oráculos de saída limitada; diagnóstico de
recursos do SERVER fica apenas na falha. Registo global SHUTDOWN anterior e
tratamento fatal mantidos.

O worker warmup do CLIENT é substituído pelo coordenador, mantendo DNS e os
seus limites; não se acrescentaram dois loops de coordenação. Não se removeu
qualquer teste histórico, biblioteca, asserção ou prazo. Play deixa de ser
NOT_IMPLEMENTED apenas no serviço CLIENT composto; serviços sem playback
continuam a recusar explicitamente.

A primeira fixture de recuperação de sete JVMs incluía quatro sobreviventes
possíveis e o cliente formou ligações válidas a S2/C2, sem a aresta específica
S1–C1 que o novo oráculo exigia. O negativo foi preservado; não se atribuiu
causa à fundação. A bancada passou a duas cópias canónicas S–Ra–C/S–Rb–C,
ligadas por S1–S2, com nove JVMs. Mantém as asserções de aresta direta,
conteúdo/época, ausência de novo Play e todos os prazos, exercitando agora a
condição do oráculo em cada origem. A bancada de quatro streams mantém oito
JVMs. A fixture de partilha corrigiu media.base indevida em RELAY/CLIENT,
sem alterar a validação de configuração.

## Dependencies Added

Nenhuma dependência, propriedade, alteração de POM, wire ou cap global.
Helper novo separado conforme CODESTYLE; APIs e bibliotecas aprovadas não
abrangidas pelo âmbito permanecem intactas.

## Verificações atuais — correção I24/Q-C-58

[Diagnóstico e correção](../../../experiments/construction/028-video/implement-budget-01/diagnosis.md),
[patch aplicado](../../../experiments/construction/028-video/implement-budget-01/resolution.patch)
e [matriz atual I01–I24](../../../experiments/construction/028-video/implement-budget-01/I01-I24-matrix.md).
Apenas ClientRuntime.java, OttApplication.java e ClientRuntimeTest.java foram
alterados nesta iteração, dentro dos nove caminhos. StreamingClient continua a
exigir orçamento positivo; bibliotecas/testes históricos e Q-C-59 intactos.

O [negativo](../../../experiments/construction/028-video/implement-budget-01/negative-01/result.json)
executou seis testes com cinco falhas. Três passaram zero ao presenter; dois
perderam o sinal de paragem dos restantes recursos quando o cliente lançou
RuntimeException/Error. Fontes anteriores, XML e logs originais preservados.

Agora o saldo zero consulta prova física sem join/espera: coordenador realmente
terminado, shutdownComplete do presenter (inclui o seu worker), slots/fila vazios
e assembler sem contexto/montagens/reservas. O orçamento consumido no join não
é passado como zero ao presenter nem substituído por um orçamento positivo.
Retirada continua confirmada pelo owner; não se fabrica controlStopped.

A App ancora o prazo no primeiro shutdown e limita a espera pelo menor prazo
original/do chamador. Em finally, tenta sinalizar overlay e vídeo separadamente,
incluindo falha/timeout do cliente. Conserva a primeira falha e uma secundária
distinta, sem alterar o Throwable original. Cada recurso só recebe o saldo;
repetir a consulta não reinicia o prazo. Conclusão exige prova física dos três
recursos, independentemente do sinal lógico de paragem.

[Verificação pertinente](../../../experiments/construction/028-video/implement-budget-01/pertinent-01/result.json):
**92 testes,0 falhas/erros/skips em seis classes**, incluindo TCP/UDP real.
Sete oráculos novos determinísticos: zero pendente/terminado,50ns consumidos no
coordenador,timeout,RuntimeException/Error com cleanup secundário e reutilização
do prazo esgotado. ClientRuntimeTest passou26/26, incluindo os19 anteriores.

[Clean verify JDK21 atual](../../../experiments/construction/028-video/implement-budget-01/regression-01/result.json):
**1716 testes,1 falha,0 erros/skips,33XML**;1686 históricos+30 novos, sete nesta
correção. JDK21.0.13.1/Maven3.6.3;79 fontes/POM por hash. Falha histórica em
StreamForwarderTest.unauthorizedUpstreamStaleEpochAndDuplicateProduceNoFanout:
metrics.sent esperado1,observado0. Não se repete até verde nem se declara a
regressão aprovada. O build parou antes de package; não há novo JAR destas fontes.

[Diagnóstico controlado da janela](../../../experiments/construction/028-video/implement-budget-01/forwarder-diagnostic-01/result.json)
confirma senderCount=1 antes do retorno do callback, quando sent=0; após retorno,
sent=1. A métrica só é incrementada depois de sender.send retornar true. A janela
fica provada; o trace do interleaving original não existe. O teste/forwarder não
foram alterados. [Patch exclusivo proposto](../../../experiments/construction/028-video/implement-budget-01/forwarder-proposal/resolution.patch)
passou git apply --check: esperar também metrics.sent na condição existente,
conservando asserções,50×10ms e timeout15s. StreamForwarderTest.java está fora dos
nove caminhos do ADD; aguarda autorização explícita antes de aplicar/verificar.

A regressão anterior1709/0/0/0 e o seu JAR SHA-256
`054226a9553546b1a49054e75c2899f8bca572b04f89d75fe252c7f78045a6d4`
ficam preservados em [implement-01/regression-03](../../../experiments/construction/028-video/implement-01/regression-03/result.json).
Esse JAR não identifica as fontes corrigidas. Todos os negativos anteriores,
incluindo1708/3/0/0, permanecem separados. Q-C-59 continua a provar substituto
CLOSED,coordenador parado,workers0,complete=true, mantendoFAILED/CLOSE_FAILED.
Os novos ensaios reais de múltiplas streams/recuperação/partilha passaram;
fixtures pequenas não substituem o manual dos quatro conteúdos completos.

Implement permanece pendente. I23 não executado; não se declara V-024 global
aceite, Test, manual integrado, revisão Waheed ou integração no repositório.

## Limitações e pendências

I23/G-GUI não foi executado: exige manual humano pela integração TCP/UDP real,
com conteúdo identificável dos quatro binários aprovados, antes de aprovação
Test. As execuções automáticas de múltiplas streams usam ficheiros pequenos
independentes identificados como fixtures; não substituem essa prova dos
quatro conteúdos completos. Nenhuma execução CORE ou streaming avaliado no
CORE foi alegada.

TASK-020/IMP-023-LOCAL-01 permanecem abertas. Integração de9cabc12 em main é
facto verificável; manual/revisão Denji não são confirmados por essa integração
ou pelos novos testes. Reconciliar com evidência real antes da aceitação
integrada e de DONE. Revisão final Waheed e integração da versão continuam
obrigatórias. Nenhum gate externo adicional.

R17 histórico continua sem causa estabelecida; estes diagnósticos e métricas
controladas não a demonstram. Manuais originais, confirmação posterior separada,
capturas/hashes de IMP-022, negativos e remoções da demo preservados. Limites de
raster/filas não limitam toda a memória JVM/decoder. Silêncio exclusivo UDP com
TCP saudável mantém a limitação ADR-025, sem watchdog/rerouting novo.

status=in-progress,current_stage=implement,stages_completed=[plan],completed=null.
Sem Test,fecho,commits,push ou outro IMP nesta autorização.
