# IMP-022 — aprovação Test e preparação do fecho

Registo 2026-12-01T15:08:21Z. O utilizador aprovou explicitamente Test/V-023/U20/G-GUI e
pediu preparação para revisão, sem autorizar fecho, commits, push ou outro IMP.

- [Aceitação consolidada](acceptance.json), [V-023/U01–U20](V-023-consolidated.json) e [matriz](U01-U20-matrix.md).
- [Run original de Luis](../test-manual-runs/20261201T150033Z-fdd64bb7/report.json): sete etapas confirmadas, janela real, exit0 e cleanup PASS.
- [Confirmação posterior separada](post-run-user-confirmation.json): «todas as etapas funcionaram e consegui ver os quatro vídeos».
- [Estado de entrada](entry-state.json): hashes de638 ficheiros de evidência anteriores,74 fontes/POM e documentos anteriores copiados em original-documents.
- [Verificação documental/preservação](verification.json), [preparação para revisão](../../../../memory-bank/bolts/013-video/closure-review.md).

O relatório original continua com Test_approval=pending, que era o estado na
execução; a aprovação posterior está apenas nos novos registos. As descrições
originais content_witness são «sim». Não foram substituídas por descrições de
cenas inventadas. Capturas A/B/C/D preservadas por hash; são instantâneos aos
30 frames entregues, podem mostrar aberturas/preto (C), e não provam sozinhas
conteúdo/movimento dos quatro vídeos. A confirmação pessoal posterior é a
atestação explícita do utilizador. Contadores presented não medem pinturas/FPS;
amostras paradas antes de EOF não substituem auditoria integral dos conteúdos.

Regressão aceite JDK21:1686/0/0/0,29XML;34 testes do presenter. JAR/fontes
inalterados, sem build repetido. Portas de intenção/frames controladas; UNWIRED
recusado. App/UDP/assembler/tick ficam para IMP-023. Negativos anteriores e R17
sem causa conhecida preservados. Bolt in-progress, completed=null; Fillmore e
integração pendentes, sem DONE nem novos gates externos.
