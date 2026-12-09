---
stage: test
bolt: "030-core"
implementation: "IMP-027"
status: approved
created: "2026-12-09T13:21:33Z"
updated: "2026-12-09T13:21:33Z"
---
# IMP-027 — Aceitação de V-026-B

Em 9 de dezembro de 2026, Luis confirmou que os testes passaram, informou
que os logs ficaram fora do Git e autorizou o fecho. A etapa Test fica
aceite com base nessa confirmação. G-CORE permanece sem registo de
verificação próprio.

| Condição prevista | Evidência por arquivar |
| --- | --- |
| B1 — Inversão sustentada de RTT | RTT, custos, observações, permanência e confirmação da troca. |
| B2 — Ruído junto do limiar | Série de amostras e eventos que permita verificar a ausência de oscilações. |
| B3 — Falha TCP | Cronologia da falha, recuperação e interrupção observada. |

O Plan prevê três repetições por condição. Os resultados por repetição, o
`metrics.csv`, os logs e a identificação do JAR utilizado estão por
arquivar. O relatório de Implement regista 14/14 controlos offline, cujo
log também está por arquivar. O fecho usou a confirmação de Luis e a
documentação disponível, sem uma nova execução dos ensaios.
[Plan](implementation-plan.md) · [Implement](implementation-walkthrough.md)
