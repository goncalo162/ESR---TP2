# Bolts Construction alinhados com o ADD

## PHASE-06 / 006-core — Fecho administrativo (9 de dezembro de 2026)

Os seis bolts da unidade CORE estão encerrados. Luis autorizou a
marcação da fase como DONE, com as pendências técnicas de V-026-B e
V-027 documentadas. O 017-entrega / IMP-030 é o próximo bolt planeado.
[Fecho da fase](phases/PHASE-06-CORE-VALIDATION.md#decisão-de-fecho--9-de-dezembro-de-2026)

## IMP-029 e 031-core — DONE (9 de dezembro de 2026)

Luis aprovou Test/V-028; Fillmore aprovou a revisão. Commit `da0e716c`.
TASK-028 DONE. 32 bolts completos, 0 em curso, 4 planeados.
[Fecho](../memory-bank/bolts/031-core/closure-walkthrough.md)

## IMP-029 e 031-core — Test aprovado por Luis (9 de dezembro de 2026)

Luis aprovou Test e V-028. G-CORE, revisão de Fillmore e integração
pendentes. 31 bolts completos, 1 em curso, 4 planeados.

## IMP-029 e 031-core — Test para revisão (9 de dezembro de 2026)

V-028 executada: 6/6 oráculos PASS, 8/8 testes offline PASS, 55072 linhas
consolidadas. G-CORE, Fillmore e integração pendentes.

## IMP-029 e 031-core — Implement para revisão (9 de dezembro de 2026)

Bolt 031-core (TASK-028, V-028) avançou para implement. 55072 linhas
consolidadas, 6 oráculos PASS, 8 testes offline PASS, tabela reproduzível
e limitações documentadas. Test, V-028, G-CORE, Fillmore e integração
pendentes. Nesse momento há 31 bolts completos, 1 em curso e 4 planeados.

## IMP-029 e 031-core — Plan proposto (9 de dezembro de 2026)

Bolt 031-core (TASK-028, V-028) iniciado. Dependências 016-core e 028-video
confirmadas complete. Etapa plan: [implementation-plan.md](../memory-bank/bolts/031-core/implementation-plan.md)
com agregação de métricas dos três cenários, oráculos offline e tabela
reproduzível. Implement, Test, V-028, G-CORE e integração pendentes.
Nesse momento há 31 bolts completos, 1 em curso e 4 planeados.

## IMP-028 e 016-core — DONE (fecho administrativo, 9 de dezembro de 2026)

Por autorização explícita de Luis, o bolt e a etapa Test foram encerrados
administrativamente. A matriz técnica de V-027 mantém três FAIL e um
INCONCLUSIVE; este fecho não aprova V-027 nem G-CORE. A revisão humana e o
parecer de Fillmore continuam pendentes; TASK-027 permanece em curso.
[Fecho](../memory-bank/bolts/016-core/closure-walkthrough.md) ·
[Matriz](../memory-bank/bolts/016-core/test-walkthrough.md)

## IMP-028 e 016-core — Histórico de Implement

Em 9 de dezembro de 2026, Luis aprovou o Plan com quatro condições e
três repetições por condição. Os perfis e auxiliares passaram os controlos
offline. V-027, G-CORE, manual humano, parecer de Fillmore e integração
continuam pendentes. A evidência da parte B da TASK-026 fica por arquivar.
Estado: 31 bolts completos, 5 planeados e nenhum em curso.
[Implement](../memory-bank/bolts/016-core/implementation-walkthrough.md)

## IMP-027 e 030-core — DONE (9 de dezembro de 2026)

Luis confirmou que os testes passaram e autorizou o fecho. O PR #8
integrou a documentação. Os resultados de V-026-B e o parecer de Waheed
ficam por documentar. A TASK-026 continua em curso para consolidar a
evidência. Nesse momento havia 30 bolts completos e 6 planeados.
[Registo de fecho](../memory-bank/bolts/030-core/closure-walkthrough.md)

## IMP-027 e 030-core — Histórico de Plan (2026-12-08T16:50:05Z)

Bolt 030-core (TASK-026 parte B, V-026-B) iniciado. Dependências 015-core e
028-video DONE. Etapa plan proposta: B1 inversão sustentada de atraso,
B2 ruído junto do limiar, B3 falha TCP ignora histerese, três repetições por
condição. [Plan](../memory-bank/bolts/030-core/implementation-plan.md).
Implement, Test, V-026-B, G-CORE, Waheed e integração pendentes.
Nesse momento havia 29 bolts completos, 1 em curso e 6 planeados.

## IMP-026 e 015-core — DONE (2026-12-08T16:29:55Z)

Test, G-CORE e parecer final de Waheed confirmados. A versão `1889f286`
foi integrada em `main` local. Nesse momento havia 29 bolts completos e
7 planeados. A TASK-026 fica em curso até V-026-B no 030-core.
[Relatório de fecho](../memory-bank/bolts/015-core/closure-walkthrough.md)

## IMP-036 e TASK-035 — DONE (2026-12-03T16:13:38Z)

O utilizador confirmou a validação final do pacote e autorizou o fecho.
Versão `9336b391be717752c59a5ab09e5d8c188511d4b3` integrada por fast-forward em `main` local. O arquivo Git da
base integrada confirmou os 79 hashes Java/POM, JAR, relatório manual, delta e
2001 ficheiros de evidência. V-ADD passou com zero erros. Test e V-035/D01–D24
estão aprovados, com 1736 testes JDK21 sem falhas e as nove confirmações de Luis.
O bolt 036 e a história 008 estão `complete`. O plano mantém 26 bolts completos
e 10 planeados. [Registo de fecho](../memory-bank/bolts/036-overlay/closure-walkthrough.md)

## IMP-036 — revisão ADR com Q-C-63/64 propostas (2026-12-03T12:08:23Z)

[Revisão A01–A08](../memory-bank/bolts/036-overlay/adr-review.md).

Revisão A01–A08 nas APIs e assinaturas compiladas preparada, não aprovada.
Há ponte serial e identidade suficientes dentro de NeighborManager.java e
NeighborDiscovery.java; a janela deve atualizar-se sem up/retire do mesmo Peer,
preservando watermark/TTL. resolve já posta o resultado DNS no owner, mas
não revalida eligible antes de connect; o predicado existe em OverlayRecovery,
com prova/prazo originais, e já é usado antes de HELLO/ACTIVE. Guarda ausente
localizada no gestor autorizado, sem necessidade de alterar recovery/transporte.

Duas propostas apresentadas antes de código: Q-C-63 conserva watermark de
snapshot validado mesmo com filtros da cache (accept é void); Q-C-64 propõe
observação local limitada DiscoveryAccepted dentro dos mesmos dois caminhos
para provar a cache entre mortes nas JVMs App. A CLI não tem candidates e não
há Received18/19; vídeo/sleep não substituem a prova. Três testes adicionais
diretamente afetados apresentados: OverlayNodeMonitoringTest, routing/RecoveryTest
e integration/MultiStreamIntegrationTest. Mudanças de contrato/allowlist não
foram aplicadas ou presumidas aprovadas. A assimetria não exige cache recíproca.

ADR-037 Proposta registra o delta temporal parcial de034/035; Q-C-20, protocolo,
admissão cooperativa, recursos físicos/quotas e lifecycle herdados preservados.
Model/Design aprovados; G-EXTRA-ADR temporal e Q-C-63/64 pendentes da aprovação
própria da revisão. LOCAL-01 validada resolvida. V-035/D01–D24, regressões
pertinentes/V-033/V-034/JDK21, manual humano antes de aprovar Test, revisão final
e integração continuam obrigatórios e não executados nesta etapa.79 hashes
fontes/POM intactos, nenhum Java alterado; javap/leitura estática não são testes.
R17/recusa original sem causa exata. Sem Implement, fecho, commits, push ou
outro IMP; nenhum gate externo novo.036 emADR,stages_completed=[model,design],
completed=null,história008 planned/implemented=false.25complete,1in-progress,10planned.

**Checkpoints anteriores preservados como histórico:**

## IMP-036 — Design para revisão; LOCAL-01 resolvida (2026-12-03T11:47:26Z)

[Design](../memory-bank/bolts/036-overlay/ddd-02-technical-design.md).

Model e recomendações Q-C-61/62 aprovados; apenas Design autorizado.
Design para revisão: contexto local imutável de perda/sobrevivente capturado
por cada QueryContext, commit serial da autorização antes dos efeitos, nova
consulta pós-perda e cancelamento só lógico das antigas. Responder a QUERY é
independente da autorização de aprendizagem do respondente. Watermark continua
na mesma SourceIdentity, sem reset por janela; TTL60 s começa na consulta,
com prazo lógico2 s e quotas/tickets/cadência herdados.

A janela fecha em redundância/isolamento/substituição/shutdown sem apagar
claims já aceites. A prova selecionada pelo recovery conserva geração/âncora/
prazo originais e não exige a fonte ou a janela ainda abertas. Após DNS e antes
de admitir connect, revalidar contexto exato, vencedor, isolamento/lifecycle,
endpoint/AVAILABLE, TTL e orçamento da tentativa; tick não é condição para
expirar. Atualização da cache não amplia o prazo antigo. Operações físicas
admitidas continuam reservadas até término real; sem novos budgets/filas.

Produção futura prevista: só NeighborManager.java e NeighborDiscovery.java;
A01–A08 emADR devem conferir APIs, predicados e allowlist antes deImplement.
Ausência de ponte/guarda exige proposta de âmbito prévia, não mudança inferida.
Nenhum fonte/teste Java foi analisado ou alterado; V-035/M01–M24/D01–D24,
regressões pertinentes/V-033/V-034/JDK21, manual humano antes de aprovar Test,
revisão técnica final e integração continuam futuros. Design não aprovado;
G-EXTRA-ADR temporal pendente, sem novo gate externo. Sem ADR/Implement/Test,
Maven/build/aplicações/GUI/CORE, fecho, commits, push ou outro IMP.

LOCAL-01 resolvida só após patch documental exclusivo de4 caminhos e V-ADD na
árvore real0 erros; originais e negativos preservados. Os corpos/valores dos
três fechos históricos ficaram iguais;014-core continua planned, só blocks
corrigido. Fechos históricos intactos; R17 e recusa original sem causa exata.
036-overlay in-progress,current_stage=design,stages_completed=[model],completed=null;
história008 planned/implemented=false.25complete,1in-progress,10planned.

**Checkpoints anteriores preservados como histórico:**

## IMP-036 / 036-overlay — Model para revisão (2026-12-03T11:26:54Z)

[Modelo](../memory-bank/bolts/036-overlay/ddd-01-domain-model.md),
[Q-C-61/62 propostas](construction-duvidas.md),
[entrada preservada](../experiments/construction/036-overlay/model-01/entry-state.json).

Model documental preparado para revisão: aprendizagem só após perda confirmada
≥2→1 ACTIVE, sobrevivente exato e consulta nova; reparação apenas em isolamento,
por Q-C-20/ADR-035. Q-C-61 propõe perdas correntes confirmadas incluindo NODE_LEAVE
remoto, excluindo shutdown local e callbacks antigos. Q-C-62 propõe janela enquanto
persistir o mesmo sobrevivente único, refresh pelas quotas existentes, fecho ao
regressar redundância/isolamento/substituição/shutdown e retenção de observações
já aceites só até ao TTL original. Nenhuma proposta está aprovada.

Correlação local com a perda/SourceKey/consulta, watermark preservado na mesma
Session, TTL60 s desde início da consulta e revalidação da prova antes do dial
mesmo sem tick. Respondente pode servir QUERY com aprendizagem fechada/cache
vazia. Produção futura prevista continua NeighborManager.java/NeighborDiscovery.java;
viabilidade das APIs e qualquer necessidade fora do âmbito serão apresentadas emADR
antes de código. Não se analisaram fontes ou testes Java nesta etapa.

V-035/M01–M24 planeados, não executados; V-033/V-034 históricos preservados.
RegressãoJDK21, manual humano aplicável, revisão técnica final e integração futuros;
G-EXTRA-ADR temporal pendente antes deImplement, sem gate externo adicional.
Fechos históricos preservados; R17 e recusa original sem causa exata estabelecida.
Sem Design/ADR/Implement/Test, Java/Maven/GUI/CORE, commits, push ou outro IMP.
036-overlay in-progress,current_stage=model,stages_completed=[],completed=null;
história008 continua planned/implemented=false.25complete,1in-progress,10planned.

**Checkpoints anteriores preservados como histórico:**

## IMP-023 — I23/G-GUI aprovado; Test pendente de LOCAL-01 (2026-12-02T22:36:05Z)

As nove etapas de Luis estão aprovadas em I23/G-GUI, com o JAR
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
Na continuidade: 41 amostras em 6 s, anúncios 28/29/30, duas retiradas reais,
`PLAYING` e `authorityValid=true`, mesma seleção/admissão/consumidor/época/grant;
frames 401→459, sem novo Play. Os tempos internos da lease não foram
serializados e não se alega monitorização contínua entre amostras.
A recuperação após matar/reiniciar S1 conservou o consumidor, mudou época/grant
e manteve Play 6→6; D/S2 continuou. Partilha/isolamento e Stop passaram.
Seis JVMs finais terminaram com exit 0/readers fechados e 11 portas reutilizáveis;
a S1 original tem exit -9 por falha injetada, em log separado.

Test global continua pendente de TASK-020/LOCAL-01: faltam evidência humana
aplicável do produtor da parte C e aprovação final Denji dessa versão.
Os testes históricos de 026 e a sua integração não comprovam essas duas
obrigações. Waheed e integração da versão IMP-023 permanecem para DONE.
Recusa original e R17 continuam sem causa exata estabelecida.
Não repetir I23 sem alteração relevante de código/artefactos ou nova falha.
Sem fecho, commits, push, outro IMP ou gates externos adicionais.

[Nove etapas e aprovação](../experiments/construction/028-video/test-03/human-acceptance-01/README.md);
[reconciliação concreta de TASK-020](../experiments/construction/028-video/test-03/human-acceptance-01/local-01-reconciliation.md).

Estado atual: `status=in-progress`, `current_stage=test`,
`stages_completed=[plan,implement]`, `completed=null`. TASK-020/TASK-024
IN PROGRESS; PHASE-06/07 inalteradas. A aprovação parcial não conclui Test.

**Checkpoints anteriores preservados como histórico:**

## IMP-023 / 028-video — Implement para revisão (2026-12-02T16:09:23Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md) e [I01–I24](../experiments/construction/028-video/implement-01/I01-I24-matrix.md).
Plan/Q-C-57 B/Q-C-58/ADR-036 incorporados no ADD/índices antes de Java;
Q-C-59 autoriza apenas o patch END em StreamingServer.java como nono caminho.
Admissão/retirada no owner, grant capturado, coordenador/assembler/tick sem
tráfego e CLI/GUI compostos; wire/caps/configuração e bibliotecas anteriores
preservados. Snapshot mantém6 componentes e construtores4/5/6.

[Clean verify JDK21 final](../experiments/construction/028-video/implement-01/regression-03/result.json):1709/0/0/0,
33XML,1686 históricos+23 novos; fontes/POM79 por hash. JAR SHA-256
`054226a9553546b1a49054e75c2899f8bca572b04f89d75fe252c7f78045a6d4`. Oito JVMs para quatro streams e nove para recuperação
canónica, TCP/UDP reais; partilha por aresta/seq/fragmento e poda observadas.
Fixtures pequenas independentes identificadas; não substituem os quatro vídeos
aprovados nem manual humano. I23/G-GUI pendente pela composição TCP/UDP real.

Negativos de catálogo/cleanup/contexto/fixtures/compatibilidade e regressão
1708/3/0/0 preservados; nenhuma asserção/prazo histórico removido. Q-C-59
confirma handle substituto CLOSED,coordenador parado,workers0,complete=true,
preservando FAILED/CLOSE_FAILED. Sem avanço a Test ou V-024 global aceite.

IMP-023-LOCAL-01/TASK-020 continuam abertas, sem presumir manual/revisão Denji;
[reconciliação factual](../experiments/construction/028-video/implement-01/local-01-reconciliation.json). R17 inicial
continua sem causa conhecida. Revisão final Waheed e integração para DONE;
manual humano antes de aprovar Test, sem gate externo novo. Sem fecho,commits,
push,outro IMP ou alteração de estado de PHASE-06/07.

status=in-progress,current_stage=implement,stages_completed=[plan],completed=null.
24 bolts complete,1 in-progress,10 planned; história006 planned,TASK-024 e
unidade005/PHASE-05 em progresso.

**Checkpoints anteriores, históricos:**

## IMP-023 / 028-video — Plan para revisão (2026-12-02T14:51:04Z)

[Plan](../memory-bank/bolts/028-video/implementation-plan.md), Q-C-57/58 propostas; [ADR-036 proposta local](../memory-bank/bolts/028-video/adr-proposal.md).
Oito caminhos propostos antes de código: cinco ficheiros de produção, um teste
específico e dois diretórios. ADD mantém três entradas vigentes; ampliação não
aplicada. Pontes owner/admissão/retirada e contexto de entrega ausentes estão
identificadas por [APIs/linhas/hashes](../experiments/construction/028-video/plan-01/api-inspection.json).

Coordenador/assembler/tick/CLI/GUI e grants/retirada reais propostos; sem polling
ou sucesso fictício. V-024/I01–I24/G-GUI não executados; baseline histórico
JDK21 1686/0/0/0,29XML não foi repetido. Nenhum Java/POM, build/teste/GUI,
Implement/Test,commit/push/fecho/outro IMP. Regressão JDK21/manual humano antes
de Test, revisão final Waheed/integração para DONE; nenhum novo gate externo.

status=in-progress,current_stage=plan,stages_completed=[],completed=null.
História006 planned,TASK-024 IN PROGRESS,unidade005/PHASE-05 em progresso.
24 bolts complete,1 in-progress,10 planned. PHASE-06/07 TODO; IMP-022 DONE,
originais/manuais/capturas/hashes/negativos e R17 inicial sem causa preservados.

Pendência herdada IMP-023-LOCAL-01: TASK-020 pai continua IN PROGRESS;
026 complete não confirma manual humano/revisão Denji. [Proveniência](../experiments/construction/028-video/plan-01/dependency-parent-inspection.json).
Não se fecha o pai nesta etapa nem se acrescenta gate externo.

**Fecho e checkpoints anteriores, históricos:**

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

**Preparação e checkpoints anteriores, históricos:**

**IMP-022 / 013-video — Test/V-023/U20/G-GUI aprovados; fecho para revisão (2026-12-01T15:08:21Z):**
[Manual pessoal Luis](../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json): sete etapas confirmadas, janela real,
seleção/Stop de A/B/C/D e X, fontes4/4 fechadas, worker/feeder terminados.
[Confirmação posterior separada](../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
«todas as etapas funcionaram e consegui ver os quatro vídeos».
[Test aprovado](../memory-bank/bolts/013-video/test-walkthrough.md) e
[fecho preparado para revisão](../memory-bank/bolts/013-video/closure-review.md).
34 oráculos U01–U19/1686 totais JDK21,0 falhas/erros/skips,29XML, preservados;
fontes74 e JAR98ec54ef…376b85 iguais por hash, sem novo build. Relatório original,
capturas/hashes e negativos intactos; aprovação guardada apenas no novo registo.

Prova com portas controladas; UNWIRED recusa, App/UDP/assembler/tick reservados
a IMP-023. R17 inicial sem causa estabelecida. Fillmore e integração continuam
pendentes; status=in-progress, stages_completed=[plan,implement,test], completed=null.
23 bolts complete,1 in-progress,11 planned; TASK-023/PHASE-05 IN PROGRESS,
PHASE-06/07 TODO. Sem fecho, commits, push ou outro IMP; nenhum gate externo novo.

**Checkpoint anterior de Test, histórico:**

**IMP-022 / 013-video — Test técnico consolidado; gráfico pessoal pendente (2026-12-01T14:53:34Z):**
Implement aprovado, incluindo Q-C-56/U12/U17. [Test](../memory-bank/bolts/013-video/test-walkthrough.md),
[manual gráfico de sete etapas](../memory-bank/bolts/013-video/manual-grafico.md) e
[V-023/U01–U20](../experiments/construction/013-video/test-01/V-023-consolidated.json) preparados.
U01–U19:34 testes PASS; regressão JDK21 aceite1686/0/0/0,29XML reutilizada
após igualdade por hash das74 fontes/POM, sem rebuild. JAR fixado SHA-256
`98ec54ef46b11b7237493c8a67c58b0dc8573ca6e2dca240ac803576fe376b85`.
Quatro binários completos aprovados conferidos por SHA; roteiro automático
passou amostras A/B/C/D e recursos terminados, sem janela nem confirmação humana.
Recusa headless e human sem terminal verificadas, sem sucesso gráfico fictício.

U20/G-GUI/manual pessoal e aprovação Test pendentes. Portas controladas de
intenção/frames explicitadas: sem App/UDP/routing/tick integrado; assembler só
constrói valores Frame de fixture, sem ingress/scheduler da aplicação. UNWIRED
permanece recusa. current_stage=test, stages_completed=[plan,implement],
completed=null.23 bolts complete,1 in-progress,11 planned; TASK-023/PHASE-05
IN PROGRESS, PHASE-06/07 TODO. Fillmore e integração para DONE; sem fecho,
commits, push, outro IMP ou novos gates externos. Negativos/originais/remoções
da demo e causa desconhecida do R17 preservados.

**Checkpoint anterior de Implement, histórico:**

**IMP-022 / 013-video — Implement pendente, cleanup corrigido (2026-12-01T14:32:45Z):**
Desvio Q-C-56/U12/U17 reproduzido no presenter com IOException de leitura e
RuntimeException/Error no dispose: permanecia WAITING e aceitava outro decode.
[Negativo](../experiments/construction/013-video/implement-cleanup-01/negative-01/result.json) preservado, [correção](../memory-bank/bolts/013-video/implementation-walkthrough.md)
limitada a StreamingClient/VideoPlayerTest. Canal limitado de falha de cleanup
preserva primária/cause IOException e secundária verificável; FAILED impede nova
oferta/decode. JPEG inválido com cleanup bem-sucedido continua recuperável.

Foco34/34; [clean verify JDK21 atual](../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json)
1686/0/0/0,29XML (+3 sobre1683,1652 históricos+34 atuais). Os31 oráculos
anteriores e todos os resultados/negativos mantidos; nenhum prazo/asserção
relaxado. VideoPlayer/portas/quotas/configuração/protocolo inalterados.

current_stage=implement, só Plan aceite, completed=null; Implement não aprovado.
U20/G-GUI/manual gráfico humano antes de aprovar Test, V-023 consolidado/Test,
Fillmore/integração pendentes. Sem App/UDP/assembler/tick integrado, sucesso
UNWIRED, fecho, commits, push ou outro IMP.23 bolts complete,1 in-progress,
11 planned; TASK-023/PHASE-05 IN PROGRESS, PHASE-06/07 TODO. R17 inicial sem
causa estabelecida; IMP-021/remoções da demo/negativos preservados, sem novos gates.

**Checkpoint anterior de Implement, histórico:**

**IMP-022 / 013-video — Implement para revisão (2026-12-01T13:32:43Z):**
Plan/Q-C-55 alternativa A/Q-C-56 aprovados; [implementação](../memory-bank/bolts/013-video/implementation-walkthrough.md)
apenas nos três caminhos. Presenter/decoder/vista com portas explícitas,
retirada confirmada, contexto correlacionado, mailboxes limitados e um worker
físico partilhado entre gerações. UNWIRED recusado, sem subscrição/streaming
operacional presumidos. App/UDP/assembler/tick ficam IMP-023, sujeitos a
conferência prévia de contratos/âmbito.

[Regressão final JDK21](../experiments/construction/013-video/implement-01/regression-02/result.json):
clean verify1683/0/0/0,29XML; diferença+31 sobre1652 históricos intactos.
U01–U19 cobertos por31 testes automáticos; U20/V-023 consolidado/G-GUI/manual
gráfico pessoal não executados/pendentes. EDT real em headless não é janela.
Negativo de oráculo e negativo de cleanup da vista preservados separadamente;
shutdown agora exige confirmação da vista além dos recursos/retirada de intenção.

current_stage=implement, só Plan em stages_completed, completed=null; Implement
não aprovado, sem avanço a Test/fecho. História005 planned, TASK-023/PHASE-05
IN PROGRESS, PHASE-06/07 TODO.23 bolts complete,1 in-progress,11 planned.
G-GUI existente/manual humano antes da aprovação Test, revisão final Fillmore
e integração para DONE. Sem novo gate externo, commits/push/outro IMP;
IMP-021/históricos/negativos/remoções da demo e R17 inicial sem causa preservados.

**Checkpoint anterior de Plan, histórico:**

**IMP-022 / 013-video — apenas Plan para revisão (2026-12-01T12:49:07Z):**
Seleção1 inicia o tipo simple-construction-bolt em Plan→Implement→Test.
[Plano](../memory-bank/bolts/013-video/implementation-plan.md), Q-C-55/56 propostas:
fronteira de presenter/player por portas versus composição da aplicação, e
limites/ownership/decode/EDT/shutdown. Inspeção local confirma ficheiros cliente
vazios, play NOT_IMPLEMENTED, entrega UDP local recusada e ausência de ponte
pública de subscrição no OverlayNode. Não presumir contratos/integração existentes.

Três caminhos do ADD preservados, sem ampliar âmbito. Q-C-55 propõe alternativa A:
componentes autónomos com portas explícitas; adaptação App/assembler/owner em
IMP-023 sujeita à conferência própria. Alternativa B exige apresentar ampliação
prévia se for necessária composição da aplicação já em IMP-022. Nada aprovado
ou implementado por inferência. Q-C-56 e U01–U20/V-023 propostos/não executados.

status=in-progress, current_stage=plan, stages_completed=[], completed=null.
23 bolts complete,1 in-progress,11 planned; história005 planned/TASK-023 IN
PROGRESS. PHASE-05 in-progress, PHASE-06/07 TODO. G-GUI existente mantido:
headless não demonstra janela. Sem Java/POM alterados, Maven/testes/GUI,
Implement, commits/push ou outro IMP. IMP-021/negativos/remoções da demo e R17
inicial sem causa estabelecida preservados. Fecho exige regressão JDK21,
manual humano gráfico aplicável antes de aprovar Test, revisão Fillmore e integração;
sem novos gates externos.

**Checkpoint anterior de IMP-021, histórico:**

**IMP-021 / 027-video — DONE (2026-12-01T12:34:39Z):**
Fecho/commits autorizados pelo utilizador. Test/V-022 e manual pessoal de Luis
sete etapas aprovados; revisão final de Waheed desta versão confirmada pelo
utilizador. [Integração local comprovada](../experiments/construction/027-video/integration-01/integration-proof.json)
em main `09e72f3d23b168c934ad6c9359eb612e435b9ee5`. [Fecho](../memory-bank/bolts/027-video/closure-walkthrough.md):
bolt/história complete, implemented=true, TASK-022 DONE; cascata specsmd executada.

V-022/F01–F20:40/40; regressão JDK21 preservada1652/0/0/0,28XML. Fontes/POM73,
JAR fixado e originais/negativos intactos; sem rebuild após aprovação. R17 inicial
continua sem causa estabelecida; nenhuma integração App/player/scheduler ou
reprodução de vídeo é alegada.23 bolts complete,0 in-progress,12 planned.
Unidade005/PHASE-05 IN PROGRESS, PHASE-06/07 TODO; TASK-020 e remoções da demo
preservadas. Sem push, outro IMP iniciado ou gates externos adicionais.

**Checkpoint anterior de preparação de fecho, histórico:**

**IMP-021 / 027-video — Test aprovado; fecho preparado para revisão (2026-12-01T12:24:07Z):**
O utilizador aprovou Test, V-022 e o [manual pessoal de Luis](../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json):
sete etapas confirmadas, exit0, no JAR fixado76c61122…620b96. [Aceitação](../experiments/construction/027-video/test-acceptance-01/acceptance.json)
registada separadamente dos reports originais, que continuam intactos.
[Preparação de fecho](../memory-bank/bolts/027-video/closure-review.md) para revisão;
V-022/F01–F20:40/40 testes, regressão JDK21 preservada1652/0/0/0,28XML.
Nenhum rebuild ou alteração ao código aprovado nesta atualização documental.

Todas as cinco etapas aceites; bolt in-progress, current_stage=test,
completed=null. DONE depende de revisão final de Waheed e integração da versão
revista, ambas pendentes; não há gates externos adicionais. Sem integração
App/player/scheduler alegada; R17 inicial continua sem causa estabelecida.
22 bolts complete,1 in-progress,12 planned; TASK-022/PHASE-05 IN PROGRESS,
PHASE-06/07 TODO. Históricos, negativos, LOCAL-01 e remoções da demo preservados.
Sem fecho, commits, push ou início de outro IMP nesta autorização.

**Checkpoint anterior de preparação de Test, histórico:**

**IMP-021 / 027-video — Test técnico consolidado; manual pessoal pendente (2026-12-01T12:19:41Z):**
Implement aprovado. [Relatório Test](../memory-bank/bolts/027-video/ddd-03-test-report.md)
e [roteiro pessoal](../memory-bank/bolts/027-video/manual-humano.md) preparados.
V-022/F01–F20:20 famílias/40 testes; regressão JDK21 reutilizada por igualdade
por hash das73 fontes/POM:1652/0/0/0,28XML,1612 históricos+40 novos. JAR fixado
SHA-256 `76c61122deef69387e4fcd111d33957ed1139146d0212a7295b48afd71620b96`.
Ensaio automático do roteiro:7/7 etapas, exit0; não substitui manual humano.
Dois negativos do lançador JShell preservados, sem correção de produção.

current_stage=test, Model/Design/ADR/Implement aceites; Test não aprovado,
manual pessoal/Waheed/integração pendentes.22 bolts complete,1 in-progress,
12 planned; TASK-022/PHASE-05 IN PROGRESS, PHASE-06/07 TODO. Código aprovado,
históricos, negativos, remoções da demo e LOCAL-01 preservados; R17 inicial
sem causa estabelecida. Sem fecho/commits/push/outro IMP ou gates externos novos.

**Checkpoint anterior de Implement, histórico:**

**IMP-021 / 027-video — Implement para revisão (2026-11-30T18:54:26Z):**
ADR A01–A06 aprovada; [implementação](../memory-bank/bolts/027-video/implementation-walkthrough.md) apenas
em FrameAssembler.java/FrameAssemblerTest.java. Contexto confiado, janela C,
ring512/MAX, M→D→O, advanceTime/nextDeadline e sink controlado; sem ligação
App/player/scheduler ou alteração de componentes externos. F01–F20 cobertos
por40 testes novos com clock controlado/vetores independentes; malformados pelo
codec real, sem reflexão/Unsafe. Foco40/0/0/0 e clean verify JDK21 com
1652/0/0/0,28 XML; diferença+40 sobre1612 históricos, testes antigos intactos.

current_stage=implement, só Model/Design/ADR aceites; Implement por aprovar,
sem avanço a Test/fecho. V-022 consolidado, manual humano aplicável antes de
aprovar Test, revisão Waheed e integração pendentes.22 bolts complete,
1 in-progress,12 planned; TASK-022/PHASE-05 IN PROGRESS, PHASE-06/07 TODO.
LOCAL-01 permanece resolvido; originais/negativos e R17 inicial sem causa
estabelecida preservados. Sem commits/push/outro IMP ou gates externos novos.

**Checkpoint anterior de ADR, histórico:**

**IMP-021 / 027-video — revisão ADR para aprovação (2026-11-30T18:28:46Z):**
Design aprovado. [A01–A06](../memory-bank/bolts/027-video/adr-review.md) conferidos nas APIs reais;
sem impedimento para a biblioteca nos dois caminhos do ADD. StreamPacket clona
payload em cada acesso; revisão fixa uma cópia por entrada elegível, comparação
por bytes e fronteira tipada/codec. Contexto/tick/nextDeadline/sink são novos
contratos do assembler, sem alegar integração com timer/App/player.

Patch documental autorizado aplicado exatamente nos oito documentos; originais
e ensaios preservados. V-ADD na árvore real saída0/zero erros, validador
inalterado; LOCAL-01 resolvido **após** essa verificação. current_stage=adr,
só Model/Design em stages_completed; história004 planned, TASK-022 IN PROGRESS.
22 bolts complete,1 in-progress,12 planned. F01–F20/V-022 por executar; nenhum
Java/POM/teste alterado ou aplicação/Maven executados. Sem Implement/commits/
push/outro IMP. Regressão JDK21, manual humano aplicável antes de Test, revisão
Waheed e integração mantidos; nenhum gate externo adicional. R17 inicial
continua sem causa estabelecida; TASK-020/remoções da demo preservadas.

**Checkpoint anterior de Design, histórico:**

**IMP-021 / 027-video — Design para revisão (2026-11-30T16:41:23Z):**
Model e Q-C-53/54 aprovados; [Design](../memory-bank/bolts/027-video/ddd-02-technical-design.md) documental,
sem fontes Java lidos/analisados/alterados. Ordem manutenção→drenagem→overflow,
ring terminal512/Long.MAX_VALUE, APIs de contexto/tempo/saída e reentrância.
Expiração sem datagramas exige tick do chamador; nenhum scheduler/ligação
presumidos. Dois caminhos do ADD preservados, sem Implement/commits/push/outroIMP.

current_stage=design, apenas Model concluído; história004 planned.22 bolts
complete,1 in-progress,12 planned. F01–F20/V-022 por executar; TASK-022 IN PROGRESS,
PHASE-05 IN PROGRESS, PHASE-06/07 TODO. LOCAL-01 e negativos preservados;
correção documental proposta separada, não aplicada, V-ADD real não aprovado.
Regressão JDK21, manual humano aplicável antes de Test, revisão Waheed e
integração para fecho, sem gates externos adicionais. R17 causa desconhecida;
remoção da demo e pendências dos fechos anteriores mantidas.

**Checkpoint anterior de Model, histórico:**

**IMP-021 / 027-video — Model para revisão (2026-11-30T16:24:02Z):**
Utilizador selecionou opção1: iniciar027 apenas Model. [Modelo](../memory-bank/bolts/027-video/ddd-01-domain-model.md)
com Q-C-53/54 propostas: ordenação/retenção/overflow e conflitos/finalização/
contexto. Dois caminhos futuros do ADD; sem código lido/analisado/alterado,
Design/ADR/Implement, Java/Maven/testes, commits/push ou outro IMP.
F01–F20/V-022 por executar. V-ADD terminou por erro de parse pré-existente
na história008; **não aprovado**, negativo/diagnóstico preservados (LOCAL-01).

current_stage=model, stages_completed=[], completed=null; história004 planned.
22 bolts complete,1 in-progress,12 planned, segundo os metadados atuais.
TASK-022 IN PROGRESS só em Model; PHASE-05 IN PROGRESS e PHASE-06/07 TODO.
TASK-020 e limitações dos fechos anteriores preservadas. Fecho de027 exige
regressão JDK21/V-022, manual humano aplicável antes de aprovar Test, revisão
Waheed e integração; sem gates externos adicionais. Negativos/remoção da demo
e R17 inicial sem causa estabelecida mantidos.

**Checkpoint anterior, histórico:**

**IMP-019 / 026-video — Test aceite; bolt fechado (2026-11-28T19:55:07Z):**
O utilizador autorizou explicitamente fechar Test/bolt e fazer commit. OpenJDK
21.0.13.1/Maven 3.6.3 confirmou 5/5 testes focados, 150/150 pertinentes e
1599/1599 totais, sem falhas/erros/skips. JaCoCo: bundle 7573/8252 (91,77%);
linhas executáveis adicionadas 673/825 (81,58%). [Bolt](../memory-bank/bolts/026-video/bolt.md)
complete e história 008 complete/implemented=true. TASK-020 e unidade permanecem
em progresso; revisão Denji, manual humano e integração não são alegados como
executados neste checkpoint.

**IMP-019 / 026-video — revisão ADR com impedimento (2026-11-28T15:37:32Z):**
Model/Design e Q-C-48/49 aprovados; A01–A08 conferidos nas APIs reais.
[Revisão](../memory-bank/bolts/026-video/adr-review.md): qualificação anterior ao nó
cabe na composição, mas faltam acesso ao owner, notificações de procura/revogação
e delegação de disponibilidade. Q-C-50 propõe oito caminhos (dois fontes e três
testes adicionais), sem ampliação aplicada. Os três caminhos do ADD mantêm-se.
UNWIRED recusado, sem alegar UDP; cleanup FAILED conservador, prazo global.

current_stage=adr, apenas Model/Design em stages_completed, história008 planned.
20 bolts complete,1 in-progress,14 planned; TASK-020 A/B concluídas, C ADR;
pai/PHASE-05 IN PROGRESS e PHASE-06/07 TODO. Sem Java alterado, aplicações,
Maven ou testes executados; javap apenas para assinaturas locais JDK21.
P01–P20/V-020-C por executar. Sem Implement/commits/push/outro IMP. Regressão
JDK21, manual humano aplicável antes de aprovar Test, Denji e integração para
fecho; nenhum gate externo novo. Negativos/remoção da demo/R17 inicial sem
causa estabelecida preservados;16MiB apenas raster.

**Checkpoint anterior de Design, histórico:**

**IMP-019 / 026-video — Design para revisão (2026-11-28T15:18:50Z):**
Model eQ-C-48/49 aprovados; apenas Design autorizado. [Design](../memory-bank/bolts/026-video/ddd-02-technical-design.md)
com aritmética exata de seq/timeline/cadência, deadlines relativos, retoma sem
burst e revalidação no owner e antes da leitura. W2, coordenador1, filas/heap
limitados, fairness e reservas partilhadas até conclusão física, shutdown global.
Todas as fontes qualificam antes de criar/start com routing; disponibilidade
publicada/retirada no owner real. Contratos de ligação propostos, não APIs
existentes presumidas: conferência A01–A08 emADR antes de qualquer código.

Só três caminhos do ADD. Sem leitura/análise de fontes, Java/testes/Maven,
Implement, commits/push ou outroIMP. P01–P20/V-020-C por executar;current_stage=design,
apenas Model concluído, história008 planned.20 bolts complete,1 in-progress,
14 planned; TASK-020 apenasA/B, C Design; pai/PHASE-05 IN PROGRESS.
Fecho exige regressãoJDK21, manual humano aplicável antes deTest, Denji e
integração;sem gates externos adicionais.16MiB apenas raster; negativos/demo
removida/R17 (causa original desconhecida) e limitações de media preservados.

**Checkpoint anterior de Model, histórico:**


**IMP-019 / 026-video — Model para revisão (2026-11-28T14:54:27Z):**
Iniciado por seleção explícita da opção1. [Modelo](../memory-bank/bolts/026-video/ddd-01-domain-model.md) preparado:
um produtor por stream, procura confirmada, posição/seq/timeline independentes,
cadência sem catch-up, pausa/retoma e EOF/loop, recursos físicos limitados.
Q-C-48/49 propostas de cadência/retoma e qualificação/ownership, por aprovar.
P01–P20/V-020-C não executados; baseline1582 e prova22687 JPEGs são de025,
não resultados deste produtor. current_stage=model, stages_completed=[],
história008 planned;20 bolts complete,1 in-progress,14 planned.

Somente Model/documentação: sem ler/analisar fontes, Java, Maven/testes,
Design/ADR/Implement, commits/push ou outro IMP. Três caminhos futuros do ADD;
sem antecipar UDP/forwarder/player. TASK-020 partesA/B concluídas, C apenasModel;
pai/PHASE-05 IN PROGRESS, PHASE-06/07 TODO. Fecho exige testes/regressãoJDK21,
manual humano aplicável, revisão Denji e integração, sem gates externos novos.
Exceção de delegação de025 não transferida; demo/negativos/R17 preservados.

**Checkpoint anterior, histórico:**


**IMP-018 / 025-video — concluído (2026-11-25T17:11:00Z):**
Leitor local MJPEG entregue e integrado em maine896643; [fecho](../memory-bank/bolts/025-video/closure-walkthrough.md).
1582/0/0/0 conferido, sem rebuild. JAR fixado e22687 frames completos verificados
(hashes,500/5965/8880/7342, comparação por frame, EOF e fecho único da entrada).
Negativo humano preservado; por instrução posterior do utilizador a execução
pessoal foi substituída por delegação em Codex neste fecho, nova run saída0.
Test aceite por essa condição; Denji reviu/aprovou a versão, confirmado pelo
utilizador. V-ADD0 erros, validador/demo/código aprovados preservados.
20 bolts/histórias complete,0 in-progress,15 planned. TASK-020 apenasA/B,
parteC/IMP-019 não iniciada; pai e PHASE-05 IN PROGRESS, PHASE-06/07 TODO.
Sem push;16MiB apenas raster e R17 original sem causa estabelecida.

**Checkpoint anterior, histórico:**


**IMP-018 — Test aceite por condição expressa; integração local a concluir (2026-11-25T17:06:50Z):**
Quatro binários completos com hashes aprovados,500/5965/8880/7342 frames,
cada Frame comparado, EOF/END e fecho único da entrada. [Prova nova](../experiments/construction/025-video/test-02/full-content-consolidation.json).
Sem rebuild: clean verify1582/0/0/0, JAR fixado e V-ADD conferidos pelo utilizador.
Negativo humano preservado (path sem /media, resposta sisim). O utilizador delegou
nova execução em Codex e autorizou commit/fecho se correto; run automática
saída0 satisfaz a condição. Não se afirma manual humano concluído. Denji reviu
e aprovou esta versão, confirmado explicitamente pelo utilizador.
[Autorização](../experiments/construction/025-video/test-02/acceptance-and-review.json).
Código/negativos/remoções da demo preservados; sem push ou IMP-019.
TASK-020 permanece IN PROGRESS atéA/B/C; integração local antes de marcar025 DONE.

**Checkpoint anterior de Test (histórico):**


**IMP-018 / 025-video — Test em curso, prova integral/manual pendentes (2026-11-25T16:50:39Z):**
Implement aprovado; apenas Test autorizado. [Relatório](../memory-bank/bolts/025-video/ddd-03-test-report.md).
Clean verify JDK21: **1582/0/0/0,23 XML,saída0**; novo JAR preservado com
SHA-256 `f9a3cb9cad6166d13e244a772398179731952fd8eb8ff0efe7b16a6f67b9787f`.
45 testes locais M01–M14 passam; V-020-B continua pendente da leitura dos
quatro conteúdos completos pelo novo VideoSource e do manual humano aplicável.
Ponteiros LFS/cache ausente: sem novos resultados integrais de hash/count/EOF/
cleanup; fixtures equivalentes não os substituem. [Manual preparado](../experiments/construction/025-video/manual-instructions.md),
ensaio técnico pendente por media ausente, sem execução humana presumida.

Os seis problemas V-ADD foram resolvidos pelo patch de3 paths explicitamente
autorizado: fences dos dois templates e referências históricas removidas da
demo. [Validação atual](../experiments/construction/025-video/test-01/v-add-after-patch.md):
**zero erros**, sem alterar/enfraquecer o validador nem repor a demo.
Código aprovado, históricos/negativos e limitação R17 preservados;16MiB
apenas raster. Sem pedido de aprovação Test, fecho, commits/push ou IMP-019.
Revisão final Denji e integração pendentes; TASK-020 só apósA/B/C. Sem gates
externos adicionais; PHASE-05 IN PROGRESS, PHASE-06/07 TODO mantidas.

**Checkpoint anterior de Implement (histórico):**


**IMP-018 / 025-video — Implement pendente de revisão (2026-11-25T16:28:55Z):**
ADR e A05/A06 aprovados; implementados apenas VideoSource.java e
VideoSourceTest.java. [Walkthrough](../memory-bank/bolts/025-video/implementation-walkthrough.md): leitura pull de5ASCII+LJPEG,
paths admitidos, JPEG validado, Frame imutável, guardas antes de decode,
cleanup de cada recurso distinto e erro primário preservado. Raster destino
≤16MiB; não é limite da memória total do decoder/JVM.

Verificações de Implement JDK21: **45 novos testes e regressão incremental
1582/0/0/0, 23 XML (1537 históricos +45 novos)**. Negativo inicial de compilação
preservado e corrigido só no teste. M01–M14 exercitados; V-020-B consolidado
e etapa Test pendentes. Os quatro vídeos estão como ponteiros LFS nesta
checkout: não se executou a leitura integral dos22687 JPEGs com o novo leitor.
Dimensões aprovadas verificadas com fixtures independentes e decoder real.

Seis problemas V-ADD continuam pendentes antes do fecho, sem validação
aprovada; remoções da demo preservadas. Sem Test, fecho, commits/push,
configuração/protocolo, pacing/loop/emissão ou outro IMP. Manual humano
aplicável, revisão final Denji e integração continuam por cumprir;
TASK-020 apenas fecha com A/B/C. Sem gates externos adicionais.
19 bolts complete,1 in-progress,15 planned; histórias19 complete,1 in-progress,
15 planned. R17 inicial continua sem causa estabelecida.

**Checkpoint anterior de ADR (histórico):**


**IMP-018 / 025-video — revisão ADR para aprovação (2026-11-25T16:00:22Z):**
Model eDesign/guardas aprovados; apenas revisão ADR autorizada.
[Revisão](../memory-bank/bolts/025-video/adr-review.md) confere fontes e APIs
JDK21 reais:paths,ownership,ImageReader/ImageReadParam,destino ecleanup.
Sem impedimento de API/ampliação identificado;A01–A08 concretizam o Design.
A05/A06 apresentam duas precisões antes de código:retorno nulo/distinto de
ImageReader com destino explícito é falha inesperada,e imagem extra também
exige cleanup (teto conservador6,no ramo anormal). Sem Implement/aprovaçãoADR.
16MiB limitam raster,não heap total;M01–M14/V-020-B continuam por executar.
Seis problemas V-ADD pendentes antes do fecho,validação não aprovada;remoção
da demo preservada. Dois caminhos VideoSource.java/VideoSourceTest.java.
Sem alteração Java,configuração/protocolo,pacing/loop/emissão,commits ou push.
Fecho:regressãoJDK21,manual aplicável,Denji e integração;TASK-020 só apósA/B/C.
19 bolts complete,1 in-progress,15 planned;nenhum novo gate externo.

**Checkpoint anterior de Design (histórico):**


**IMP-018 / 025-video — Design para revisão (2026-11-25T15:46:47Z):**
Model eIMP-018-LOCAL-01/02 aprovados; apenas Design autorizado.
[Design](../memory-bank/bolts/025-video/ddd-02-technical-design.md): API pull/síncrona,ownership/fecho/erro primário,
zero progresso com falha imediata e limites4096×4096/4194304pixels antes
de decode. Raster de destino≤16MiB;compatível com os22687 registos da
auditoria anterior (A384×288,B/C/D640×360),sem novo decode ou teste.
M01–M14/V-020-B continuam por executar. Dois caminhos VideoSource.java/
VideoSourceTest.java,sem configuração/protocolo,pacing,loop ou emissão.
[Seis pendências V-ADD](../experiments/construction/025-video/design-01/v-add-pendencias.md)
a resolver antes do fecho;validação não aprovada. Remoções da demo preservadas.
19 bolts complete,1 in-progress,15 planned;apenas Model concluído.
Sem leitura/análise/alteração de fontes,Implement,Java/Maven,commits ou push.
Fecho exige testes/regressãoJDK21,manual humano aplicável,Denji e integração.
TASK-020 só fecha apósA/B/C;sem gates externos adicionais.

**Checkpoint anterior de Model (histórico):**


**IMP-018 / 025-video — Model para revisão (2026-11-25T15:32:21Z):**
iniciado por instrução do utilizador após009-arvores/011-video complete.
[Modelo](../memory-bank/bolts/025-video/ddd-01-domain-model.md): leitor sequencial
5ASCII+LJPEG,limites,EOF/erro terminal,fecho e isolamento; propostas locais01/02
por aprovar. M01–M14/V-020-B por executar. Nenhuma etapa aprovada;sem leitura/
análise de fontes,Java,Maven,Design/ADR/Implement/Test,commits ou push.
Totais atuais:19 bolts complete,1 in-progress,15 planned;histórias19 complete/
16 planned. TASK-020 pai e PHASE-05 continuam IN PROGRESS,PHASE-06/07 TODO.
LOCAL-03 sem cópia runtime,LOCAL-04/G-MEDIA-DISTRIBUTION permanecem pendentes
como antes;sem gates externos adicionais. Remoções locais da demo preservadas.

**Reconciliação anterior (histórico):**


Estado reconciliado em 2026-11-22T23:10:04Z: **024-arvores/IMP-014 e 009-arvores/IMP-015 complete; TASK-017/018 DONE**, com V-017/S01–S18 e V-018 executadas. Manual humano e Test aprovados; revisão final de Waheed das duas versões confirmada pelo utilizador. Integração em main comprovada pelos PRs #5 (ce76726) e #6 (1ee8db6). Regressão atual JDK21: **1459/0/0/0, 21 XML**. PHASE-04/unidade004 **DONE/complete**, com coordenação de Fillmore e revisão dos três membros confirmadas pelo utilizador. Total: **17 bolts complete, 0 in-progress, 18 planned**; nenhum novo IMP iniciado. Negativos e hashes preservados. R17 inicial continua sem causa estabelecida; a integração com métricas controladas não demonstra a sua causa. G-ASSESSMENTS mantém a pendência de informação docente sobre data/conteúdo; o marco técnico concluído não prova avaliação ou submissão externa. [Evidência e proveniência das confirmações](../experiments/construction/024-arvores/closure-reconciliation-01/README.md).

## Histórico de preparação e execução

Arquitetura normativa: [add.md](../add.md). Requisitos: [specs.md](../specs.md).
Respostas 1A/2A/3B/4A incorporadas. Sete unidades, 35 tarefas IMP/histórias/bolts, incluindo EXTRA-01;
18 IDs antigos mantidos e 15 acrescentados. Na preparação nenhum bolt estava
iniciado. Estado Construction atual: IMP-001/001-base-validada complete em
2026-11-03T21:56:48Z, após revisão e integração em main; 019-overlay/IMP-002
complete em 2026-11-04T10:33:12Z, com [fecho concluído](../memory-bank/bolts/019-overlay/closure-walkthrough.md).
G-REVIEW-032 cumprido: revisão final por Luis e versão revista integrada em main.
002-overlay/IMP-003 com Model aprovado em 2026-11-04T10:50:52Z/Q-C-04;
[Design preparado para revisão](../memory-bank/bolts/002-overlay/ddd-02-technical-design.md) em 2026-11-04T11:04:53Z.
Design aprovado em 2026-11-04T11:25:40Z, incluindo requestClose; autorizada apenas ADR,
[revisão preparada](../memory-bank/bolts/002-overlay/adr-review.md) em 2026-11-04T11:29:33Z.
ADR aprovada em 2026-11-04T11:37:45Z; apenas Implement autorizado, com [walkthrough](../memory-bank/bolts/002-overlay/implementation-walkthrough.md)
preparado em 2026-11-04T12:08:01Z. 856 testes incrementais aprovados; cinco ficheiros +1226/−35.
Implement aprovado em 2026-11-04T12:18:01Z; apenas Test autorizado, [relatório preparado](../memory-bank/bolts/002-overlay/ddd-03-test-report.md)
em 2026-11-04T12:29:39Z: clean verify com 856 testes e manual Codex/34 checks, saídas 0.
V-006/M01–M18 executados. Test aprovado e concluído, com registo em 2026-11-04T14:05:14Z,
incluindo repetição pessoal por Luis em 2026-11-04T13:58:36Z–13:58:38Z, 34 checks/
MANUAL_PASS/JAVA_EXIT=0, mesmo JAR. [Fecho concluído](../memory-bank/bolts/002-overlay/closure-walkthrough.md)
em 2026-11-04T14:18:23Z: revisão final atribuída a Waheed confirmada pelo utilizador,
registada em 2026-11-04T14:18:23Z; versão revista 03345e9e1ab56ec04302676cca6fce32d168223d integrada em main.
002-overlay/história complete, implemented=true, TASK-006 DONE. Unidade continua in-progress.
003-overlay/IMP-004 iniciado em 2026-11-10T14:01:42Z, apenas Model por seleção explícita.
[Modelo para revisão](../memory-bank/bolts/003-overlay/ddd-01-domain-model.md) preparado em 2026-11-10T14:11:43Z:
155 hashes preservados e M01–M22/V-007 planeados. Nenhuma execução Java nova;
parar antes de Design/ADR/Implement/Test. Revisão final atribuída a Denji e
integração exigidas antes de DONE. Os restantes 29 bolts permanecem planned. [Fecho e prova](../memory-bank/bolts/001-base-validada/closure-walkthrough.md).

## Ordem de execução

| Ordem/IMP | Bolt | Origem | Tamanho | Dependências de bolt |
|---|---|---|---|---|
| IMP-001 | [001-base-validada](../memory-bank/bolts/001-base-validada/bolt.md) | TASK-001, TASK-002, TASK-003, TASK-004, TASK-005 | S | nenhuma |
| IMP-002 | [019-overlay](../memory-bank/bolts/019-overlay/bolt.md) | TASK-032 | M | 001-base-validada |
| IMP-003 | [002-overlay](../memory-bank/bolts/002-overlay/bolt.md) | TASK-006 | M | 001-base-validada, 019-overlay |
| IMP-004 | [003-overlay](../memory-bank/bolts/003-overlay/bolt.md) | TASK-007 | M | 001-base-validada, 002-overlay |
| IMP-005 | [020-overlay](../memory-bank/bolts/020-overlay/bolt.md) | TASK-008 | M | 001-base-validada, 003-overlay, 019-overlay |
| IMP-006 | [004-overlay](../memory-bank/bolts/004-overlay/bolt.md) | TASK-009 | S | 001-base-validada, 020-overlay |
| IMP-034 (extra A) | [034-overlay-extra](../memory-bank/bolts/034-overlay-extra/bolt.md) | TASK-033 | M | 004-overlay |
| IMP-035 (extra B) | [035-overlay-extra](../memory-bank/bolts/035-overlay-extra/bolt.md) | TASK-034 | M | 034-overlay-extra |
| IMP-036 (correção pós-fecho) | [036-overlay](../memory-bank/bolts/036-overlay/bolt.md) | [TASK-035](tasks/PHASE-02/TASK-035.md) | M | 035-overlay-extra |
| IMP-007 | [005-rotas](../memory-bank/bolts/005-rotas/bolt.md) | TASK-010 | M | 004-overlay, 035-overlay-extra |
| IMP-008 | [021-rotas](../memory-bank/bolts/021-rotas/bolt.md) | TASK-011 | M | 004-overlay, 005-rotas |
| IMP-009 | [006-rotas](../memory-bank/bolts/006-rotas/bolt.md) | TASK-012 | M | 004-overlay, 021-rotas |
| IMP-010 | [022-rotas](../memory-bank/bolts/022-rotas/bolt.md) | TASK-013 | S | 004-overlay, 006-rotas, 020-overlay |
| IMP-011 | [007-arvores](../memory-bank/bolts/007-arvores/bolt.md) | TASK-014 | M | 022-rotas |
| IMP-012 | [023-arvores](../memory-bank/bolts/023-arvores/bolt.md) | TASK-015 | M | 007-arvores, 022-rotas |
| IMP-013 | [008-arvores](../memory-bank/bolts/008-arvores/bolt.md) | TASK-016 | M | 022-rotas, 023-arvores |
| IMP-014 | [024-arvores](../memory-bank/bolts/024-arvores/bolt.md) | TASK-017 | M | 008-arvores, 022-rotas |
| IMP-015 | [009-arvores](../memory-bank/bolts/009-arvores/bolt.md) | TASK-018 | S | 022-rotas, 024-arvores |
| IMP-016 | [010-video](../memory-bank/bolts/010-video/bolt.md) | TASK-019 | M | 009-arvores |
| IMP-017 | [011-video](../memory-bank/bolts/011-video/bolt.md) | TASK-020/A | M | 009-arvores, 010-video |
| IMP-018 | [025-video](../memory-bank/bolts/025-video/bolt.md) | TASK-020/B | M | 009-arvores, 011-video |
| IMP-019 | [026-video](../memory-bank/bolts/026-video/bolt.md) | TASK-020/C | M | 009-arvores, 025-video |
| IMP-020 | [012-video](../memory-bank/bolts/012-video/bolt.md) | TASK-021 | M | 009-arvores, 010-video |
| IMP-021 | [027-video](../memory-bank/bolts/027-video/bolt.md) | TASK-022 | M | 009-arvores, 012-video |
| IMP-022 | [013-video](../memory-bank/bolts/013-video/bolt.md) | TASK-023 | M | 009-arvores, 027-video |
| IMP-023 | [028-video](../memory-bank/bolts/028-video/bolt.md) | TASK-024 | M | 009-arvores, 013-video, 026-video |
| IMP-024 | [014-core](../memory-bank/bolts/014-core/bolt.md) | TASK-025/A | M | 028-video |
| IMP-025 | [029-core](../memory-bank/bolts/029-core/bolt.md) | TASK-025/B | M | 014-core, 028-video |
| IMP-026 | [015-core](../memory-bank/bolts/015-core/bolt.md) | TASK-026/A | M | 028-video, 029-core, 036-overlay |
| IMP-027 | [030-core](../memory-bank/bolts/030-core/bolt.md) | TASK-026/B | M | 015-core, 028-video |
| IMP-028 | [016-core](../memory-bank/bolts/016-core/bolt.md) | TASK-027 | M | 028-video, 030-core |
| IMP-029 | [031-core](../memory-bank/bolts/031-core/bolt.md) | TASK-028 | M | 016-core, 028-video |
| IMP-030 | [017-entrega](../memory-bank/bolts/017-entrega/bolt.md) | TASK-029 | M | 031-core |
| IMP-031 | [018-entrega](../memory-bank/bolts/018-entrega/bolt.md) | TASK-030 | M | 017-entrega, 031-core |
| IMP-032 | [032-entrega](../memory-bank/bolts/032-entrega/bolt.md) | TASK-031/A | S | 018-entrega, 031-core |
| IMP-033 | [033-entrega](../memory-bank/bolts/033-entrega/bolt.md) | TASK-031/B | S | 031-core, 032-entrega |

Um IMP por bolt; os critérios/ficheiros/testes estão no ADD secção 8. Não ordenar
bolts/TASK numericamente. TASK-032 vem antes de TASK-006. Pais 020/025/026/031
só fecham após todas as partes, revisão e integração exigidas.

## Iniciar quando solicitado

```text
/specsmd-construction-agent --unit="001-base-validada" --bolt-id="001-base-validada"
```

Depois da base, o primeiro código novo é 019-overlay/TASK-032.

## Verificação documental

```sh
python3 scripts/validate-planning.py
```

O --check-snapshot compara a identidade das fontes no último snapshot, não restaura
estado antigo após execução legítima. Testes Java, GUI e CORE são provas separadas.
3B: UDP-only com TCP saudável é limitação; 4A: sem CI/linter/limiar percentual novos.

## Entradas de revisão

- [ADD e matriz normativa](../add.md).
- [Especificação](../specs.md).
- [Índice de histórias](../memory-bank/story-index.md).
- [Validação](../experiments/inception-planning-validation.md).

Ajuste do Model 003-overlay preparado em 2026-11-10T14:24:46Z: ERROR (17) explícito por fase,
M02/M07/M11 ampliados e Q-C-05 pendente de decisão. Model ainda não aprovado;
Design/ADR/Implement/Test não iniciados, sem código ou provas Java novos.

Continuação 003-overlay em 2026-11-10T15:00:14Z: Model revisto/Q-C-05 aprovados em 2026-11-10T14:48:50Z,
[Design preparado para revisão](../memory-bank/bolts/003-overlay/ddd-02-technical-design.md).
Apenas Model em stages_completed; current_stage=design, completed=null. D01–D22
previstos, V-007 NÃO EXECUTADO; sem Java/teste/build/commit/push ou início de outro IMP.
Revisão final por Denji e integração continuam exigidas; parar antes de ADR.

Continuação 003-overlay em 2026-11-10T15:20:09Z: Design/Q-C-06 aprovados em 2026-11-10T15:13:50Z;
[revisão ADR para validação](../memory-bank/bolts/003-overlay/adr-review.md). Sem divergência material
identificada no desenho; nenhuma ADR nova criada. Apenas Model/Design em
stages_completed, current_stage=adr. D01–D22 mantidos e por executar, sem Java.
Revisão final/integração antes de DONE; parar antes de Implement/Test.

## Fecho anterior — IMP-004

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

## IMP-005 — Implement aprovado; Test para revisão

Aprovação de Implement registada em 2026-11-10T22:05:26Z. O [relatório de Test](../memory-bank/bolts/020-overlay/test-walkthrough.md)
consolida V-008, clean verify (981 testes, zero falhas/erros/ignorados), o manual
de Luis e a verificação complementar do agente, com as sondagens preliminares
preservadas. Test aguarda aprovação. A revisão final de Waheed e a integração
da versão revista continuam pendentes.

## Ordem revista — extra antes de 005-rotas

004-overlay → 034-overlay-extra → 035-overlay-extra → 005-rotas. O último está bloqueado até
o extra estar concluído e integrado. [Model](../memory-bank/bolts/034-overlay-extra/ddd-01-domain-model.md).

## Revisão atual do IMP-034 — migração TCP v2

Registo de 2026-11-11T17:47:08Z. Decisão explícita: TCP exclusivamente v2 em bootstrap,
handshake, mensagens normais e descoberta; um contrato/codec, 18 tipos explícitos,
código 3 rejeitado, sem runtime v1/fallback. Arquivo v1 e fixtures v2 independentes
preparados; migração dos testes justificada com garantias preservadas. Bootstrap
continua só inicial, UDP OTT1 inalterado, descoberta obrigatória e isolamento por
peer/CLI saudável mantidos; cache/TTL/proveniência/shutdown conservados.
IMP-034 aprende, IMP-035 repara depois. Design/ADR-034/âmbito para aprovação;
Implement suspenso, sem execução Java, commits, push ou outro IMP.

## Aprovação e retoma de Implement — TCP v2

Registo de 2026-11-11T17:55:50Z; instante do registo, não data atribuída à mensagem humana.
O utilizador aprovou explicitamente Design revisto, ADR-034, âmbito dos 29
caminhos e migração justificada dos testes/recursos para TCP exclusivamente v2.
ADR-034 Aceite: substitui o contrato TCP v1 e as propostas OTD1/mista/ativação
opcional afetadas; v1/fixtures ficam arquivados, UDP OTT1 permanece inalterado.
G-EXTRA-ADR satisfeito para IMP-034; formalizada revisão ADR e retoma apenas
Implement. Um contrato/codec v2 no bootstrap e vizinhos, descoberta obrigatória,
com framing/caps/identidade/unicidade/FIFO/flush/isolamento/shutdown e cache/TTL/
proveniência preservados. Testes incrementais com logs reais autorizados.
Parar para revisão de Implement antes de Test/fecho; V-033, regressão atual,
manual, revisão humana e integração continuam exigidos. IMP-035 mantém checkpoint
próprio; sem commits/push ou início de outro IMP.

## IMP-034 — Implement pronto para revisão

Registo de 2026-11-11T18:57:34Z. ADR-034 Aceite e G-EXTRA-ADR satisfeito apenas para IMP-034.
Controlo TCP exclusivamente v2 implementado no bootstrap, handshake, mensagens
normais e descoberta obrigatória; um codec/FIFO/writer, sem canal OTD1/runtime
v1 ou fallback. Cache/TTL/proveniência, isolamento e shutdown preservados.
Conjunto incremental JDK 21: 1062 testes, zero falhas/erros; inclui TCP local e
JVM da CLI. Corrigida a corrida descoberta/shutdown detetada por teste existente,
com novo oráculo controlado; falhas/sondagens anteriores mantidas.
66 fixtures operacionais (50 TCP v2 independentes e 16 UDP intactas); arquivo
v1 de 45 fixtures verificado separadamente. Ver walkthrough do bolt para logs,
XML, hashes, diff e mapa D01–D12; não confundir teste incremental com clean verify.
Pendente aprovação humana de Implement antes de Test. V-033 completo, clean
verify/regressão atual, manual reproduzido, revisão final e integração continuam
necessários para fecho. Sem commits/push ou outro IMP; IMP-035 continua planeado.

## Estado atual — IMP-034 em Test para repetição humana

Registo de 2026-11-11T19:31:01Z. Implement aprovado; clean verify JDK 21 executado
com 1065 testes, zero falhas/erros/skips. Manual Codex: 53 CHECK_PASS,
MANUAL_PASS, saída Java 0, incluindo TTL real. [Relatório/evidência](../memory-bank/bolts/034-overlay-extra/ddd-03-test-report.md).
Repetição pessoal de Luis, aprovação de Test, revisão final e integração
pendentes. Bolt/história/unidade in-progress, sem DONE/commits/push/IMP-035.

## IMP-034 — fecho integrado

2026-11-11T19:45:51Z: V-033 executado (1065 testes), manual humano Luis/53 checks/saída 0 e Test aceites; revisão técnica final do validador concluída. Versão f650be02f2af10b95328f5b50c3d6941e2e75c15 integrada em main local antes do fecho. TASK-033/bolt/história DONE/complete; Q-C-19 retira arquivos TCP v1, preservando testes operacionais v2 e UDP OTT1. [Fecho](../memory-bank/bolts/034-overlay-extra/closure-walkthrough.md). Sem push. IMP-035 mantém planned e gate próprio; REQ-025 e unidade/fase continuam em curso.

## IMP-035 — Model para revisão

Registo de 2026-11-11T22:22:21Z. Apenas Model iniciado por autorização do utilizador.
Pré-requisito IMP-034 complete e integrado localmente na base 22622c1.
Q-C-20: reparação autónoma só ao ficar isolado (zero ACTIVE), atendimento
possível por peer saudável. Descoberta obrigatória/TCP v2, sem modo opcional.
[Model e M01–M18 propostos](../memory-bank/bolts/035-overlay-extra/ddd-01-domain-model.md). G-EXTRA-ADR próprio pendente: contrato
de intenção/admissão e eventual âmbito adicional exigem revisão antes de código.
Model não aprovado; V-034 não executado, sem Java/Maven/manual/commits/push.
Parar antes de Design. Unidade/REQ-025/extra continuam em curso; 005-rotas não iniciado.

## IMP-035 — Model aprovado; Design para revisão

Registo de 2026-11-11T22:41:27Z. O utilizador aprovou Model e clarificou que o destino
pode estabelecer a ligação pedida pelo isolado, conservando sessões saudáveis.
[Design proposto/Q-C-21](../memory-bank/bolts/035-overlay-extra/ddd-02-technical-design.md) concretiza intenção/admissão unilateral,
permissões anteriores às falhas, promoção/retorno pelo menor ID, limites e
D01–D24. Âmbito8→30 e minuta para futuraADR-035 ainda propostos; o contrato
integrado/206 hashes de Projeto/JAR continuam intactos.
Só Model concluído, current_stage=design. Gate próprio, Design/ADR/Implement/
V-034/manual/revisão final/integração pendentes. Sem Java/Maven/commits/push.

## IMP-035 — Design direto simplificado para revisão

Registo de 2026-11-11T23:17:55Z. Revisão pedida pelo utilizador: isolado inicia e completa
na mesma ligação mesmo com ID maior, sem retorno. [Design/Q-C-22](../memory-bank/bolts/035-overlay-extra/ddd-02-technical-design.md)
propõe um tipo20/ACK6, admissão cooperativa sem permissões/registry e eleição
do menor originator só entre saídas pendentes; ACTIVE nunca substituída.
Âmbito8→21/ADR-035/contratos ainda propostos; versão anterior preservada nas
evidências. Só Model concluído; nenhum Java/Maven/V-034/Implement/Test/commit/push.

## IMP-035 — revisão ADR para aprovação antes de Implement

Registo de 2026-11-11T23:28:20Z. Model/Design concluídos; Design revisto, Q-C-22/
política cooperativa e21 caminhos aprovados explicitamente. [RevisãoADR](../memory-bank/bolts/035-overlay-extra/adr-review.md)
formaliza ADR-035 Proposta e substituição parcial019/033/034, mesma ligação e
ACTIVE preservada. APIs reais conferidas sem alteração de fontes.
Só revisão ADR autorizada; aprovação formalADR/G-EXTRA-ADR ainda pendentes.
V-034/regressão/manual humano com mortes reais/revisão final/integração obrigatórios.
Sem Implement/Test/fecho/commits/push/outro IMP.

## IMP-035 — Implement para revisão antes de Test

Registo de 2026-11-12T00:04:01Z. Revisão ADR/ADR-035/substituição parcial019/033/034 aprovadas
explicitamente; ADR-035 Aceite e G-EXTRA-ADR satisfeito para IMP-035.
[Walkthrough, mapa D01–D20 e evidência incremental](../memory-bank/bolts/035-overlay-extra/implementation-walkthrough.md).
Reparação20/6 no mesmo TCP v2, candidatos aprendidos, menor originator só pendente,
ACTIVE preservada e quotas existentes. 78 fixtures operacionais, snapshots/UDP intactos.
Sem clean verify ou manual humano de mortes reais nesta etapa; V-034 completo,
regressão, revisão final e integração pendentes. Não marcar DONE nem iniciar Test.
Sem commits, push ou outro IMP; 005-rotas continua bloqueado.

## IMP-035 — Test à espera de repetição humana

Registo 2026-11-12T00:39:35Z. Implement aprovado; [Test](<../memory-bank/bolts/035-overlay-extra/ddd-03-test-report.md>) executou clean verify
JDK21/1113 testes sem falhas e preservou11 XML/JAR novo. Manual Codex68
CHECK_PASS/MANUAL_PASS: JVM por nó, mortes SIGKILL sequenciais, bootstrap
parado, S–C/R1–C únicos, sobreviventes originais e S–R1 preservada. Duas tentativas
incompletas mantidas. Execução pessoal de Luis/aprovação de Test/revisão final/
integração pendentes. Sem DONE/commits/push ou início de outro IMP.

## IMP-035 — Test aprovado; integração autorizada

Registo 2026-11-12T10:35:23Z. Luis aprovou Test/1113 e o manual humano20261112T102931Z-pr_nynth:
66 CHECK_PASS/MANUAL_PASS, passed=true/no_processes_pending=true. Execução
humana anterior preservada; nenhuma repetição. Cinco etapas concluídas.
[Resumo para revisão humana final](<../memory-bank/bolts/035-overlay-extra/final-review-summary.md>). Commit/main autorizados;
revisão humana final da implementação e fecho pendentes. Bolt/história/unidade
continuam in-progress, sem implemented=true/DONE ou início de005-rotas.

Integração local comprovada:15efdf280b97327cfdc73e9040b9dfed4d4a5658 em main.
Test aprovado; revisão humana final da implementação/fecho pendentes.

## IMP-035 e PHASE-02 concluídos

Registo 2026-11-12T10:46:24Z. Aceitação explícita de fecho pelo utilizador após Test1113/
manual Luis66 e versão integrada em mainff0ef0b. [Fecho e evidência](<../memory-bank/bolts/035-overlay-extra/closure-walkthrough.md>).
Bolt/história/unidade002-overlay complete; TASK-034 e PHASE-02 DONE no âmbito
de controlo incluindo EXTRA-01. Oito bolts complete no projeto;27 planned.
005-rotas desimpedido e planned, sem início. Continuidade de vídeo nas novas
arestas fica para routing/streaming; projeto/intent não concluídos.


## IMP-007 / 005-rotas / TASK-010 — fecho documental autorizado

Registo 2026-11-12T22:37:24Z. Integração local comprovada em main: f9905038c614612b6f2798d4eca46dd72934743f;
348 caminhos/hashes conferidos e V-ADD0 na cópia extraída do commit. Evidência
posterior incluída neste fecho em experiments/construction/005-rotas/integration-proof/,
integration-proof.json e integration-proof.md, preservada byte a byte.
Clean verify1176/0falhas/0erros/0ignorados, manual humano Francisco execução02
com limites documentados, revisão final Fillmore incluindo Q-C-25 e integração
cumpridos. Fecho explicitamente autorizado pelo utilizador: bolt/história
complete, implemented=true, TASK-010 DONE. Unidade003-rotas e PHASE-03 mantêm
in-progress;26 outros bolts planned, nenhum novo IMP iniciado. Código/JAR/logs
intactos; Q-C-23/24 e os dois patches Q-C-25 preservados. Sem Java/push/entrega.
Históricos de pendências acima descrevem os checkpoints anteriores; estado atual
neste fecho e em closure-walkthrough.md. V-ADD documental novo, sem repetir Maven
ou o manual. Commit local limitado a documentação e evidência autorizadas.


## IMP-010 — Plan preparado, aprovação pendente

Registo 2026-11-14T16:16:15Z. Base operacional9144707, main, entrada limpa. Dependências
IMP-006/004-overlay, IMP-009/006-rotas e IMP-005/020-overlay complete;
unidade002-overlay complete. Apenas Plan do bolt Simple022-rotas iniciado,
current_stage=plan, stages_completed=[], completed=null.
Plan define APIs, consulta por salto/alternativas, correlação por Session completa,
visited/TTL/erros/prazos, reservas físicas, ownership e shutdown global.
Q-C-32(composição mínima em OverlayNode) e Q-C-33(detalhes/limites) abertas;
nenhum alargamento ou nova decisão aprovado. V-013/T01–T18 apenas propostos;
nenhum Java/Maven/teste de rede/manual executado nesta etapa.
Plan por aprovar; Implement/Test não iniciados, sem staging/commits/push.
Unidade003-rotas/PHASE-03 continuam em progresso; incrementos fechados intactos.
Manual humano, regressão, revisão final atribuída a Fillmore e integração futuros;
sem gates externos adicionais. Evidência em experiments/construction/022-rotas/.


## IMP-010 — interfaces/tipos e testes inicialmente vermelhos

Registo 2026-11-14T16:29:16Z. Plan e Q-C-32/33 opção1 aprovados; quatro caminhos autorizados,
OverlayNode exclusivamente fachada mínima. Apenas interfaces/stubs/tipos/testes:
13 selecionados,2 passam/11 falham por asserção/0 erros/0 ignorados, exit1 esperado;
compilação concluída, sem comportamentos. Algumas asserções ainda bloqueadas
pelo stub; V-013/T01–T18 integral e integração real não executados.
current_stage=implement; só Plan concluído. Parar antes dos comportamentos.
Test/regressão atual/manual humano/revisão final Fillmore/integração pendentes;
sem gates externos adicionais. Nenhum staging/commit/push/fecho ou outro IMP.
Evidência: experiments/construction/022-rotas/implement-interfaces/.


## IMP-010 — comportamentos de Implement para aprovação

Registo 2026-11-14T17:19:49Z. Utilizador autorizou comportamentos nos quatro caminhos Q-C-32/33
aprovados. Implement preparado; regressão final1296/0falhas/0erros/0ignorados,
17 XML frescos,40 novos testes e1256 históricos byte preservados. CLI/TCP reais,
limites/clock/callbacks/shutdown/ausência de subscrição e vídeo observados no
âmbito dos testes. Falha transitória do teste histórico de saída bloqueada na
regressão02 preservada; repetição isolada e regressão03 passaram sem alterações,
causa não estabelecida. Sem clean verify/JAR novo/manual humano nesta etapa.
current_stage=implement; só Plan concluído, Implement por aprovar, Test não iniciado.
V-013/T01–T18 consolidação formal, clean verify/manual humano, revisão final
Fillmore e integração pendentes; sem gates externos adicionais. target/ separado.
Sem staging/commit/push/fecho ou outro IMP. Evidência:
experiments/construction/022-rotas/implement-behavior/regression-03/result.json.
Walkthrough: memory-bank/bolts/022-rotas/implementation-walkthrough.md.


## IMP-010 — Test técnico executado, manual humano pendente

Registo 2026-11-14T17:45:23Z. Implement aprovado pelo utilizador; apenas Test autorizado.
clean verify em Projeto/:1296 testes/0falhas/0erros/0ignorados,17XML novos;
JAR436556bytes,SHA2565f51dddc6482496f18c772f414788995ae53706511601712c3d0babcd1f5fe52.
40 oráculos de trace/1256 históricos executados; V-013/T01–T18 consolidados
tecnicamente com CLI/TCP reais,limites,ausência de11–14/vídeo no intervalo
observado e shutdown físico. Código/POM aprovados intactos; target/ separado.
Falha histórica m13 em Implement preservada sem causa estabelecida; não
reapareceu no clean verify,sem aumentar prazos ou enfraquecer testes.
Roteiro humano pronto; ensaio kind=agent34checks separado e não conta como
manual humano. Primeira cena do auxiliar corrigida após reparação legítima C–S,
sem mudar código/JAR. current_stage=test; só Plan/Implement concluídos.
Test por aprovar até manual humano; depois revisão final Fillmore/integração.
Sem gates externos adicionais,staging/commits/push/fecho ou outro IMP.
Relatório: memory-bank/bolts/022-rotas/test-walkthrough.md.
Evidência: experiments/construction/022-rotas/test-build-01/result.json.


## IMP-010 — pausa da validação e WIP autorizado

Registo 2026-11-14T17:53:17Z. Utilizador interrompeu a validação e autorizou commit WIP local
limitado ao incremento/documentação/evidência,sem target/ ou alterações alheias.
Plan/Implement aprovados; Test técnico1296/0/0/0,JAR/hash preservados.
Manual humano e aprovação Test pendentes; ensaios agent/parciais preservados e
não substituem execução humana. Falha histórica sem causa estabelecida mantém-se.
current_stage=test,status=in-progress,completed=null; só Plan/Implement concluídos.
TASK-013/história/unidade/fase em progresso; sem implemented=true/DONE/complete.
Sem push/revisão final presumida/integração final/novo IMP. Retoma:
experiments/construction/022-rotas/RESUME.md.

## IMP-023 — I24/Q-C-58 corrigido; regressão pendente (2026-12-02T16:34:25Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md) e [evidência nova](../experiments/construction/028-video/implement-budget-01/diagnosis.md).
Apenas ClientRuntime.java, OttApplication.java e ClientRuntimeTest.java mudaram
nesta correção. Zero é consulta sem espera,com prova física; o saldo esgotado
não chega à API positiva do presenter. App conserva o prazo original e o erro
primário e sinaliza os outros recursos mesmo após falha/timeout do cliente.
Retirada confirmada,limites,asserções/prazos históricos e Q-C-59 preservados.

Negativo6/5/0/0 preservado; sete novos oráculos verdes,ClientRuntimeTest26/26.
[Testes pertinentes](../experiments/construction/028-video/implement-budget-01/pertinent-01/result.json):92/0/0/0 em seis classes.
[Clean verify JDK21 atual](../experiments/construction/028-video/implement-budget-01/regression-01/result.json):1716 testes,1 falha,
0 erros/skips,33XML;79 fontes/POM por hash. Falha histórica em StreamForwarderTest,
sent esperado1/observado0. Não é regressão aprovada e não produziu novo JAR.
O1709/0/0/0 e o artefacto anterior continuam históricos,preservados.

[Diagnóstico controlado](../experiments/construction/028-video/implement-budget-01/forwarder-diagnostic-01/result.json) prova a janela
senderCount=1 antes de sent=1; não existe trace do interleaving original.
[Patch exclusivo proposto](../experiments/construction/028-video/implement-budget-01/forwarder-proposal/resolution.patch) passou
apply--check e apenas alinha a condição de espera com a métrica verificada,
conservando todas as asserções,50×10ms e timeout15s. Teste fora dos nove caminhos;
patch por aplicar/autorizar. Não houve repetição até verde ou correção fora do âmbito.

Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
I23/G-GUI humano,TASK-020/LOCAL-01,revisão final Waheed e integração pendentes;
R17 histórico sem causa conhecida. Sem Test,fecho,commits,push,outro IMP ou
novo gate externo. Testes/manuais/negativos e evidências anteriores preservados.

## IMP-023 — exceção de espera aplicada; Implement para revisão (2026-12-02T17:12:56Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md) e [evidência nova](../experiments/construction/028-video/implement-forwarder-01/README.md).
Décimo caminho StreamForwarderTest.java registado antes da aplicação;
exclusivamente o patch autorizado. Produção,outros testes,asserções,50×10ms e
timeout15s intactos. I24/Q-C-58 preservado: consulta zero/prova física,prazo
original,cleanup dos restantes recursos após falha/timeout e erro primário.

[Teste afetado](../experiments/construction/028-video/implement-forwarder-01/affected-01/result.json):1/1;
[classe](../experiments/construction/028-video/implement-forwarder-01/class-01/result.json):6/6.
[Clean verify JDK21 novo](../experiments/construction/028-video/implement-forwarder-01/regression-01/result.json):1716/0/0/0,33XML,
1686 históricos+30 novos;79 fontes/POM por hash. Sem casos acrescentados/removidos
neste patch. JAR deste build:753780bytes,SHA-256
`cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f`. JAR só copiado depois do build exit0.

Negativos6/5/0/0,I09/regressão1716/1/0/0,1708/3/0/0 e demais evidências
preservados; diagnóstico da janela não fornece trace do interleaving original.
Nenhuma produção/outro teste foi alterado para obter verde.
Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
I23/G-GUI humano,TASK-020/LOCAL-01,Waheed e integração pendentes;R17 histórico
sem causa conhecida. Sem Test,fecho,commits,push,outro IMP ou gate externo novo.

## IMP-023 — Implement aprovado;Test com manual humano pendente (2026-12-02T17:29:39Z)

Utilizador aprovou Implement,I24/Q-C-58 e patches exclusivos. Apenas Test
iniciado,current_stage=test,stages_completed=[plan,implement],completed=null.
[Test](../memory-bank/bolts/028-video/test-walkthrough.md),[V-024/I01–I24](../experiments/construction/028-video/test-01/V-024-I01-I24.md) e
[fontes/JAR fixados](../experiments/construction/028-video/test-01/fixed-artifact.json):79 fontes/POM,JAR
cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f.
Clean verify aprovado1716/0/0/0,33XML,reconferido e reutilizado sem rebuild.

[Ensaio automático novo](../experiments/construction/028-video/test-01/real-media-automatic-consolidation.json):quatro
binários completos,hashes aprovados,scan independente500/5965/8880/7342frames,
EOF;amostras em seis JVMs,TCP/UDP reais,catálogo,Play/Stop,partilha/isolamento,
exit0/readers terminados e11portas reutilizáveis. Headless não satisfaz G-GUI.
Fixtures JUnit são evidência distinta;nenhum playback integral é alegado.
[Roteiro humano](../memory-bank/bolts/028-video/manual-grafico.md) preparado
com sete etapas,janela real C1,quatro descrições,botões e fecho peloX;por repetir.
Negativo do lançador preservado;corrigido só o roteiro,sem Java/POM/testes/build.

TASK-020/LOCAL-01 abertas,sem presumir manual ou revisão Denji em falta.
Test depende da repetição humana e pendências aplicáveis;Waheed/integração
para DONE. R17 inicial sem causa conhecida;negativos/históricos preservados.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — recuperação de contexto/cadência;Implement para revisão (2026-12-02T20:33:29Z)

Test não aprovado;Implement reaberto por instrução expressa.
[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md),[diagnóstico](../experiments/construction/028-video/implement-context-01/diagnosis.md) e
[oráculos/JAR](../experiments/construction/028-video/implement-context-01/regression-01/result.json). A run humana
20261202T174313Z-660a6ae6 fica integralmente preservada e copiada no incremento;
não há novo manual nem aprovação presumida.

Somente ClientRuntime.java/ClientRuntimeTest.java e auxiliar/manifesto de
evidência mudaram. Catálogo indisponível revoga contexto local,sem remover
intenção/grant válidos;ANN novo permite nova revisão local,sem Play/T/A novos,
com watermark e rejeição de imagens/callbacks antigos. Contexto vivo conserva
identidade. Cadência do auxiliar continua150ms;notificações não antecipam envio,
oráculos/prazos inalterados eUNAVAILABLE não é sucesso. Bibliotecas intactas.
Negativo contexto2/1/0/0 e cadência3/3falhas preservados. Testes pertinentes147/0/0/0,
classe final29/29 e3oráculos do auxiliar verdes. Clean verify JDK21:
1719/0/0/0,33XML,79 fontes/POM por hash;mais3testes sem remoções.
JAR754103bytes,SHA-256 `f3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb`.

Implement para aprovação,current_stage=implement,stages_completed=[plan],completed=null.
Manual só após nova aceitação/autorizaçãoTest e fixação de versão,em diretório
novo. I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 inicial sem
causa conhecida. Sem Test,fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — Implement corrigido aprovado;Test02 preparado (2026-12-02T20:48:31Z)

Apenas Test autorizado.[Walkthrough](../memory-bank/bolts/028-video/test-walkthrough.md),[manifesto novo](../experiments/construction/028-video/test-02/fixed-artifact.json)
e[V-024](../experiments/construction/028-video/test-02/V-024-I01-I24.md). JARf3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb,
79fontes/POM;regressão1719/0/0/0,33XML reconferida,sem rebuild/Java alterado.
Test01,manifesto/JAR anteriores e negativo174313 integralmente preservados.

Roteiro aponta paraTest02:8etapas,4descrições,GUI real,mesmos quatro conteúdos
aprovados eTCP/UDP reais. Ensaio automático novo passou,sem G-GUI:amostras dos
quatroUUID,Stop/partilha/isolamento,morte deS1 e recuperação sem novo Play,
mesma intenção/consumidor,D/S2continua. Reinício muda época;não é o oráculo
I07 do mesmo grant,que permanece separado. S1 original morto intencionalmente,
log preservado;seis JVMs finais exit0/readers terminados e11portas reutilizáveis.

Test/I23/G-GUI por aprovar,repetição humana em diretório novo pendente.
TASK-020/LOCAL-01,Waheed e integração pendentes;R17 sem causa estabelecida.
current_stage=test,stages_completed=[plan,implement],completed=null.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## Q-C-60 — proposta:continuidade com autoridade válida e resposta Play (2026-12-02T21:34:22Z)

Test não aprovado. Run20261202T211349Z-7c60f7b7 preservada integralmente e copiada,
sem alterar conclusões. [Diagnóstico/proposta](../experiments/construction/028-video/test-diagnosis-01/README.md):dois problemas
separados.3oscilações de catálogo reproduzidas no JAR aprovado,mesmo grant,
confirmação,Session/época elease6s válida;contexto é removido e reprodução corta.
Lease realmente expirada continua a revogar. A run real não regista cada lease
ancorada/grant do owner;essa prova precisa vem do diagnóstico controlado.

[Positivo parcial](../experiments/construction/028-video/test-diagnosis-01/positive-restart-recovery.json):Luis confirmou etapa5,
retoma após morte/reinício deS1 com mesmo consumidor e sem Play adicional;
não é aprovação global. Relatos de cortes A/B/C/D e falha posterior preservados.
Auxiliar ignorou requested=false e esperouPLAYING;isso prova recusa anterior
à admissão,sem estabelecer a causa atómica/falha de ativação.

[Patch de contrato proposto](../experiments/construction/028-video/test-diagnosis-01/proposal/library-contract.patch):modo
TRUST_CONFIRMED_CONTEXT na composição,preservando construtores/factories legados
REQUIRE_CATALOG e testes U08/I07 antigos. Catálogo continua a limitar novas
seleções;reprodução confirmada depende da autoridade real/lease. Revisão
ADR-036/ADD/Design/contratos e10→13caminhos exigem aprovação prévia:acrescentar
StreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java.
[Patch do auxiliar](../experiments/construction/028-video/test-diagnosis-01/proposal/auxiliary.patch):uma resposta Play exata,
false sem esperaPLAYING,recusa/elegibilidade/ativação distintos e20s globais,
150ms entre consultas;diagnóstico posterior não é causa atómica.

Ambos passaram git apply--check,só em proposta,não aplicados. Validação isolada
javacJDK21 e5métodos de asserção da proposta passaram;4controlos do auxiliar
passaram. Não é regressão/JAR novo nem aprovação de Implement/Test.
Nenhum Java/POM/teste aprovado/auxiliar em uso/artefacto fixado foi alterado;
nenhuma repetição humana. Roteiro suspenso até decisão sobre proposta/âmbito.
I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 sem causa estabelecida.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — Q-C-60 aplicada;Implement para revisão (2026-12-02T21:52:28Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md),[relatório](../experiments/construction/028-video/implement-q-c-60-01/README.md) e
[regressão/JAR](../experiments/construction/028-video/implement-q-c-60-01/regression-01/result.json).ADR-036/ADD/Design/contratos/
índices formalizados antes deJava;13entradas.Só os2patches autorizados aplicados.
Modo integrado explícito conserva contexto com autoridade/lease válidas,catálogo
continua obrigatório para novas seleções;legado/Stop/revogação/fecho intactos.
Sem extensão delease/resetwatermark/T/A novo. Auxiliar confirma Playfalse,true,
recusa/observações posteriores/ativação distintos;20s globais e150ms.6+3controlos verdes.

Pertinentes150/0falhas/1erro U13 preservado;novo clean verify JDK21 pedido:
1721/0/0/0,33XML,79fontes/POM,JAR755852bytes,SHA-256
`78a07160070d2cf6a4b03ed224485deca70a930dc73f94db1c084c81e14cc2d8`. Não houve retry focado até verde.
Janela U13 demonstrada controladamente,sem trace do interleaving original.
[Patch adicional proposto](../experiments/construction/028-video/implement-q-c-60-01/u13-proposal/resolution.patch) só no teste,
partilhando2s originais decleanup;fora da autorização exclusiva de2patches,
por isso aguarda aprovação e não foi aplicado. Nenhuma correção extra deprodução.

Runs/negativos e positivo parcial de recuperação preservados;manual não repetido.
Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;causa exata da
recusa original eR17 desconhecidas.Sem Test,fecho,commits,push,outro IMP/gate externo.

## IMP-023 — U13 exclusivo aplicado;Implement para revisão (2026-12-02T22:04:53Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md),[relatório](../experiments/construction/028-video/implement-u13-01/README.md) e
[regressão/JAR](../experiments/construction/028-video/implement-u13-01/regression-01/result.json). Autorização adicional
registada antes da aplicação;somente U13 deVideoPlayerTest.java alterado.
Produção,outros testes,asserções,orçamento2s total e negativos preservados;
sem ampliar13entradas. Espera por registo físico deRELEASE antes da resposta.
U13:1/1,classe35/35,novo clean verify JDK21:1721/0/0/0,33XML,79fontes/POM porhash.
Sem casos adicionados/removidos. JAR755852bytes,SHA-256
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`. Resultados/artefactos anteriores mantidos separadamente.

Q-C-60 e auxiliar intactos;negativoU13150/0/1/0 e janela controlada preservados,
sem trace exato do interleaving original. Runs211349/174313 e positivo parcial
da recuperação preservados;manual não repetido. Implement pendente,
current_stage=implement,stages_completed=[plan],completed=null.
Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;recusa original eR17
sem causa exata estabelecida.Sem Test,fecho,commits,push,outro IMP/gate externo.

## IMP-023 — Implement aprovado;Test03 fixado e ensaio automático verde (2026-12-02T22:15:31Z)

[Walkthrough](../memory-bank/bolts/028-video/test-walkthrough.md),[manifesto](../experiments/construction/028-video/test-03/fixed-artifact.json) e
[V-024](../experiments/construction/028-video/test-03/V-024-I01-I24.md). JAR990156...e6e3d0,79fontes/POM;regressão
1721/0/0/0,33XML reconferida/arquivada sem rebuild ou mudança Java/POM.
Test01/Test02,JARs/manuais negativos e positivo parcial de recuperação preservados.

Roteiro9etapas:4conteúdos aprovados,TCP/UDP reais,continuidade durante anúncios,
resposta exata ao únicoPlay,Stop,recuperação sem novoPlay,partilha/isolamento,fecho.
Ensaio automático passou:A em41amostras/4gerações,authorityValid=true,PLAYING,
mesma seleção/token/época/grant,frames32→92;zero retiradas nessa janela,sem
inventar prova dewithdraw real. I07 determinístico cobre perda de catálogo com
autoridade válida.7controlos de resposta/elegibilidade,3cadência,2continuidade
verdes. Espera de elegibilidade antes dePlay é explícita,no mesmo20s;false
não é repetido nem confundido com falha de ativação. Humano/G-GUI ainda não.

Recuperação real muda época deS1,mesmo consumidor e sem Play;D/S2continua.
Seis JVMs finais exit0/readers parados e11portas reutilizáveis. Test/I23/G-GUI
por aprovar,repetição humana em diretório novo pendente. TASK-020/LOCAL-01,
Waheed,integração pendentes;recusa original eR17 sem causa exata estabelecida.
current_stage=test,stages_completed=[plan,implement],completed=null.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

Pendência documental herdada IMP-036-LOCAL-01 (2026-12-03T11:31:27Z): V-ADD real não aprovado;
[patch de quatro metadados, não aplicado](../experiments/construction/036-overlay/model-01/validation-diagnosis-02/result.json) passou verificação de
aplicabilidade e V-ADD apenas numa cópia isolada. Erros já presentes na entrada;
validador/código/históricos preservados. Resolver antes do fecho, sem gate novo.

## IMP-036 — Implement pendente; Q-C-65 proposta (2026-12-03T12:44:06Z)

[Walkthrough](../memory-bank/bolts/036-overlay/implementation-walkthrough.md). ADR-037/A01–A08/Q-C-63/64 formalizadas antes deJava;
G-EXTRA-ADR satisfeito, LOCAL-01 continua resolvida. Produção só2caminhos,
6testes autorizados. Janela pós-perda e watermark preservado; guarda apósDNS
sem tick; DiscoveryAccepted imutável/limitado, observado até console das JVMs.
Migrações preservam asserções funcionais/prazos; ausência/lista vazia do evento
não avançam o ensaio. Negativos e117ficheiros de evidência anteriores intactos.

Focused2/0/0/0;6classes168/0/0/0;controlos adicionais117/0/0/0.
**clean verify JDK21:1736/1/0/0,33XML; BUILD FAILURE.** +15testes,0removidos.
Única falha:OttApplicationTest.D11a exige rejeição de cache sem perda ACTIVE,
fora dos8caminhos aprovados. Todas as6classes autorizadas passaram na regressão.
Não há novoJAR. [Q-C-65](../experiments/construction/036-overlay/implement-01/q-c-65-proposal/README.md):patch exclusivo não aplicado, git apply --check
passou; ampliar só um caminho de teste e substituir a expectativa pré-perda por
oráculos de ausência de aprendizagem, conservando handshake/CLI/fecho/prazos.
Aguardar autorização antes de tocar nesse ficheiro; não repetir para obter verde.

Implement não aprovado;current_stage=implement,stages_completed=[model,design,adr],
completed=null,história008 planned/implemented=false.25complete,1in-progress,10planned.
V-035/Test/manual/revisão final/integração pendentes; consolidação global exige
regressão verde. R17 e recusa original sem causa exata estabelecida; diagnóstico
atual não explica as falhas históricas. Sem Test,manual,fecho,commits,push,outroIMP.

## IMP-036 — Q-C-65 aplicada; Implement reapresentado (2026-12-03T12:54:52Z)

[Walkthrough](../memory-bank/bolts/036-overlay/implementation-walkthrough.md). Q-C-65 registada antes da alteração no ADD/Design/docs07,
índices e dúvidas:9caminhos Java,2produção/7testes. Aplicado **exclusivamente** o
patch aprovado em OttApplicationTest.D11a. Restantes78fontes/POM idênticos à entrada;
produção e outras6classes intactas. Asserções funcionais/prazos preservados.

Resultados JDK21 em diretórios novos: **D11a1/0/0/0; classe54/0/0/0;
clean verify1736/0/0/0,33XML,BUILD SUCCESS**. Mesmos1736casos do negativo anterior,
0casos adicionados/removidos por Q-C-65. Novo JAR de Implement por SHA-256:
`67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81` (760988bytes).
[Resultados/JAR](../experiments/construction/036-overlay/implement-q-c-65-01/README.md),79fontes/POM e logs/XML fixados porhash.
Negativo1736/1/0/0 e todos os anteriores preservados, sem os substituir pelo verde.

Implement continua **pendente de revisão/aprovação**. current_stage=implement,
stages_completed=[model,design,adr],completed=null;história008planned/implemented=false.
V-035 consolidado, manual humano antes de aprovar Test, revisão final e integração
continuam pendentes. G-EXTRA-ADR satisfeito, LOCAL-01 resolvida, sem novo gate.
Não se atribui a causa atual às falhas históricas de D11a/R17 ou à recusa original.
Sem avanço a Test,manual,fecho,commits,push,outroIMP. Fechos históricos intactos.

## IMP-036 — V-035 consolidado em Test (2026-12-03T15:58:10Z)

Utilizador aprovou Implement, incluindo Q-C-65, e autorizou Test. Versão fixada
com 79 fontes/POM e JAR SHA-256
`67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`.
Regressão aprovada com 1736 testes, zero falhas, erros e ignorados, 33 XML.
Suplementares com nove verificações controladas e seis variantes JVM/TCP reais.
Os dois grafos aprenderam entre mortes com bootstrap parado. O losango concorrente
convergiu para um TCP. O assimétrico preservou a sessão saudável. Sem intervalo
para aprender, os dois sobreviventes ficaram isolados. Negativos preservados,
incluindo as duas falhas iniciais de configuração do auxiliar. R17 e D11a
históricos e recusa original de Play continuam sem causa estabelecida.
[Relatório Test](../memory-bank/bolts/036-overlay/ddd-03-test-report.md) · [Roteiro pessoal](../experiments/construction/036-overlay/test-manual-tools/README.md)

Test pendente da repetição pessoal e aprovação. `current_stage: test`,
`stages_completed: [model, design, adr, implement]`, `completed: null`.
História 008 continua planeada. Revisão final e integração pendentes para DONE.

## IMP-036 — Test aprovado e fecho preparado (2026-12-03T16:02:49Z)

O utilizador aprovou Test e V-035/D01–D24. Luis confirmou as nove etapas pessoais
nos dois grafos com o JAR fixado e bootstrap parado. Os 68 ficheiros enumerados
no relatório conferem com os hashes. O original e os negativos foram preservados.
Regressão JDK21 com 1736 testes, zero falhas, erros ou ignorados e 33 XML.
As causas históricas de D11a, R17 e recusa original de Play continuam por estabelecer.

As cinco etapas estão aprovadas. A revisão final e a integração da versão revista
continuam pendentes. Bolt `in-progress`, `current_stage: test`, `completed: null`.
[Relatório Test](../memory-bank/bolts/036-overlay/ddd-03-test-report.md) · [Pacote de revisão](../memory-bank/bolts/036-overlay/closure-review.md)
