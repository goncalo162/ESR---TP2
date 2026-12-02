---
stage: implement
bolt: "028-video"
status: complete
accepted_at: "2026-12-02T20:45:28Z"
created: "2026-12-02T15:01:49Z"
---
**Implement corrigido aprovado pelo utilizador. Apenas Test autorizado; nova versão em [Test](test-walkthrough.md). O relato abaixo conserva a correção/revisão anterior. Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed e integração não aprovados por esta autorização.**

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

## Verificações atuais — Implement reaberto após manual negativo

Test não aprovado; o utilizador reabriu Implement para corrigir o bloqueio de
contexto e a cadência do auxiliar. Aprovações/resultados anteriores identificam
as versões anteriores. [Diagnóstico e correção](../../../experiments/construction/028-video/implement-context-01/diagnosis.md)
e [patch aplicado](../../../experiments/construction/028-video/implement-context-01/resolution.patch).
Só ClientRuntime.java e ClientRuntimeTest.java mudaram no Java autorizado;
auxiliar/manifesto de evidência corrigidos. Nenhuma biblioteca,configuração,wire,
POM ou outro teste alterado nesta iteração; nenhuma ampliação necessária.

A [run humana original](../../../experiments/construction/028-video/test-manual-runs/20261202T174313Z-660a6ae6/report.json)
foi preservada integralmente e copiada para o incremento. Só etapas1/2 confirmadas,
sem qualificação I23. Timeout emvideo,sem conteúdo humano confirmado e sem
processos próprios vivos no cleanup.33602 consultasvideo em cerca de44s;
não se reescreveram logs,relatório,hashes ou conclusões originais.

### Catálogo/grant/contexto

Negativo determinístico2testes/1falha; o controlo de anúncio novo com catálogo
sempre disponível passou. Retirar o anúncio invalidava o contexto do presenter;
regressar com o mesmo grant fazia o adaptador retornar cedo e reutilizar uma
revisão de contexto já consumida. A intenção admitida e o grant válido permaneciam.

Agora a elegibilidade de catálogo controla a presença do contexto local,sem
mascararUNAVAILABLE. Quando disponível outra vez,o mesmo grant válido admite
uma revisão local monotónica nova,partilhada por presenter e assembler. Não há
Play novo,outra intenção,novo T/A ou temporizador. Contexto vivo conserva a
identidade em atualizações disponíveis;watermark da mesma época não recua.
Testes verificam seleção/token/geração,Session/época/grant iguais,umACTIVATE,
uma admissão,ACK antigo inerte e envelope repetido rejeitado. Outro oráculo
bloqueia o EDT,retém imagem antiga seq1,retira/reanuncia e só depois entrega o
callback:seq1 não é mostrada;seq2 é apresentada. Bibliotecas intactas.

### Cadência do auxiliar

Negativo3/3falhas com relógio controlado:1000 consultas em1s sob notificações
em1ms. Agora só o próximo prazo de150ms autoriza envio;notificações antecipam
observação de respostas,sem antecipar consultas. A data-limite global e todos
os predicados/prazos dos chamadores permanecem iguais. UNAVAILABLE não é sucesso.
[Três oráculos do auxiliar](../../../experiments/construction/028-video/implement-context-01/cadence-results.json) passaram.

### Resultados/JAR correspondentes

[Testes pertinentes](../../../experiments/construction/028-video/implement-context-01/pertinent-01/result.json):147/0/0/0
antes do terceiro oráculo adicional; [classe final](../../../experiments/construction/028-video/implement-context-01/runtime-fixed-02/result.json):29/29.
[Clean verify JDK21 novo](../../../experiments/construction/028-video/implement-context-01/regression-01/result.json):
**1719 testes,0 falhas/erros/skips,33XML**;1686 históricos+33 novos,mais3 nesta
correção. JDK21.0.13.1/Maven3.6.3;79 fontes/POM por hash,iguais durante o build.
[Oráculos I01–I24 atuais](../../../experiments/construction/028-video/implement-context-01/I01-I24-results.json).
JAR deste build:754103bytes,SHA-256
`f3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb`;
[artefacto/fontes/XML](../../../experiments/construction/028-video/implement-context-01/regression-01/inputs.json).
I24/Q-C-58 e patches exclusivos anteriores mantêm-se,sem alterações adicionais.

Manuais,binários/fontes/artefactos anteriores,negativos de contexto/cadência,
regressão1716/1/0/0,diagnóstico da janela,1708/3/0/0 e todos os históricos ficam
separados. Os testes de integração desta regressão usam fixtures identificadas;
não substituem os quatro conteúdos completos vistos por humano. Não foi
repetido o manual,nem foi mudado o artefacto histórico fixado emtest-01.
A experiência visual da lista do catálogo não fica qualificada por estes testes.

Implement novamente por aprovar. Depois da aceitação e autorização deTest,
fixar a versão nova e repetir o manual num diretório novo. O roteiro anterior
recusa por hash as fontes agora diferentes; não o executar para obter aprovação.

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
