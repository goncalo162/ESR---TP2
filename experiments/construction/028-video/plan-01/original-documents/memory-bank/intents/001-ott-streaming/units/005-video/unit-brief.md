---
unit: "005-video"
intent: "001-ott-streaming"
phase: "construction"
source_phase: "PHASE-05"
status: "in-progress"
created: "2026-11-02T15:02:08Z"
updated: "2026-11-28T19:55:07Z"
unit_type: "backend"
default_bolt_type: "ddd-construction-bolt"
owned_requirements: ["REQ-010", "REQ-012", "REQ-013", "REQ-015", "NFR-001", "REQ-016", "REQ-018"]
requires_units: ["004-arvores"]
---
# Unidade — 005-video

Arquitetura e critérios normativos no [ADD](../../../../../add.md). Esta unidade agrupa trabalho do mesmo projeto Java e não cria um deployable.

Estado atual: in-progress; IMP-016/010-video/TASK-019 complete/DONE,integrado
localmente em main72c9f92. [Fecho](../../../../bolts/010-video/closure-walkthrough.md).
IMP-017/011-video complete,parte A/TASK-020 concluída e integrada em main8a91d9f;
Test/V-020-A,manual Francisco13 e revisão final Denji cumpridos.
[Fecho](../../../../bolts/011-video/closure-walkthrough.md).
TASK-020 inteira IN PROGRESS e PHASE-05 em progresso; história007 complete,
restantes histórias da unidade planned.
LOCAL-03 sem cópia runtime;LOCAL-04/G-MEDIA-DISTRIBUTION abertos para TASK-030.
Créditos B ilegíveis,sem aprovação de atribuição/redistribuição/publicação.
Dependência004-arvores/PHASE-04 complete/DONE; DEMO-001 separado/não bloqueante.
Codec e preparação dos quatro conteúdos entregues; leitor local para revisão,
pacing, streaming e reprodução futuros.
Sem push,alterações Java no fecho ou fecho da unidade. IDs locais preservados.

IMP-018/025-video complete, com Test aceite por condição expressa e revisão Denji
confirmada pelo utilizador. [Relatório](../../../../bolts/025-video/ddd-03-test-report.md):
1582/0/0/0 e JAR fixado, sem rebuild; prova nova dos22687 frames completos,
hashes/contagens/EOF/cleanup e comparação por frame. Negativo humano preservado;
execução pessoal substituída por delegação em Codex para este fecho, sem
inventar manual humano concluído. V-ADD0 erros; código/demo preservados.
Integrado localmente em maine896643. [Fecho](../../../../bolts/025-video/closure-walkthrough.md). Sem push/IMP-019; TASK-020
só fecha apósA/B/C. R17 original continua sem causa estabelecida.
20 bolts complete,0 in-progress,15 planned; nenhum gate externo adicional.

## IMP-019 iniciado apenas em Model — 2026-11-28T14:54:27Z

026-video in-progress, current_stage=model, stages_completed=[]; história008
planned, sem implementação. [Modelo proposto](../../../../bolts/026-video/ddd-01-domain-model.md)
com Q-C-48/49 para revisão;P01–P20/V-020-C não executados. Sem fontes/Java,
Design/ADR/Implement, Maven, commits/push; três caminhos futuros do ADD mantidos.
TASK-020 apenasA/B concluídas; C emModel não fecha o pai.20 bolts complete,
1 in-progress,14 planned. Fecho:regressãoJDK21, manual aplicável, Denji e
integração;sem gates externos adicionais. Exceção pessoal de025 não transferida.

## IMP-019 — Model aprovado, Design para revisão (2026-11-28T15:18:50Z)

Model/Q-C-48/49 aprovados; [Design proposto](../../../../bolts/026-video/ddd-02-technical-design.md)
concretiza cadência/procura e recursos finitos W2+coordenador1. Qualificar todas
as fontes antes de criação/start com routing; portos reais por conferir emADR,
sem alargar os três caminhos. current_stage=design;apenas Model concluído,
história008 planned;P01–P20/V-020-C não executados. Sem fonte/Java/Maven,
Implement, commits/push ou novo gate externo. Manual humano aplicável,
regressãoJDK21, Denji e integração obrigatórios; TASK-020 só apósA/B/C.

## IMP-019 — revisão ADR preparada (2026-11-28T15:37:32Z)

Model/Design aprovados; [revisão A01–A08](../../../../bolts/026-video/adr-review.md) conferiu APIs reais.
Pontes de owner/procura/revogação/disponibilidade ausentes; Q-C-50 propõe oito
caminhos, mantendo os três do ADD até autorização. ADR pendente, sem Implement,
P01–P20/V-020-C não executados. UNWIRED recusado, sem UDP; cleanup incerto
preservado. História008 planned; TASK-020 C não concluída, pai só após A/B/C,
regressão JDK21/manual aplicável/Denji/integração. Sem commits/push/gates novos.

## IMP-019 / 026-video concluído — 2026-11-28T19:55:07Z

Test aceite pelo utilizador e bolt fechado pelo fluxo oficial. JDK 21:
seleção t14–t16 5/5, suíte pertinente 150/150, suíte completa 1599/1599;
JaCoCo bundle 7573/8252 (91,77%) e linhas executáveis adicionadas 673/825
(81,58%). História 008 complete/implemented=true. Unidade mantém status
`in-progress`: quatro bolts permanecem incompletos. TASK-020 continua IN
PROGRESS; este fecho de 026 não fecha as partes A/B/C nem o pai, e não presume
manual humano, revisão Denji ou integração.

## Requisitos atribuídos

- REQ-010 — Reencaminhar dados segundo a tabela.
- REQ-012 — Disponibilizar pelo menos dois servidores de conteúdos.
- REQ-013 — Cada servidor oferece pelo menos dois vídeos distintos.
- REQ-015 — Entregar e reproduzir vídeo com objetivo de tempo real.
- NFR-001 — Atraso baixo e utilização eficiente de largura de banda.
- REQ-016 — Catálogo e seleção explícita de stream.
- REQ-018 — MJPEG, pacotes numerados e janela de reprodução.

## Histórias e bolts

- [x] [001-definir-codec-udp-e-fragmentacao-de-frames](stories/001-definir-codec-udp-e-fragmentacao-de-frames.md) → [010-video](../../../../bolts/010-video/bolt.md); IMP-016 (M).
- [x] [002-ler-fontes-mjpeg-e-controlar-ritmo-de-publicacao](stories/002-ler-fontes-mjpeg-e-controlar-ritmo-de-publicacao.md) → [011-video](../../../../bolts/011-video/bolt.md); IMP-017 (M).
- [x] [007-ler-o-perfil-mjpeg-confirmado](stories/007-ler-o-perfil-mjpeg-confirmado.md) → [025-video](../../../../bolts/025-video/bolt.md); IMP-018 (M).
- [x] [008-emitir-fontes-com-pacing-e-procura](stories/008-emitir-fontes-com-pacing-e-procura.md) → [026-video](../../../../bolts/026-video/bolt.md); IMP-019 (M).
- [x] [003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa](stories/003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa.md) → [012-video](../../../../bolts/012-video/bolt.md); IMP-020 (M).
- [x] [004-reconstituir-frames-com-buffers-e-prazo-limitados](stories/004-reconstituir-frames-com-buffers-e-prazo-limitados.md) → [027-video](../../../../bolts/027-video/bolt.md); IMP-021 (M).
- [ ] [005-apresentar-catalogo-e-video-numa-janela-swing](stories/005-apresentar-catalogo-e-video-numa-janela-swing.md) → [013-video](../../../../bolts/013-video/bolt.md); IMP-022 (M).
- [ ] [006-integrar-duas-origens-e-quatro-streams-ponta-a-ponta](stories/006-integrar-duas-origens-e-quatro-streams-ponta-a-ponta.md) → [028-video](../../../../bolts/028-video/bolt.md); IMP-023 (M).

## Dependências e critérios de fecho

Concluir 004-arvores; aplicar também requires_bolts de cada incremento. Histórias e validações devem ter evidência real; TASK pai composta só fecha após todas as partes, revisão e integração. Não presumir GUI, CORE ou submissão.

## IMP-020 / 012-video concluído — 2026-11-28

O utilizador aceitou Test/V-021 e instruiu o fecho local de 012-video. Suíte
JDK 21: 1612/1612; JaCoCo bundle: 89,69%; evidência em
[ddd-03-test-report](../../../../bolts/012-video/ddd-03-test-report.md).
Reprodução manual, revisão independente por Fillmore e merge em `main` não
foram executados nem são alegados. A unidade permanece `in-progress` devido
aos restantes incrementos; o fecho de 012 não fecha TASK-020 nem PHASE-05.

## IMP-021 / 027-video — Model para revisão (2026-11-30T16:24:02Z)

Seleção1 autoriza apenas Model; [modelo](../../../../bolts/027-video/ddd-01-domain-model.md)
com Q-C-53/54 por aprovar. Janela limitada por stream/época, ordenação, prazo,
conflitos e descarte. Dois caminhos futuros, nenhuma API/fonte inspecionada.
F01–F20/V-022 por executar; V-ADD negativo de parse preservado (LOCAL-01).
current_stage=model, stages_completed=[], história004 planned; TASK-022 em
progresso, unidade/fase não concluídas.22 bolts complete,1 in-progress,12 planned.
Sem Design/Implement/Maven/commits/push; manual aplicável/regressão JDK21/Waheed/
integração para fecho, sem gates externos novos. TASK-020 e negativos preservados.

## IMP-021 — Design para revisão (2026-11-30T16:41:23Z)

Model/Q-C-53/54 aprovados; [Design](../../../../bolts/027-video/ddd-02-technical-design.md) de M→D→O, contexto,
tempo/nextDeadline, janela512/MAX e saída/reentrância. Só dois caminhos;
sem APIs reais presumidas, fontes Java ou testes/Implement/Maven. Responsabilidade
do chamador por expiração sem pacotes, sem scheduler fictício. LOCAL-01 preservado,
correção documental proposta sem aplicação; V-ADD real pendente. F01–F20/V-022
não executados. current_stage=design, apenas Model concluído. Regressão JDK21/
manual aplicável/Waheed/integração mantidos; sem commits/push/gates novos.

## IMP-021 — revisão ADR para aprovação (2026-11-30T18:28:46Z)

Design aprovado; [A01–A06](../../../../bolts/027-video/adr-review.md) conferidos nos fontes reais. Biblioteca
nos dois caminhos, sem impedimento de API ou integração presumida; payload
clonado, contexto/tick externos e memória/reentrância explícitos. LOCAL-01
resolvido após patch autorizado de oito documentos e V-ADD real0 erros;
originais/ensaios/validador preservados. F01–F20/V-022 não executados, sem Java/
POM/testes alterados ou Implement/Maven/commits/push. current_stage=adr, só
Model/Design aceites. Regressão JDK21/manual aplicável/Waheed/integração mantidos.

## IMP-021 — Implement para revisão (2026-11-30T18:54:26Z)

ADR aprovada; [código e provas](../../../../bolts/027-video/implementation-walkthrough.md) limitados aFrameAssembler/
FrameAssemblerTest.40 testes novos F01–F20, foco40/0/0/0 e regressão clean verify
JDK21:1652/0/0/0,28 XML. Históricos intactos; contexto/tempo/sink explícitos,
sem integração App/player/scheduler. current_stage=implement; Implement por
aprovar, sem Test/fecho/commits/push/outroIMP. V-022 consolidado/manual humano
aplicável/Waheed/integração pendentes; LOCAL-01 e negativos/R17 preservados.
Unidade/PHASE-05 em progresso, sem gates externos adicionais.

## IMP-021 — Test técnico consolidado; manual pessoal pendente (2026-12-01T12:19:41Z)

Implement aprovado; [relatório](../../../../bolts/027-video/ddd-03-test-report.md) e [manual](../../../../bolts/027-video/manual-humano.md).
V-022:20 famílias/40 testes, regressão JDK21 aceite1652/0/0/0,28XML reutilizada
por hashes iguais das73 fontes/POM; JAR fixado76c61122…620b96. Roteiro automático
7/7, manual pessoal ainda pendente. Fontes aprovadas e negativos preservados;
sem integração App/player/scheduler. current_stage=test, Test não aprovado,
Waheed/integração pendentes. Unidade e TASK-022/PHASE-05 IN PROGRESS; sem fecho/
commits/push/outroIMP/gates novos. Preservar pendências TASK-020 e R17 sem causa.

## IMP-021 — Test aprovado; preparação de fecho (2026-12-01T12:24:07Z)

[Manual pessoal de Luis](../../../../../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json) confirmado sete etapas/exit0;
[Test aprovado](../../../../bolts/027-video/ddd-03-test-report.md) explicitamente pelo utilizador, incluindo V-022.
[Preparação para revisão](../../../../bolts/027-video/closure-review.md), sem concluir bolt/história/TASK-022/unidade/fase.
Todas as cinco etapas aceites; current_stage=test, status=in-progress,
completed=null. Waheed e integração da versão revista pendentes para DONE.
Sem integração App/player/scheduler alegada; R17 sem causa estabelecida.
Reports originais, fontes/JAR/negativos/LOCAL-01/remoções da demo preservados.
Sem fecho/commits/push/outroIMP/gates externos novos; TASK-020 não concluída.

## IMP-021 — concluído, unidade mantém-se em progresso (2026-12-01T12:34:39Z)

[Fecho](../../../../bolts/027-video/closure-walkthrough.md) autorizado após Test/V-022/manual Luis7/7 aprovados,
revisão final Waheed confirmada e [integração local](../../../../../experiments/construction/027-video/integration-01/integration-proof.json)
em main `09e72f3d23b168c934ad6c9359eb612e435b9ee5`. Cascata specsmd concluiu bolt/história004, implemented=true,
TASK-022 DONE; unidade permanece in-progress, dois bolts restantes não concluídos.
23 bolts complete,0 in-progress,12 planned. Sem outroIMP iniciado;013 apenas
blocks=false derivado das dependências concluídas, mantendo planned/sem execução.
Históricos/fontes/JAR/negativos/remoções da demo preservados; sem composição
App/player/scheduler, push ou novos gates. R17 inicial sem causa estabelecida.

## IMP-022 / 013-video — Plan para revisão (2026-12-01T12:49:07Z)

[Plano](../../../../bolts/013-video/implementation-plan.md) com Q-C-55/56 pendentes, três caminhos e U01–U20/V-023 planeados.
Biblioteca/portas propostas distinguem prova do player e integração App futura;
ponte de subscrição/contexto/UDP ausente não é presumida. G-GUI existente exige
janela real. Sem alteração Java/POM, Maven/testes/GUI ou Implement/commits/push.
current_stage=plan, stages_completed=[], completed=null; história005 planned,
TASK-023 IN PROGRESS;23 bolts complete,1 in-progress,11 planned. Unidade/fase
em progresso; Fillmore/manual/regressão JDK21/integração para fecho, sem novos
gates externos. IMP-021 e R17 sem causa/evidências/negativos preservados.

## IMP-022 — Implement para revisão (2026-12-01T13:32:43Z)

[Walkthrough](../../../../bolts/013-video/implementation-walkthrough.md), Plan/Q-C-55 A/Q-C-56 aprovados. Três caminhos apenas,
portas/contexto/retirada confirmada e pipeline limitado; nenhuma composição
App/UDP/assembler/tick. UNWIRED recusado. U01–U19:31 testes; clean verify JDK21
final1683/0/0/0,29XML; negativos/inputs de todos os ensaios preservados.
U20/manual humano gráfico/G-GUI e V-023 consolidado pendentes; headless não é GUI.
current_stage=implement, stages_completed=[plan], completed=null. Implement por
aprovar, sem Test/fecho/commits/push/outroIMP/gates novos. Fillmore/integração
para DONE, unidade/fase em progresso; preservar R17 sem causa e IMP-021.

## IMP-022 — Implement pendente após correção de cleanup (2026-12-01T14:32:45Z)

[Walkthrough](../../../../bolts/013-video/implementation-walkthrough.md), Q-C-56/U12/U17: leitura IOException mais falha inesperada
de dispose agora produz FAILED com primária/secundária verificáveis e impede
outro decode. Controlo recuperável preservado; só StreamingClient/Test alterados,
31 oráculos anteriores intactos,+3 novos. Foco34/34; JDK21 clean verify atual
1686/0/0/0,29XML. U20/G-GUI/manual gráfico antes da aprovação Test, V-023
consolidado/Test/Fillmore/integração pendentes. Sem Test/fecho/commits/push/
outro IMP, App/UDP/assembler/tick integrado ou R17 explicado por inferência.

## IMP-022 — Test técnico consolidado; janela pessoal pendente (2026-12-01T14:53:34Z)

Implement e correção cleanup aprovados; [Test](../../../../bolts/013-video/test-walkthrough.md) e [manual gráfico](../../../../bolts/013-video/manual-grafico.md).
U01–U19/34 PASS, regressão JDK21 aceite1686/0/0/0 reutilizada por74 hashes
iguais, JAR fixado e quatro binários completos por SHA. Roteiro automático
com amostras/recursos PASS, sem G-GUI. U20/manual pessoal/Test pendentes.
Portas controladas distintas de App/UDP/assembler/tick integrado e UNWIRED
recusado. current_stage=test, só Plan/Implement em stages_completed,
completed=null. Unidade/fase em progresso, Fillmore/integração para DONE;
sem fecho/commits/push/outroIMP/gates novos. R17 inicial sem causa e negativos preservados.

## IMP-022 — Test aprovado e fecho preparado para revisão (2026-12-01T15:08:21Z)

[Test aprovado](../../../../../memory-bank/bolts/013-video/test-walkthrough.md) e
[preparação de fecho](../../../../../memory-bank/bolts/013-video/closure-review.md).
[Execução pessoal Luis](../../../../../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json): sete etapas confirmadas, janela real,
seleção/Stop A/B/C/D, X pessoal e recursos terminados. [Confirmação posterior separada](../../../../../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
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

[Fecho](../../../../../memory-bank/bolts/013-video/closure-walkthrough.md), [Fillmore confirmado pelo utilizador](../../../../../experiments/construction/013-video/closure-01/review-confirmation.json)
e [integração local da versão](../../../../../experiments/construction/013-video/integration-01/integration-proof.json),commit `a193014eb70c191dd8e2929ac33f68d7c0029062`.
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
