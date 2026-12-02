---
stage: implement
bolt: "028-video"
status: in-progress
created: "2026-12-02T15:01:49Z"
---
**Q-C-60 aprovada;Implement reaberto apenas para os patches exclusivos,com13entradas e contratos revistos antes de código. Relato anterior preservado como histórico;sem Test ou repetição humana.**

# IMP-023 — Implement para revisão

## Summary

Plan, Q-C-57 B, Q-C-58 e ADR-036 aprovados; ADD/índices/contratos incorporados e
V-ADD passou antes de Java. Q-C-59 acrescentou apenas StreamingServer.java como
nono caminho, exclusivamente com o patch autorizado de cleanup END. A exceção
exclusiva StreamForwarderTest acrescenta um décimo caminho de teste, registado
antes da aplicação. Âmbito: seis ficheiros de produção, dois testes específicos
e dois diretórios.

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
- [x] [StreamForwarderTest.java](../../../Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java): exceção exclusiva autorizada, só a condição de espera da métrica; asserções,50×10ms e timeout15s preservados, sem mudança de produção.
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

Q-C-59 e a exceção exclusiva StreamForwarderTest foram as ampliações posteriores:
um caminho e patch exato em cada autorização, registados antes das alterações. O estado END do leitor já libertou a entrada; classificá-lo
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

## Verificações atuais — Q-C-60 aplicada exatamente

[Revisão antes de Java](../../../experiments/construction/028-video/implement-q-c-60-01/formalization-before-code.json),
[Design aceite](design-q-c-60.md),[aplicação exclusiva](../../../experiments/construction/028-video/implement-q-c-60-01/application.json)
e [relatório atual](../../../experiments/construction/028-video/implement-q-c-60-01/README.md).
Âmbito13:acrescentados apenasStreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java.
Os5ficheiros Java e o auxiliar coincidem com os patches autorizados;manifesto
da ferramenta atualizado só por hash. Sem alterações adicionais de código.

No modo integrado explícito,a reprodução confirmada conserva contexto quando
só o catálogo oscila. Revalida grant,confirmação,Session/época/path elease;
novas seleções continuam dependentes do catálogo. Revogação real,Stop efecho
continuam efetivos;nenhuma lease estendida,watermark reiniciado,T/A duplicado.
Construtores/factories/testes legados mantêm REQUIRE_CATALOG. U08 e I07 antigos
não foram enfraquecidos;novos oráculos exercitam TRUST_CONFIRMED_CONTEXT.

Play do auxiliar exige resposta exata:requested=false não esperaPLAYING.
Uma data-limite20s,consultas150ms,recusa primária conservada mesmo se diagnóstico
secundário falhar. Observações posteriores de elegibilidade não são causa
atómica. Diagnóstico video acrescenta authorityValid/clientDetail limitados.
A causa exata da recusa original continua desconhecida.

[Controlos do auxiliar](../../../experiments/construction/028-video/implement-q-c-60-01/helper-response-result.json):6passaram;
[cadência](../../../experiments/construction/028-video/implement-q-c-60-01/cadence-check.log):3passaram.
[Primeiros pertinentes](../../../experiments/construction/028-video/implement-q-c-60-01/pertinent-01/result.json):150/0falhas/1erro/0skips,
U13 legado tentou callbackRELEASE antes do seu registo. O resultado é preservado.
[Clean verify JDK21](../../../experiments/construction/028-video/implement-q-c-60-01/regression-01/result.json):
**1721testes,0falhas/erros/skips,33XML**,1686históricos+35novos,2novos Q-C-60.
79fontes/POM fixados por hash,iguais durante build;JDK21.0.13.1/Maven3.6.3.
JAR755852bytes,SHA-256 `78a07160070d2cf6a4b03ed224485deca70a930dc73f94db1c084c81e14cc2d8`,
[fontes/XML/artefacto](../../../experiments/construction/028-video/implement-q-c-60-01/regression-01/inputs.json).

[U13 controlado](../../../experiments/construction/028-video/implement-q-c-60-01/u13-diagnostic/result.json)
prova a janela possível:close retorna com RELEASE reservado noutra thread,antes
do callback existir na fixture. Depois do registo,reply e terminação passam.
Sem trace exato do escalonamento original,nem causa atribuída a Q-C-60/R17.
[Patch adicional do teste](../../../experiments/construction/028-video/implement-q-c-60-01/u13-proposal/resolution.patch)
passou apply--check,mas não foi aplicado:exige autorização pois só2patches foram
autorizados. Mantém asserções e orçamento2s único de cleanup,sem prazo novo.
A regressão verde não resolve ou apaga o negativo focado.

Runs211349/174313,positivo parcial de reinício,relatos de cortes,negativos,
manuais,capturas eJARs/fontes anteriores preservados. Sem novo manual/humano,
sem substituição dos artefactos Test. Implement reapresentado e por aprovar;
aguarda decisão sobre o patch adicional U13 antes de nova alteração.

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
