# IMP-021 / 027-video — preparação de fecho para revisão

**Preparação aprovada; fecho posteriormente autorizado e executado.**
Waheed reviu e aprovou esta versão, confirmado pelo utilizador; integração
local comprovada. Estado atual em [closure-walkthrough.md](closure-walkthrough.md).
O texto abaixo conserva a preparação histórica anterior a estas confirmações.

Test foi aprovado explicitamente pelo utilizador, incluindo V-022 e o manual
pessoal de Luis. Este documento prepara o fecho; o bolt permanece
`status=in-progress`, `current_stage=test`, `completed=null`. Não foi executada
a cascata de conclusão. História004, TASK-022, unidade005 e PHASE-05 não passam
a complete/DONE por esta preparação. Nenhum outro IMP foi iniciado.

## Versão e evidência para revisão

1. **Entrega:** biblioteca autónoma FrameAssembler, apenas os dois caminhos
   Java autorizados: [produção](../../../Projeto/src/main/java/pt/uminho/esr/ott/client/FrameAssembler.java)
   e [testes](../../../Projeto/src/test/java/pt/uminho/esr/ott/client/FrameAssemblerTest.java).
   [Walkthrough](implementation-walkthrough.md), [Design](ddd-02-technical-design.md)
   e [ADR A01–A06](adr-review.md) aprovados; nenhuma alteração de código nesta
   atualização documental.
2. **Validação aceite:** [Test](ddd-03-test-report.md), V-022/F01–F20, 40/40 testes
   novos e regressão clean verify JDK21 1652/0/0/0, 28 XML. São1612 históricos
   mais40 novos. A execução de Implement foi reutilizada após conferir todos
   os73 hashes Java/POM; não se alega nova execução de Maven nesta preparação.
3. **Manual de Luis:** [original](../../../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json),
   sete etapas técnicas positivas e sete respostas `sim`, exit0. Hash do report:
   `d1c14fd527a070f5e23cddcf741fe9ad25582e4fdd4a2c3dfd46ce66397a7103`.
   [Aceitação explícita posterior](../../../experiments/construction/027-video/test-acceptance-01/acceptance.json)
   registada separadamente; nenhum report original foi editado.
4. **JAR fixado:** `experiments/construction/027-video/test-01/ott-streaming-1.0-SNAPSHOT.jar`,
   670789 bytes, SHA-256
   `76c61122deef69387e4fcd111d33957ed1139146d0212a7295b48afd71620b96`.
   [Manifesto das fontes e proveniência](../../../experiments/construction/027-video/test-01/fixed-artifact.json).

| Fonte aprovada | SHA-256 |
| --- | --- |
| FrameAssembler.java | `8b6208dda05714cf12b15a541d895a1ac37f1c7cb1e5ee153938a11b696f9ad7` |
| FrameAssemblerTest.java | `5a0d2e853a9eee4c05923c73d04827ce97a0109e0e0ee5a0f36704c0d12681de` |

## Pontos para a revisão final de Waheed

- Contexto confiado explícito; chamadas antigas inertes, rebind na mesma época
  preserva finais, apenas nova época confiada permite reinício da sequência.
- Manutenção→drenagem→overflow, READY expirado, desempate por antiguidade/ordem
  de admissão e ausência de reservas para lacunas não observadas.
- Horizonte512/MAX, limites antes de reserva/cópia, isolamento/imutabilidade;
  orçamento de payload não equivale à memória total da JVM.
- `advanceTime`/`nextDeadline`, recusa sem retry, reentrância engolida pelo sink,
  preservação do erro primário e cleanup. O chamador é responsável pelos ticks.
- Preservação dos testes, asserções, prazos, negativos e originais. A resolução
  LOCAL-01 foi o patch documental exclusivo autorizado, verificado por V-ADD
  na árvore real com validador inalterado; as remoções da demo mantêm-se.

## Limites que acompanham a entrega

Não existe integração de FrameAssembler com App/player/scheduler neste IMP.
Nenhuma reprodução de vídeo ou composição de streaming é demonstrada por
estes testes de biblioteca. A integração da versão revista no repositório,
pendente para DONE, é distinta dessa composição funcional futura.

O negativo histórico R17 inicial continua sem causa estabelecida. A integração
com métricas controladas e os sucessos de regressão não demonstram essa causa.
Os dois negativos auxiliares JShell e os ensaios anteriores ficam intactos.
Não se inventa causa nem se converte um negativo em sucesso.

## Pendências para DONE

- [x] Model, Design, ADR, Implement e Test aprovados.
- [x] V-022 consolidado e sete etapas pessoais de Luis confirmadas.
- [ ] Revisão final de Waheed desta versão, com aprovação registada.
- [ ] Integração da versão revista, com identificação e prova verificável.

Sem gates externos adicionais. A autorização atual termina na preparação para
revisão: não permite fecho, commits, push ou início de outro IMP. Nenhuma
revisão de Waheed ou integração foi presumida ou executada.
