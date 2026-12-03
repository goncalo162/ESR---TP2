---
bolt: 036-overlay
created: "2026-12-03T16:02:49Z"
status: archived-after-closure
---
# IMP-036 — pacote preparado para revisão final

O fecho foi autorizado após a validação do utilizador e a integração em `main`
local foi verificada. As pendências abaixo descrevem o momento da preparação.
[Estado de fecho](closure-walkthrough.md)

Implement, Test e V-035/D01–D24 foram aprovados pelo utilizador. O ensaio pessoal
de Luis confirmou as nove etapas. O bolt permanece `in-progress` e DONE depende
da revisão final e da integração da versão revista. [Relatório Test](ddd-03-test-report.md)

## Versão para revisão

- Base Git `126fa2f71bb879f507c5096b4ed5c09e4df9dcb5`. O delta a rever contém os dois ficheiros de
  produção e os sete de teste autorizados, incluindo a exceção exclusiva Q-C-65.
  SHA-256 do delta `f5d43ec795b47e08c9c08a1acd5ed521d3db214a1ccb393130e7b4df8100c502`.
  [Diff dos nove ficheiros](../../../experiments/construction/036-overlay/test-acceptance-01/source-delta.patch)
- JAR `ott-streaming-1.0-SNAPSHOT.jar`, 760988 bytes,
  SHA-256 `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`. Os 79 hashes Java/POM conferem com a árvore de trabalho e o
  arquivo da regressão. [Artefacto fixado](../../../experiments/construction/036-overlay/test-01/fixed-artifact.json)
  · [Manifesto Java/POM](../../../experiments/construction/036-overlay/test-01/source-POM-sha256.json)
- `clean verify` JDK21 com **1736 testes, zero falhas, erros ou ignorados** e 33 XML.
  O mesmo artefacto foi usado nos nove controlos suplementares, seis variantes
  JVM/TCP e no manual de Luis. [Regressão](../../../experiments/construction/036-overlay/implement-q-c-65-01/regression-01/result.json)
  · [Mapa D01–D24](../../../experiments/construction/036-overlay/test-01/V-035-D01-D24.md)
- Relatório pessoal de Luis SHA-256 `42ce419e71aba6b7a1b7fa81ea2f90b7375c2ca862b20ba1239563b4dcff76ee`. As nove confirmações e a
  aprovação posterior estão registadas separadamente do original.
  [Relatório original](../../../experiments/construction/036-overlay/test-manual-runs/20261203T155931Z-uw62o58q/report.json) · [Aceitação](../../../experiments/construction/036-overlay/test-acceptance-01/acceptance.json)

## Pontos para revisão

1. Conferir autorização serial na transição de pelo menos dois para um `ACTIVE`,
   correlação perda/Session/token/consulta e preservação do watermark, TTL e
   reservas físicas entre janelas. [ADR-037](adr-037-aprendizagem-pos-perda.md)
   · [Walkthrough](implementation-walkthrough.md)
2. Rever a guarda pós-DNS antes de `connect` e a prova original usada por recovery
   em isolamento. Conferir `DiscoveryAccepted` imutável, limitado e emitido
   depois da aceitação, com os alvos `AVAILABLE` da consulta atual.
   [Design](ddd-02-technical-design.md) · [Ensaios controlados](../../../experiments/construction/036-overlay/test-01/controlled-runs/run-01/result.json)
3. Verificar os dois grafos com bootstrap parado. No losango, C aprende S via R2
   após a morte de R1 e inicia C–S após perder R2. No assimétrico, C aprende R1 via
   R3 após a morte de R2 e inicia C–R1 após perder R3. A sessão saudável S–R1 mantém
   o `connectionId` em ambos os lados. [Losango](../../../experiments/construction/036-overlay/test-manual-runs/20261203T155931Z-uw62o58q/losango-C-menor/04-repaired.json)
   · [Assimétrico](../../../experiments/construction/036-overlay/test-manual-runs/20261203T155931Z-uw62o58q/assimetrico-C-menor/04-repaired.json)
4. Conferir que Q-C-65 substitui apenas a expectativa pré-perda de D11a,
   preservando os prazos e demais asserções. Os negativos históricos de D11a,
   R17 e da recusa original de Play continuam sem causa estabelecida.
   [Patch exclusivo](../../../experiments/construction/036-overlay/implement-01/q-c-65-proposal/resolution.patch)

O manual observa o plano de controlo em JVMs independentes com TCP real e
`OverlayNode`/`BootstrapServer` do JAR. Os ensaios da App com TCP/UDP e fixtures
estão identificados na regressão. Permanecem preservados o negativo de D11a em
Implement, os negativos dos rigs, as duas falhas iniciais de configuração do
auxiliar JVM e os relatórios anteriores. [Inventário de preservação](../../../experiments/construction/036-overlay/test-acceptance-01/preserved-evidence-sha256.json)

## Condições para DONE

- [x] Model, Design, ADR, Implement e Test aprovados.
- [x] V-035/D01–D24 e nove etapas pessoais de Luis aprovados.
- [ ] Registar a revisão técnica final desta versão, com o revisor e o resultado.
- [ ] Identificar a integração da versão revista e conferir a correspondência
  com os hashes aprovados.

TASK-035 continua IN PROGRESS e o bolt tem `completed: null`. O historial de
PHASE-02 e dos bolts anteriores conserva o estado já registado.
