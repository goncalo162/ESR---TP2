---
stage: test
bolt: 036-overlay
created: "2026-12-03T15:58:10Z"
status: accepted
accepted: "2026-12-03T16:02:49Z"
---
# IMP-036 — Test e V-035 aprovados

Implement, incluindo o patch exclusivo Q-C-65, foi aprovado pelo utilizador.
O utilizador aprovou Test e V-035/D01–D24 após a repetição pessoal dos dois grafos
por Luis. Revisão final e integração da versão revista continuam pendentes.

1. A regressão JDK21 da versão aprovada executou **1736 testes, zero falhas,
   erros e ignorados**, em 33 XML. D11a e os 54 testes da classe passaram. Fixámos
   79 fontes e POM e o JAR SHA-256
   `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`.
   Reutilizámos os resultados exatos da regressão, pois as entradas conservaram os
   mesmos hashes. [Versão e regressão](../../../experiments/construction/036-overlay/test-01/fixed-artifact.json)
2. O auxiliar controlado exercitou nove verificações, incluindo resposta expirada
   no limite de 2 s sem tick, cooldown através da reabertura e TTL durante flush.
   No callback pós-DNS, conflito, endpoint diferente, refresh da prova antiga e
   perda de isolamento impediram `connect`. O controlo válido admitiu um.
   [Resultados controlados](../../../experiments/construction/036-overlay/test-01/controlled-runs/run-01/result.json)
3. Seis variantes automáticas correram com JVMs e TCP reais. Os dois grafos
   passaram nas ordens de morte e de IDs previstas. O losango livre registou
   iniciações de C e S na mesma execução e um TCP físico no listener de S.
   Sem intervalo entre as perdas, os sobreviventes ficaram `NO_CANDIDATE`.
   O bootstrap ficou parado. No assimétrico, a sessão S–R1 permaneceu a mesma
   nos dois sentidos. [Relatório JVM/TCP](../../../experiments/construction/036-overlay/test-01/real-jvm-runs/20261203T155445Z-sgg12aj6/report.json)
4. Cada oráculo indica o alcance da prova e distingue rig controlado,
   processo/transportes reais e a composição histórica App com fixtures.
   [Mapa V-035/D01–D24](../../../experiments/construction/036-overlay/test-01/V-035-D01-D24.md)

## Ensaio pessoal de Luis

Luis confirmou as nove etapas no ensaio de 3 de dezembro de 2026, que passou com
63 verificações registadas e sem erros de cleanup ou processos pendentes. Os 68
ficheiros enumerados no relatório conferem com os hashes. O próprio relatório tem
SHA-256 `42ce419e71aba6b7a1b7fa81ea2f90b7375c2ca862b20ba1239563b4dcff76ee`. A aprovação posterior de Test está num registo separado.
[Relatório original](../../../experiments/construction/036-overlay/test-manual-runs/20261203T155931Z-uw62o58q/report.json) · [Aprovação explícita](../../../experiments/construction/036-overlay/test-acceptance-01/acceptance.json)

| Etapa | Observação | Hora | Resposta | Resultado verificado |
| --- | --- | --- | --- | --- |
| 1 | Versão | `15:59:36 UTC` | `sim` | JDK21 e manifesto de 79 fontes/POM conferidos. SHA-256 do JAR fixado. |
| 2 | losango-C-menor / arranque | `15:59:47 UTC` | `sim` | Topologia inicial ACTIVE, caches vazias e bootstrap parado antes da primeira morte. |
| 3 | losango-C-menor / primeira perda | `15:59:51 UTC` | `sim` | R1 morreu. C ficou apenas com R2 e aceitou S como AVAILABLE após o Down de R1. |
| 4 | losango-C-menor / reparação | `15:59:55 UTC` | `sim` | R2 morreu. C iniciou reparação em isolamento com a prova de R2. Um TCP físico C–S. |
| 5 | losango-C-menor / fecho | `15:59:58 UTC` | `sim` | BOOT, C e S saíram 0, R1/R2 saíram -9. Leitores terminados e portas TCP reutilizáveis. |
| 6 | assimetrico-C-menor / arranque | `16:00:03 UTC` | `sim` | Topologia inicial ACTIVE, caches vazias e bootstrap parado antes da primeira morte. |
| 7 | assimetrico-C-menor / primeira perda | `16:00:05 UTC` | `sim` | R2 morreu. C ficou apenas com R3 e aceitou R1 como AVAILABLE. R1 manteve S/R3 e cache vazia. |
| 8 | assimetrico-C-menor / reparação | `16:00:10 UTC` | `sim` | R3 morreu. C iniciou reparação em isolamento com a prova de R3. Um TCP C–R1 e a sessão saudável S–R1 preservada nos dois sentidos. |
| 9 | assimetrico-C-menor / fecho | `16:00:12 UTC` | `sim` | BOOT, C, S e R1 saíram 0, R2/R3 saíram -9. Leitores terminados e portas TCP reutilizáveis. |


As duas primeiras tentativas do auxiliar JVM falharam na configuração do perfil
SERVER. A primeira tinha só um fluxo. A segunda reutilizava o mesmo ficheiro
nas duas entradas. Foram arquivadas. A configuração passou a usar duas fixtures
distintas com validação offline antes de cada grafo. Os negativos de Implement,
a regressão anterior com D11a falhado e os restantes relatórios históricos foram
preservados. As causas das falhas históricas de D11a, R17 e da recusa original de
Play continuam por estabelecer.

A revisão técnica final e a integração da versão revista continuam obrigatórias
para DONE. G-EXTRA-ADR está satisfeito e LOCAL-01 resolvida. O bolt permanece
`in-progress`, com as cinco etapas aprovadas e `completed: null`.
[Pacote de revisão final](closure-review.md)
