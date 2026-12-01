---
stage: test
bolt: "013-video"
status: complete
accepted_at: "2026-12-01T15:08:21Z"
created: "2026-12-01T14:39:29Z"
---
# IMP-022 — Test/V-023/U20/G-GUI aprovados; fecho para revisão

O utilizador aprovou explicitamente Test, V-023 e U20/G-GUI após a
[execução pessoal de Luis](../../../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json), com sete etapas técnicas e
sete confirmações humanas, janela real e exit0. [Aceitação](../../../experiments/construction/013-video/test-acceptance-01/acceptance.json)
e [confirmação posterior separada](../../../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
«todas as etapas funcionaram e consegui ver os quatro vídeos». O relatório,
logs, capturas e hashes originais permanecem intactos, incluindo o campo
Test_approval=pending à data da execução. Nenhuma aprovação foi inserida no original.

[Fecho preparado para revisão](closure-review.md); Fillmore e integração
continuam pendentes. Bolt in-progress, sem autorização de fecho/commits/push/outro IMP.

## Summary

- **U01–U19:**34/34 oráculos automáticos aprovados, zero falhas/erros/skips;
  [matriz consolidada](../../../experiments/construction/013-video/test-acceptance-01/U01-U20-matrix.md)
  e [nomes/XML/proveniência](../../../experiments/construction/013-video/test-acceptance-01/V-023-consolidated.json).
- **Regressão JDK21:**1686/0/0/0,29XML, BUILD SUCCESS, executada em Implement
  e preservada. São1652 históricos+34 atuais. [Resultado e comando](../../../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json),
  JDK21.0.13.1/Maven3.6.3. Não se repetiu build nesta etapa: todas as74 fontes
  Java/POM coincidem com os inputs da regressão aceite; JAR promovido por cópia
  idêntica. Não se apresenta reutilização como nova execução.
- **Roteiro auxiliar:** [ensaio automático](../../../experiments/construction/013-video/test-manual-runs/20261201T144536Z-4f2172cc/report.json)
  passou sete etapas técnicas com o JAR fixado, quatro admissões/retiradas,
  amostras reais dos quatro vídeos, fontes4/4 fechadas e worker/feeder terminados.
  `kind=automated`, `manual_human_complete=false`, G-GUI false. Não substitui U20.
- **Negativos do lançador:** [headless recusado](../../../experiments/construction/013-video/test-01/headless-control.json)
  como GUI_UNAVAILABLE e modo human recusado sem terminal. Não são bugs novos
  nem prova de janela; os logs/runs ficam preservados.
- **Cobertura percentual:** não medida nesta consolidação;34 oráculos e mapeamento
  funcional não são percentagem de cobertura de linhas/ramos.

## Versão fixada

[Manifesto completo](../../../experiments/construction/013-video/test-01/fixed-artifact.json),
com74 hashes Java/POM e os quatro binários completos aprovados por SHA-256.

| Artefacto | SHA-256 |
| --- | --- |
| StreamingClient.java | `4a4176fdcd2af71cdd6e09462671880965d353dd9f31f0ca7af5903caf418697` |
| VideoPlayer.java | `40da056f50c3eff7961efe06c1652e469228287da6965c9ba927f46876778365` |
| VideoPlayerTest.java | `acb61d7a52f8abb605b7de0beef13852d9e39fc5156f20cbd5f89d235b9efc04` |
| JAR,711038bytes | `98ec54ef46b11b7237493c8a67c58b0dc8573ca6e2dca240ac803576fe376b85` |

JAR: `experiments/construction/013-video/test-01/ott-streaming-1.0-SNAPSHOT.jar`.
Os binários A/B/C/D completos estão disponíveis e foram comparados com os hashes
aprovados. Dimensões A384×288 e B/C/D640×360. Contagens integrais históricas
500/5965/8880/7342 não são contagens de reprodução deste roteiro; o ensaio atual
apresentou amostras e parou antes de EOF. A prova humana exige observar os quatro
conteúdos até serem identificáveis, com mínimo30 imagens por sessão.

O contador presented mede entregas à vista, não frames fisicamente pintados
ou FPS. Só a observação gráfica pessoal pode confirmar conteúdo/movimento.

## Test Files

- [x] VideoPlayerTest.java —34 testes U01–U19, incluindo os três novos controlos
  de IOException+cleanup RuntimeException/Error e recuperação com cleanup normal.
- [x] Todos os31 oráculos anteriores preservam os mesmos corpos/asserções/prazos.
- [x] U20 — janela real, seleção, Stop e X; sete etapas pessoais confirmadas,
  com a confirmação posterior explícita sobre os quatro vídeos e recursos terminados.

## Acceptance Criteria Validation

- ✅ Presenter: intenção única, retirada confirmada, correlação/época/revisão,
  slots limitados, decoder guardado, EDT e recursos/falhas com oráculos atuais.
- ✅ UNWIRED é recusa; sem intenção admitida ou vídeo operacional.
- ✅ Janela com A/B/C/D: repetição pessoal de Luis e confirmação posterior do utilizador.
- ✅ V-023/U20/G-GUI e Test aprovados explicitamente pelo utilizador.

O auxiliar usa ControlPort com uma intenção controlada e fila1; não usa owner
ou subscrição reais de routing. Fecha VideoSource antes de responder RELEASED.
Oferece frames completos de JPEGs reais; APIs públicas de FrameAssembler são
usadas apenas como builder de valores opacos de fixture, sem ingress UDP/tick.
UiPort/VideoPlayer são reais no manual gráfico. As portas e limitações estão
identificadas no roteiro e no report, sem substituir UNWIRED por sucesso real.

## Issues Found / preservados

Mantidos negativos originais de oráculo U10, fecho da vista e cleanup inesperado
Q-C-56/U12/U17, com fontes/logs/XML anteriores. Não se reescreveram resultados,
se alteraram fontes aprovadas ou relaxaram asserções/prazos para obter verde.
O R17 histórico continua sem causa estabelecida; regressão e integração com
métricas controladas não demonstram essa causa. Remoções da demo mantidas.

App/UDP/assembler/tick continuam reservados a IMP-023, com conferência prévia de
contratos/âmbito. O fecho de recursos observado no ensaio refere-se ao cliente,
feeder/fontes e janelas do ensaio, não a uma aplicação OTT integrada. Limites
de raster não garantem consumo total da JVM/decoder.

## Execução gráfica pessoal e limites da evidência

| Etapa | Prova registada |
| --- | --- |
| 1 | JDK/JAR/fontes74 e hashes dos quatro binários; portas controladas identificadas |
| 2 | UNWIRED → UNAVAILABLE, sem intenção admitida ou imagens; primeira janela fechada |
| 3 | A:172 ofertas/172 entregas, Stop e fonte fechada |
| 4 | B:68 ofertas/67 entregas, Stop e fonte fechada |
| 5 | C:112 ofertas/112 entregas, Stop e fonte fechada |
| 6 | D:120 ofertas/120 entregas, Stop e fonte fechada |
| 7 | X pessoal;4 admissões/4 retiradas;4 fontes abertas/4 fechadas, fila0, feeder/worker terminados e janelas dispostas |

As sete etapas têm technical_pass e human_confirmed verdadeiros. As quatro
capturas PNG coincidem com os hashes dos eventos video_ready. São instantâneos
aos30 frames entregues: C mostra preto e B/D mostram aberturas. Não se infere
conteúdo identificável de todas as capturas, movimento, pinturas/FPS ou EOF.
Os content_witness originais dizem «sim»; a confirmação pessoal posterior
explicita que todas as etapas funcionaram e os quatro vídeos foram vistos,
sem reescrever as respostas ou inventar descrições de cenas.

## Pendências do fecho

- [x] Test/V-023/U20/G-GUI e manual pessoal aprovados pelo utilizador.
- [ ] Revisão final Fillmore desta versão.
- [ ] Integração da versão revista e autorização para executar o fecho.

current_stage=test, stages_completed=[plan,implement,test], completed=null.
Sem fecho, commits, push ou início de outro IMP nesta autorização; não há
novo gate externo. TASK-023/unidade005/PHASE-05 mantêm-se em progresso.

## Fecho posterior autorizado — 2026-12-01T15:16:14Z

Fillmore aprovado por confirmação do utilizador, versão integrada na main local,
bolt concluído pela cascata oficial. [Fecho](closure-walkthrough.md).
A aprovação de Test e os originais mantêm-se; pendências acima eram do checkpoint
anterior. App/UDP/assembler/tick ficam IMP-023, R17 sem causa conhecida. Sem push.
