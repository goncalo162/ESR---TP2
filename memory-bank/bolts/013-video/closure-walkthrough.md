---
stage: closure
bolt: "013-video"
completed: "2026-12-01T15:16:14Z"
---
# IMP-022 / 013-video — DONE

Fecho e commits autorizados explicitamente pelo utilizador, após aprovação de
Test/V-023/U20/G-GUI e do manual gráfico pessoal de Luis. O utilizador confirmou:
«Fillmore reviu e aprovou esta versão». [Proveniência da revisão](../../../experiments/construction/013-video/closure-01/review-confirmation.json).
Regista-se a confirmação recebida; não se inventa uma revisão no GitHub.

## Versão integrada

A versão revista foi integrada por fast-forward na branch local main antes da
cascata de conclusão: `a193014eb70c191dd8e2929ac33f68d7c0029062`. [Prova de integração](../../../experiments/construction/013-video/integration-01/integration-proof.json):
74 fontes/POM e JAR fixado iguais por hash, worktree temporário removido e Denji
mantida ativa. Esta é integração da versão no repositório, não integração
funcional App/UDP/assembler/tick. Não houve push.

## Resultado do fecho

O script original `node .specsmd/aidlc/scripts/bolt-complete.cjs 013-video`
terminou com exit0: bolt in-progress→complete, história005 planned→complete,
implemented=true,1 história atualizada/0 ignoradas/0 erros.
[Saída integral](../../../experiments/construction/013-video/closure-01/bolt-complete.log).
TASK-023 DONE; current_stage=null, completed=2026-12-01T15:16:14Z. Unidade005/PHASE-05
continuam em progresso, com028-video/IMP-023 planned; intent não concluído.
24 bolts complete,0 in-progress,11 planned. Nenhum outro IMP iniciado.
028-video apenas recebe blocks=false calculado pelas dependências concluídas,
sem started/current_stage/stages_completed novos.

## Prova aceite e preservada

- [Test aprovado](test-walkthrough.md) e [V-023/U01–U20](../../../experiments/construction/013-video/test-acceptance-01/V-023-consolidated.json):34 testes do presenter,1652 históricos intactos.
- [Regressão JDK21 aceite](../../../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json):1686 testes,0 falhas/erros/skips,29XML, BUILD SUCCESS. Fontes iguais por hash; não se repetiu build nesta operação documental.
- [Manual pessoal Luis](../../../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json),sete etapas confirmadas,janela real,exit0,recursos terminados; [confirmação posterior separada](../../../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json): «todas as etapas funcionaram e consegui ver os quatro vídeos».
- O relatório original conserva Test_approval=pending à data da execução; a aprovação posterior está separada. Capturas A/B/C/D e hashes permanecem intactos, tal como logs, negativos e ensaios automáticos/headless.
- JAR fixado de711038bytes SHA-256 `98ec54ef46b11b7237493c8a67c58b0dc8573ca6e2dca240ac803576fe376b85`; [manifesto74 fontes/POM](../../../experiments/construction/013-video/test-01/fixed-artifact.json).
- StreamingClient.java `4a4176fdcd2af71cdd6e09462671880965d353dd9f31f0ca7af5903caf418697`.
- VideoPlayer.java `40da056f50c3eff7961efe06c1652e469228287da6965c9ba927f46876778365`.
- VideoPlayerTest.java `acb61d7a52f8abb605b7de0beef13852d9e39fc5156f20cbd5f89d235b9efc04`.
- [Verificação de preservação/fecho](../../../experiments/construction/013-video/closure-01/verification.json) e [V-ADD final](../../../experiments/construction/013-video/closure-01/v-add-final.md).

## Limites preservados

Prova por portas controladas: CONTROLLED_LOCAL_INTENTION_FIXTURE e
LOCAL_COMPLETE_FRAME_FIXTURE. Não usa subscrição/owner real de routing;
FrameAssembler só constrói valores opacos Frame de fixture pela API pública,
sem ingress/tick. App/UDP/assembler/tick ficam para IMP-023, sujeitos a conferência
prévia de contratos/âmbito. UNWIRED continua recusa; não se afirma streaming OTT
operacional, execução CORE ou play integrado.

Capturas aos30 frames entregues podem mostrar aberturas/preto (C); respostas
originais content_witness dizem «sim». A confirmação pessoal posterior sustenta
a observação dos quatro vídeos sem reescrever a prova ou inventar cenas.
presented conta entregas à vista, não pinturas/FPS; sessões foram paradas antes
de EOF, sem nova prova integral.16MiB limita raster, não toda a JVM/decoder.
Negativos de U10, fecho da vista e cleanup Q-C-56/U12/U17 mantidos.
**R17 histórico permanece sem causa estabelecida**; métricas controladas e
regressão verde não a demonstram. Remoções da demo mantidas.

Dependências do script de fecho foram usadas de cache npm offline em diretório
temporário, sem scripts de instalação ou alterações de produção/POM/framework.
YAML gerado preservado e serializado no formato já aceite pelo validador, com
os mesmos valores. [Setup](../../../experiments/construction/013-video/closure-01/node-tools-setup.json).
[Whitespace de evidência bruta](../../../experiments/construction/013-video/commit-01/whitespace-decision.json)
preservado sem enfraquecer validador, testes ou configuração Git.

Sem push, novo IMP ou gates externos adicionais. PHASE-06/07 e os requisitos
globais ainda dependentes da composição OTT não são concluídos por este fecho.
