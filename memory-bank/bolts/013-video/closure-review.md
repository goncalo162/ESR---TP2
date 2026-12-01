# IMP-022 / 013-video — fecho preparado para revisão

**Resolução posterior — 2026-12-01T15:16:14Z:** o utilizador autorizou DONE/commits e confirmou a revisão final Fillmore. Versão integrada na main local; cascata concluída com exit0. [Fecho executado](closure-walkthrough.md). A preparação abaixo é histórica e conserva as pendências existentes à sua data.

Preparado em 2026-12-01T15:08:21Z. **Test/V-023/U20/G-GUI aprovados; bolt ainda in-progress,
completed=null.** Esta preparação não executa fecho, integração, commits ou push.

## Versão para revisão final de Fillmore

[Manifesto fixado](../../../experiments/construction/013-video/test-01/fixed-artifact.json),74 fontes/POM.
[Walkthrough Implement](implementation-walkthrough.md), [Test aprovado](test-walkthrough.md)
e [aceitação consolidada](../../../experiments/construction/013-video/test-acceptance-01/acceptance.json).

| Artefacto | SHA-256 |
| --- | --- |
| StreamingClient.java | `4a4176fdcd2af71cdd6e09462671880965d353dd9f31f0ca7af5903caf418697` |
| VideoPlayer.java | `40da056f50c3eff7961efe06c1652e469228287da6965c9ba927f46876778365` |
| VideoPlayerTest.java | `acb61d7a52f8abb605b7de0beef13852d9e39fc5156f20cbd5f89d235b9efc04` |
| JAR,711038bytes | `98ec54ef46b11b7237493c8a67c58b0dc8573ca6e2dca240ac803576fe376b85` |

Somente três caminhos Java do ADD. Presenter/decoder limitado, Swing EDT,
catálogo/seleção/stop, retirada confirmada/contexto explícito, recursos e
falhas observáveis. Correção Q-C-56/U12/U17 aceite: IOException com cleanup
RuntimeException/Error → FAILED, primária/secundária preservadas, sem novo
decode. Cleanup normal com JPEG inválido permanece recuperável.

## Prova aceite

- [V-023/U01–U20](../../../experiments/construction/013-video/test-acceptance-01/V-023-consolidated.json):34 testes automáticos do presenter,1652 históricos intactos.
- [Regressão JDK21 aceite](../../../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json):1686 testes,0 falhas/erros/skips,29XML. Hashes iguais; não se repetiu build.
- [Manual pessoal Luis](../../../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json),2026-12-01T15:00:33Z–15:02:38Z: sete etapas verificadas e confirmadas, janela real, exit0.
- [Confirmação posterior do utilizador](../../../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json): «todas as etapas funcionaram e consegui ver os quatro vídeos»; aprovação explícita Test/V-023/U20/G-GUI.
- [Capturas/hashes e sessões](../../../experiments/construction/013-video/test-acceptance-01/acceptance.json): A172/B67/C112/D120 entregas à vista; Stop/retirada de cada sessão, X pessoal, fontes4/4 fechadas, worker/feeder terminados, fila0, janelas dispostas.
- [Preservação e V-ADD/diff](../../../experiments/construction/013-video/test-acceptance-01/verification.json); originais e negativos intocados.

## Limites que acompanham a revisão

ControlPort=CONTROLLED_LOCAL_INTENTION_FIXTURE; frame port=LOCAL_COMPLETE_FRAME_FIXTURE.
São portas controladas de ensaio; não usam subscrição/owner de routing reais.
FrameAssembler serve apenas para construir valores Frame de fixture pela API
pública, sem ingress UDP/tick. App/UDP/assembler/tick ficam para IMP-023 e exigem
conferência prévia de contratos/âmbito. UNWIRED continua recusa; play operacional
não foi demonstrado. Nenhuma conclusão sobre CORE ou streaming OTT completo.

As capturas são instantâneos aos30 frames entregues: C preto, B/D aberturas.
As respostas content_witness originais são «sim», sem descrição de cenas.
A atestação pessoal posterior fica separada, sem alterar capturas/relatório.
presented mede entregas à vista, não pinturas/FPS; amostras terminaram antes
de EOF, sem nova prova de leitura integral. Raster limitado não limita toda
a memória JVM/decoder. Negativos de U10, fecho e cleanup continuam preservados.
**R17 histórico permanece sem causa estabelecida**; regressão verde ou métricas
controladas não a demonstram. Remoções da demo mantidas.

## Pendências antes de DONE

- [x] Plan e Implement aprovados.
- [x] Test/V-023/U20/G-GUI e sete etapas pessoais aprovados pelo utilizador.
- [ ] Revisão final Fillmore desta versão.
- [ ] Integração da versão revista, com prova do commit integrado.

A autorização atual permite apenas preparar para revisão; não permite executar
o fecho. Sem gates externos adicionais. História005 planned, TASK-023 e
unidade005/PHASE-05 in-progress; PHASE-06/07 TODO.23 bolts complete,1 in-progress,
11 planned. Nenhum outro IMP iniciado e nenhuma integração executada.
