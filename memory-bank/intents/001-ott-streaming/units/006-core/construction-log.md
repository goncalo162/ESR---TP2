# Construction — 006-core

- **2026-12-09T18:59:07Z** — Luis autorizou o fecho administrativo de
  PHASE-06. Os seis bolts de CORE estão encerrados e as pendências
  técnicas de TASK-026 e TASK-027 mantêm-se.
  [Decisão de fecho](../../../../../docs/phases/PHASE-06-CORE-VALIDATION.md#decisão-de-fecho--9-de-dezembro-de-2026)

- **2026-12-03T16:40:43Z** — `014-core` iniciado em Plan. O âmbito de IMP-024 é a preparação do cenário 1.
- Plan de `014-core` preparado para revisão, com modo de apresentação no canvas e nos terminais CORE. O atraso de `030-core` e o roteiro de `032-entrega` ficaram como notas para as etapas futuras. A extensão CORE de V-035 em `015-core` foi apresentada como proposta. Nenhum ensaio CORE foi executado nesta etapa.
- **2026-12-03T16:47:46Z** — Plan de `014-core` revisto e reapresentado. O roteiro do `032-entrega` acompanha o arranque e a operação normal, com logs de observação. O `030-core` mantém a alteração de atraso como ensaio técnico. A ampliação proposta para `015-core` fica como ensaio técnico separado de V-026-A.
- **2026-12-03T16:51:44Z** — O utilizador aprovou o Plan revisto de `014-core` e autorizou apenas Implement. V-025-A, G-CORE e G-GUI aguardam a sessão real.
- **2026-12-03T16:55:59Z** — Implement de `014-core` reapresentado. Cinco perfis aceites pelo JAR fixado em JDK21, 13 hashes conferidos e filtro de apresentação verificado. V-025-A, G-CORE e G-GUI aguardam Test em CORE real.
- **2026-12-03T17:01:20Z** — O utilizador aprovou Implement de `014-core`, incluindo os cinco comandos de arranque corrigidos, e autorizou apenas Test. A aprovação de Test depende da observação pessoal em CORE.
- **2026-12-03T17:09:22Z** — CORE 1 com cenário 1. O ensaio automático registou preflight, cinco JVMs READY, frames em duas janelas X11 e cinco pares de códigos de saída zero. A sessão mantém uma nova execução interativa para a observação de Luis. V-025-A, G-CORE e G-GUI aguardam confirmação pessoal. [Resultados](../../../../bolts/014-core/test-walkthrough.md)
- **2026-12-03T17:17:54Z** — Luis confirmou o ensaio pessoal positivo e revisto e autorizou o fecho de Test e do bolt. V-025-A, G-CORE e G-GUI aceites. Cinco saídas Java/awk zero. A primeira recusa de Play em C1 ficou registada, com causa desconhecida. [Confirmação e resultados](../../../../bolts/014-core/test-walkthrough.md)
- **2026-12-03T17:20:25Z** — `014-core` concluído após integração local da versão revista `bb5e684` e confirmação de 69 hashes. IMP-024 DONE. TASK-025 continua em curso, com V-025-B no 029-core. [Fecho](../../../../bolts/014-core/closure-walkthrough.md)

## 2026-12-05T15:41:31Z —029-core/IMP-025 iniciado apenas emPlan

Base8f88fd2a7179ad818198c94b1f7ece722c5bbaeb,main limpo antes de escrever.
Dependências014/028 e unidade005 concluídas. Plano proposto com allowlist,
B01–B12,janelas/Stops/poda,PCAPs direcionais,contadores,fontes,limites,manual e
Denji previsto. [Plan](../../../../bolts/029-core/implementation-plan.md).
12payloads do manifesto conferidos:10sources originais presentes e2media A/B
transitórios ausentes;equivalentes completos nos recursos porSHA conferidos.
Histórico reportava13ficheiros incluindo controlo;nenhuma medição atual daí inferida.
LOCAL01/02 para aprovação. Só validação documental/preservação,nãoV-025-B.
G-CORE,manual,revisão final e integração pendentes. TASK-025 IN PROGRESS;
stages_completed vazio,sem Implement,sessão,Java/topologia/infraestrutura,
staging,commits,push ou outroIMP.

## 2026-12-05T16:37:16Z —029-core/IMP-025 Implement para revisão

Aprovação explícita dePlan/LOCAL01/02:3repetições,60s,metaoperacional7s,nãoSLA.
Ferramentas offline na allowlist,parserindependente,PCAPs direcionais,chaves/bytes,
contadoresPCAP corroboradosporvideo real.49 testes offline passaram;negativos
28/2falhas,43/1falha+1erro e43/1falha preservados. Correções de pipe/PID não
reabremJava;recusa de prova física sem/proc é explícita.
Docker desktop-linux falha por socket ausente,runtime temporário antigo ausente.
Prova afetada interrompida antes de iniciarCORE/JVM/captura. Nenhuma instalação
ou infraestrutura nova. Manual preparado,não executado;metrics.csv só cabeçalho.
[Implement](../../../../bolts/029-core/implementation-walkthrough.md) pendente
de revisão/aceitação. G-CORE/V-025-B,manual humano,Test,Denji e integração pendentes.
ConferirA+B antes de fecharTASK-025;sem staging,commits,push,uploads ou fecho.

## 2026-12-07T19:26:50Z — 029-core retomado em CORE real

CORE 9.2.1, JDK 21 gráfico e 13 hashes do cenário conferidos. Três
execuções técnicas negativas preservadas. Correções na seleção, nos
marcadores de fase e na elegibilidade antes de Play. Passaram 52 testes
offline. A lacuna 601 em W1 foi reproduzida num diagnóstico separado à
saída de S e à entrada de R. O último diagnóstico observou Play aceite
nos dois clientes. Causas da lacuna e da recusa anterior em C2 por
estabelecer. Sessões removidas e processos próprios terminados.
Implement continua em revisão. [Evidência](../../../../bolts/029-core/implementation-walkthrough.md)

## 2026-12-07T19:49:57Z — diagnóstico JFR autorizado e repetição canónica

Instrumentação limitada a três ficheiros e JAR separado. Controlos JDK21
conferidos, com 19 testes pertinentes sem falhas. 601 percorreu o pipeline
instrumentado e os sete fragmentos chegaram a ambos os PCAPs. Diagnóstico
inconclusivo. Com o JAR aprovado, W1/W2/W3 completaram e a análise reprovou
por faltas de sequências e fragmentos. C2 avançou em W3 e o último Stop
foi seguido de silêncio nas três capturas. Implement e TASK-025 em curso.
[Resultados e versões](../../../../bolts/029-core/implementation-walkthrough.md)

## 2026-12-07T20:05:21Z — confirmação do estado do 029-core

Luis confirmou a permanência em Implement e o registo de V-025-B
reprovado. A correlação, os resultados parciais e os negativos ficam
preservados. A proposta de diagnóstico em R fica pendente de investigação
separada com autorização própria. G-CORE e Test continuam pendentes.
O manual de Luis precede a aprovação de Test. Revisão Denji e integração
precedem o fecho.
[Estado do bolt](../../../../bolts/029-core/bolt.md#decisão-de-estado--7-de-dezembro)

## 2026-12-07T20:39:44Z — resultado do diagnóstico separado em R

Instrumentação limitada a `StreamForwarder.java` e `UdpTransport.java`
num JAR separado, aplicado apenas em R. Passaram os 11 testes focados
JDK21 e os controlos de ingresso e saída em loopback. Na sessão CORE,
601 foi recebido na JVM e rejeitado por cache expirada de S antes da
fila para C1. A causa foi observada nessa sessão. As faltas anteriores
e os casos inconclusivos ficam preservados. Implement continua aberto.
[Resultados e negativos](../../../../bolts/029-core/implementation-walkthrough.md)

## 2026-12-08T00:11:45Z — Implement aprovado e Test aberto no 029-core

Luis aprovou Implement e as três repetições técnicas de V-025-B.
O manual pessoal está preparado para o mesmo JAR. G-CORE, aprovação de
Test, revisão final de Denji e integração permanecem pendentes.
[Relatório de Test](../../../../bolts/029-core/test-walkthrough.md)

## 2026-12-08T00:23:28Z — Test, V-025-B e G-CORE aprovados no 029-core

Luis aprovou as sete confirmações pessoais com o JAR revisto. A análise
das capturas e o registo posterior de remoção da sessão ficam associados.
DONE fica dependente do parecer final de Denji e da integração.
[Relatório de Test](../../../../bolts/029-core/test-walkthrough.md) · [Pacote para Denji](../../../../bolts/029-core/closure-review.md)

## 2026-12-08T00:29:49Z — fecho do 029-core / IMP-025 / TASK-025

Luis confirmou o parecer final de Denji. A versão `94f2b52` foi integrada
em `main` local e os hashes conferiram. IMP-025 e TASK-025 ficam DONE.
A unidade permanece em curso e o 015-core continua planeado.
[Fecho](../../../../bolts/029-core/closure-walkthrough.md)

## 2026-12-08T00:37:14Z — Plan do 015-core / IMP-026

Luis selecionou o 015-core. O Plan define os ensaios técnicos V-026-A,
o mapeamento no cenário 2 e a preparação do volume e do JDK gráfico.
A extensão V-035 continua sujeita a aprovação separada. Implement e as
execuções CORE aguardam revisão do Plan.
[Plan](../../../../bolts/015-core/implementation-plan.md)

## 2026-12-08T10:19:03Z — Implement de V-026-A para revisão

Luis aprovou o Plan e as três repetições por condição. Perfis e coletor
A1–A6 preparados. Preflight real confirmou 26 percursos, o volume e
o JDK21 gráfico. O ensaio de fumo A6 passou, com negativos preservados.
V-026-A consolidado, G-CORE, manual, revisão de Waheed e integração
permanecem pendentes. A extensão V-035/D22 fica em proposta separada.
[Implement](../../../../bolts/015-core/implementation-walkthrough.md)

## 2026-12-08T10:39:08Z — Implement de A1–A6 aceite e extensão V-035/D22 para revisão

Luis aprovou Implement de A1–A6 e o âmbito da extensão. O perfil e
o coletor separados foram preparados e o preflight real passou. A série
completa e o manual aguardam a etapa Test. G-CORE, revisão de Waheed e
integração precedem o fecho.
[Implement](../../../../bolts/015-core/implementation-walkthrough.md)

## 2026-12-08T11:30Z — Série técnica de Test de IMP-026 executada

Luis aprovou Implement, incluindo D22, e abriu Test. A série em CORE real
usou o JAR aprovado. A1–A6 tiveram 5 PASS, 5 FAIL e 8 INCONCLUSIVE.
D22 passou 3/3 e cada etapa tem prova separada. As 21 sessões fecharam
com confirmação. O manual pessoal está preparado. V-026-A, Test, G-CORE,
Waheed e integração continuam pendentes.
[Relatório de Test](../../../../bolts/015-core/test-walkthrough.md)

## 2026-12-08T11:42Z — D22 aprovado tecnicamente e A2 revisto

Luis confirmou D22 (3/3). A leitura de `ss` foi corrigida com os dois
originais IPv4 mapeados. A primeira repetição revista de A2 foi inconclusiva
antes do corte e a segunda passou com corte efetivo e a sessão alternativa
intacta. A5 tem observações IP e overlay datadas separadamente. Luis fará
o manual completo depois da nova evidência técnica restante. Test continua
pendente. [Revisão por caso](../../../../../experiments/construction/015-core/test-a2-01/follow-up.md)

## 2026-12-08T15:27Z — Série complementar de Test de IMP-026

Luis aceitou a primeira repetição válida de A2. Duas repetições adicionais
com corte efetivo passaram e completaram 3/3. A1 ficou em 3/3 e A3, A4
e A6 em 2/3. A5 validou a recolha em CORE e manteve `FAIL`. Oito fechos
confirmados, incluindo o de A6 observado na continuação. O bolt fica
em Test com o manual, V-026-A, G-CORE, Waheed e integração pendentes.
[Matriz consolidada](../../../../../experiments/construction/015-core/test-follow-up-01/matrix.json)

## 2026-12-08T15:41Z — Repetições em falta de A3, A4 e A6

Luis aceitou A1, A2 e D22 como 3/3. A3, A4 e A6 chegaram a 3/3 técnico
e a tentativa inconclusiva de A3 ficou preservada. Quatro fechos
confirmados. A5 aguarda aprovação da proposta de perfil com um relay de
vídeo e caminho IP alternativo. V-026-A, Test, o manual, G-CORE, Waheed
e integração continuam pendentes.
[Matriz atual](../../../../../experiments/construction/015-core/test-completion-01/matrix.json) · [Proposta A5](../../../../../experiments/construction/015-core/test-completion-01/a5-profile-proposal.md)

## 2026-12-08T15:54:53Z — Perfil isolado de A5 executado

Luis aceitou A3, A4 e A6 como 3/3. O perfil A5 aprovado teve três
cortes físicos em sessões CORE novas e os fechos conferiram. Os três
casos preservaram C1↔R2, observaram os dois percursos IP alternativos
e receberam frames novos de R2. R1↔R2 reconectou com outro tuplo. O
oráculo manteve FAIL por falta de prova da ordem. IMP-026 permanece em
Test. V-026-A, manual, G-CORE, Waheed e integração ficam pendentes.
[A5](../../../../../experiments/construction/015-core/test-a5-profile-01/report.md)

## 2026-12-08T16:18:12Z — Oráculo A5 revisto e V-026-A consolidado tecnicamente

Luis aprovou os quatro auxiliares da revisão A5. Passaram os controlos
offline e as três repetições CORE, todas na classe de reconvergência IP
seguida de reconexão R1↔R2. Os três fechos conferiram e o histórico ficou
preservado. O manual pessoal precede a aprovação de Test. G-CORE, Waheed
e integração mantêm-se pendentes.
[Prova A5 revista](../../../../../experiments/construction/015-core/test-a5-oracle-01/report.md)

## 2026-12-08T16:29:55Z — Fecho de IMP-026 e 015-core

Luis aprovou Test e G-CORE, dispensou o manual completo e confirmou o
parecer final de Waheed. O commit revisto foi integrado em `main` local
com os hashes conferidos. IMP-026 está DONE. A TASK-026 segue em curso
até V-026-B no 030-core.
[Fecho](../../../../bolts/015-core/closure-walkthrough.md)

## 2026-12-09T13:21:33Z — Fecho de IMP-027 e 030-core

Luis confirmou que os testes passaram, informou que os logs ficaram fora
do Git e autorizou o fecho. IMP-027 está DONE. A TASK-026 continua em curso
para consolidar a evidência da parte B. O parecer de Waheed sobre a
versão ensaiada fica por documentar.
[Fecho](../../../../bolts/030-core/closure-walkthrough.md)

- **2026-12-09T13:26:56Z** — Início do Plan de `016-core` / IMP-028 para V-027.
- **2026-12-09T13:28:07Z** — Plan proposto para revisão com o mapa do cenário 3,
  quatro casos de V-027 e os hashes do XML, JAR e dos quatro conteúdos conferidos.
  A prova em CORE real e G-CORE continuam pendentes.
  [Plan](../../../../bolts/016-core/implementation-plan.md)

- **2026-12-09T13:32:29Z** — Luis aprovou o Plan com quatro casos e três
  repetições por condição, mantendo C3.2 e C3.4 com prova explícita.
  Autorizou apenas Implement.
- **2026-12-09T13:45:20Z** — Implement para revisão. Onze perfis aceites
  pelo loader em JDK21 e 22 controlos offline aprovados. V-027, G-CORE,
  manual humano, Fillmore e integração aguardam as etapas próprias.
  [Implement](../../../../bolts/016-core/implementation-walkthrough.md)

- **2026-12-09T13:49:19Z** — Luis aprovou Implement e autorizou Test,
  com três repetições por condição em CORE real. A matriz técnica deve
  ser revista antes do manual pessoal.

- **2026-12-09T14:08:58Z** — Matriz técnica da série reduzida por Luis
  a uma repetição por condição: três FAIL e um INCONCLUSIVE em CORE.
  As oito sessões abertas tiveram fecho confirmado. V-027, Test,
  G-CORE e o manual pessoal ficam pendentes.
  [Matriz](../../../../bolts/016-core/test-walkthrough.md)

- **2026-12-09T14:16:44Z** — Correlacionadas as 436 chaves duplicadas de
  C3.2 e as perdas de autoridade de C3.1/C3.4. C3.3 teve um corte
  com guarda satisfeita e recuperação por R3. A repetição ficou FAIL
  pelo baseline e a matriz inicial foi preservada.
  [Diagnóstico](../../../../../experiments/scenario-3/test-correlation-01/report.md)

- **2026-12-09T14:40:57Z** — Revalidação local de `016-core`: 23/23 oráculos,
  1/1 teste dos carimbos e os onze perfis aprovados pelo loader JDK21.
  SHA-256 de todos os ficheiros da repetição C3.1-r1 conferidos. A série CORE
  continua com 3 FAIL e 1 INCONCLUSIVE; nenhuma sessão ou observação manual
  foi repetida. O validador AI-DLC ficou indisponível por falta de `fs-extra`.
  Test, V-027, G-CORE e a revisão humana continuam pendentes.

- **2026-12-09T14:51:09Z** — Por autorização explícita de Luis, `016-core`
  e a etapa Test encerrados administrativamente. A matriz mantém 3 FAIL e
  1 INCONCLUSIVE; V-027 e G-CORE não foram aprovados. A revisão humana e o
  parecer de Fillmore continuam pendentes, e TASK-027 permanece em curso.
  [Registo](../../../../bolts/016-core/closure-walkthrough.md)
