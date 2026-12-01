---
stage: test
bolt: "027-video"
status: complete
accepted_at: "2026-12-01T12:24:07Z"
created: "2026-12-01T12:18:43Z"
---

# IMP-021 — Test aprovado; manual pessoal de Luis confirmado

O utilizador aprovou explicitamente Test, V-022 e o manual de Luis. As sete
etapas pessoais foram conferidas no relatório indicado, com exit0 e hashes
correspondentes ao JAR fixado. [Registo de aceitação](../../../experiments/construction/027-video/test-acceptance-01/acceptance.json).
O relatório anterior foi [preservado integralmente](../../../experiments/construction/027-video/test-acceptance-01/original-documents/ddd-03-test-report.md).

O fecho foi depois autorizado e executado: [closure-walkthrough.md](closure-walkthrough.md).
Waheed reviu e aprovou esta versão, confirmado pelo utilizador; versão revista
integrada localmente em main antes da cascata. Bolt/história complete,
implemented=true, TASK-022 DONE; unidade/fase em progresso, sem gates externos
adicionais. A integração da biblioteca com App/player/scheduler não é alegada.

## Resultados e proveniência

1. **V-022/F01–F20:** 20/20 famílias, 40/40 testes de FrameAssemblerTest,
   sem falhas, erros ou skips. A [matriz](../../../experiments/construction/027-video/test-01/F01-F20-matrix.md)
   liga cada família aos nomes exatos do XML via [consolidação](../../../experiments/construction/027-video/test-01/V-022-consolidated.json).
   Vetores independentes, clock controlado e fronteira real do codec para
   malformados; sem DTO impossível fabricado por reflexão/Unsafe.
2. **Regressão completa JDK21:** [clean verify de Implement](../../../experiments/construction/027-video/implement-01/regression-01/result.json),
   1652 testes, zero falhas/erros/skips, 28 XML, BUILD SUCCESS, Java21.0.13.1 e
   Maven3.6.3. Comando na pasta Projeto: `mvn -o -B -ntp clean verify`, com
   `JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64`. São1612 históricos intactos
   mais40 novos. Não foi repetido nesta etapa: todas as73 fontes Java/POM e o
   JAR correspondem por hash aos inputs/artefacto da execução aceite. Não se
   apresenta essa reutilização como nova execução. Cobertura de linhas/ramos
   não medida nesta consolidação; mapeamento funcional não é percentagem JaCoCo.
3. **Roteiro auxiliar:** [ensaio automático](../../../experiments/construction/027-video/test-manual-runs/20261201T121537Z-cf0f7420/report.json)
   com sete etapas técnicas aprovadas, exit0, operador Codex. Verificou origem
   do FrameAssembler no JAR fixado, fontes, reordenação/imutabilidade, tick sem
   entrada, READY expirado/ordenação, overflow/M→D→O, contexto, 512/MAX, recusa,
   reentrância e cleanup. `kind=automated`, `manual_human_complete=false`.
4. **Verificador:** [quatro controlos negativos](../../../experiments/construction/027-video/test-01/verifier-controls/result.json)
   rejeitados como esperado, incluindo falha com exit0 e confirmação humana
   sem terminal. Uma run parcial ou só um PASS textual não comprova o manual.

## Manual pessoal de Luis — sete etapas confirmadas

[Relatório original](../../../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json)
(`kind=human`, operador Luis), 2026-12-01T12:21:37.619226+00:00 até
2026-12-01T12:21:53.928240+00:00. `technical_complete=true`,
`manual_human_complete=true`, `wrapper_exit=0`; fontes/POM sem divergências.
SHA-256 do relatório: `d1c14fd527a070f5e23cddcf741fe9ad25582e4fdd4a2c3dfd46ce66397a7103`.

1. JDK21, fontes e JAR fixados — `sim`, resultado técnico positivo.
2. Reordenação e bytes imutáveis — `sim`, resultado técnico positivo.
3. Expiração sem novos datagramas/accept — `sim`, resultado técnico positivo.
4. Ordenação e prazo próprio de READY — `sim`, resultado técnico positivo.
5. Overflow e manutenção antes da expulsão — `sim`, resultado técnico positivo.
6. Contexto antigo inerte e nova época confiada — `sim`, resultado técnico positivo.
7. 512/MAX, recusa, reentrância e fecho — `sim`, resultado técnico positivo.

Os seis logs e roteiros executados foram conferidos pelos hashes, exit0 e
marcadores PASS/origem correta da classe no JAR. O campo `Test_approval=pending`
no report original regista o estado ao executar; não foi alterado. A decisão
posterior do utilizador está apenas no novo registo de aceitação. O mesmo se
aplica às pendências históricas de `test-01`; originais preservados.

## Versão fixada

O [manifesto](../../../experiments/construction/027-video/test-01/fixed-artifact.json)
identifica todas as73 fontes/POM e a proveniência do JAR. O JAR foi copiado
integralmente da regressão aceite, sem recompilar ou alterar código aprovado.

| Artefacto | SHA-256 |
| --- | --- |
| FrameAssembler.java | `8b6208dda05714cf12b15a541d895a1ac37f1c7cb1e5ee153938a11b696f9ad7` |
| FrameAssemblerTest.java | `5a0d2e853a9eee4c05923c73d04827ce97a0109e0e0ee5a0f36704c0d12681de` |
| JAR fixado, 670789 bytes | `76c61122deef69387e4fcd111d33957ed1139146d0212a7295b48afd71620b96` |

JAR: `experiments/construction/027-video/test-01/ott-streaming-1.0-SNAPSHOT.jar`.
Relatórios históricos, negativos e fontes anteriores conservados. A verificação
final de hashes/âmbito e V-ADD fica em `test-01/verification.json` e `test-01/v-add.md`.

## Aceitação funcional e limites

Os oráculos cobrem bytes completos sob permutações, perda/overflow contabilizados,
fim limitado por prazo, conflitos/finalização, ring512/MAX e isolamento por
stream/época. O manual mostra um subconjunto verificável desses contratos;
não substitui os40 testes ou prova uma composição de streaming.

FrameAssembler é biblioteca autónoma: contexto confiado explícito, sink
controlado, `advanceTime`/`nextDeadline`. Expiração sem datagramas requer chamada
externa; nenhum scheduler existente foi presumido ou ligado. Sem integração
App/player/scheduler, interface gráfica, reprodução de vídeo ou novo envio UDP.
Reservas de payload limitadas não são uma promessa sobre a memória total da JVM.

## Problemas e evidências preservadas

Dois ensaios JShell falharam na resolução da classe auxiliar, antes dos vetores:
`20261130T192748Z-ab0edbd9` e `20261130T192848Z-e20ee60b`. A segunda tentativa
com helper aninhado também falhou; não se atribui causa interna sem prova.
Originais, scripts, logs e reports preservados. Só o lançador auxiliar foi
alterado para compilar a unidade auxiliar em memória com Java21; o controlo
carregou a classe do JAR correto e o roteiro completo passou.

LOCAL-01 mantém a resolução documental autorizada e o V-ADD real anterior,
com originais/negativos intactos. Remoção da demo preservada. O negativo
histórico R17 inicial continua sem causa estabelecida: os sucessos controlados
e a regressão verde não demonstram essa causa. Nenhum teste histórico,
asserção ou prazo foi apagado/enfraquecido, nem houve nova correção de produção.

## Aceitação e pendências de DONE

- [x] Repetição pessoal de Luis, sete etapas e relatório conferidos.
- [x] V-022 e Test explicitamente aprovados pelo utilizador.
- [x] Revisão final de Waheed desta versão, confirmada pelo utilizador.
- [x] Integração local da versão revista, comprovada antes de DONE.

A [verificação desta atualização](../../../experiments/construction/027-video/test-acceptance-01/verification.json)
confere preservação de fontes, JAR, originais e estado pendente do bolt.

A autorização posterior permitiu DONE/commits; [fecho](closure-walkthrough.md) executado.
TASK-022 DONE, unidade005/PHASE-05 em progresso. Sem push/outro IMP; PHASE-06/07
e pendências anteriores TASK-020 não mudam.
