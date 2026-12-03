# TASK-035 — Corrigir o momento de aprendizagem de candidatos do overlay

## 1. Identificação

- ID: TASK-035
- Fase: PHASE-02, correção planeada depois do fecho de EXTRA-01.
- Estado: DONE
- Dependências: [TASK-034](TASK-034.md), que depende da aprendizagem implementada na [TASK-033](TASK-033.md).
- Fonte: [REQ-025](../../../specs.md#req-025), [IMP-036](../../../add.md#imp-036) e [especificação de origem](../../../memory-bank/intents/001-ott-streaming/units/002-overlay/aprendizagem-tardia-de-candidatos-a-reparacao.md).

## 2. Objetivo e âmbito

Adiar a aprendizagem de candidatos a novas adjacências até uma perda confirmada deixar um único vizinho `ACTIVE`. O sobrevivente fornece o snapshot pela sessão atual. A reparação autónoma continua a consumir a cache válida apenas com zero `ACTIVE`. A alteração concentra-se no gestor de vizinhos, descoberta, testes diretamente afetados e contrato temporal documentado. [Bolt](../../../memory-bank/bolts/036-overlay/bolt.md)

## 3. Critérios de aceitação

- [x] Antes de uma perda confirmada que deixe exatamente um vizinho direto ACTIVE, o nó não aprende candidatos a novas adjacências, mesmo quando arranca com apenas um vizinho.
- [x] Após a perda elegível, apenas o vizinho ACTIVE sobrevivente pode fornecer candidatos, através de uma consulta nova e correlacionada. Aprender o candidato não inicia reparação.
- [x] Quando perde o último vizinho ACTIVE, o nó pode usar o candidato válido pelo IMP-035. Informação ausente, expirada, conflitante ou obsoleta não provoca dial inválido, incluindo expiração durante a resolução.
- [x] V-035 demonstra os dois grafos com bootstrap parado, aprendizagem entre as mortes, reparação única em isolamento e sessões saudáveis preservadas. Preservar as garantias dos V-033 e V-034, os limites e o protocolo existente.

## 4. Validação e fecho

V-035 combina testes com relógio controlado, os dois cenários de TCP com perdas sequenciais e regressão Java 21. Evidência, revisão técnica e integração são registadas quando ocorrerem. A revisão ADR cobre a mudança de momento da aprendizagem antes de Implement. [Plano V-035](../../../memory-bank/bolts/036-overlay/bolt.md)

## Model para revisão — 2026-12-03T11:26:54Z

[Modelo](../../../memory-bank/bolts/036-overlay/ddd-01-domain-model.md).

Model documental preparado para revisão: aprendizagem só após perda confirmada
≥2→1 ACTIVE, sobrevivente exato e consulta nova; reparação apenas em isolamento,
por Q-C-20/ADR-035. Q-C-61 propõe perdas correntes confirmadas incluindo NODE_LEAVE
remoto, excluindo shutdown local e callbacks antigos. Q-C-62 propõe janela enquanto
persistir o mesmo sobrevivente único, refresh pelas quotas existentes, fecho ao
regressar redundância/isolamento/substituição/shutdown e retenção de observações
já aceites só até ao TTL original. Nenhuma proposta está aprovada.

Correlação local com a perda/SourceKey/consulta, watermark preservado na mesma
Session, TTL60 s desde início da consulta e revalidação da prova antes do dial
mesmo sem tick. Respondente pode servir QUERY com aprendizagem fechada/cache
vazia. Produção futura prevista continua NeighborManager.java/NeighborDiscovery.java;
viabilidade das APIs e qualquer necessidade fora do âmbito serão apresentadas emADR
antes de código. Não se analisaram fontes ou testes Java nesta etapa.

V-035/M01–M24 planeados, não executados; V-033/V-034 históricos preservados.
RegressãoJDK21, manual humano aplicável, revisão técnica final e integração futuros;
G-EXTRA-ADR temporal pendente antes deImplement, sem gate externo adicional.
Fechos históricos preservados; R17 e recusa original sem causa exata estabelecida.
Sem Design/ADR/Implement/Test, Java/Maven/GUI/CORE, commits, push ou outro IMP.
036-overlay in-progress,current_stage=model,stages_completed=[],completed=null;
história008 continua planned/implemented=false.25complete,1in-progress,10planned.

Pendência documental herdada IMP-036-LOCAL-01 (2026-12-03T11:31:27Z): V-ADD real não aprovado;
[patch de quatro metadados, não aplicado](../../../experiments/construction/036-overlay/model-01/validation-diagnosis-02/result.json) passou verificação de
aplicabilidade e V-ADD apenas numa cópia isolada. Erros já presentes na entrada;
validador/código/históricos preservados. Resolver antes do fecho, sem gate novo.

## IMP-036 — Design para revisão; LOCAL-01 resolvida (2026-12-03T11:47:26Z)

[Design](../../../memory-bank/bolts/036-overlay/ddd-02-technical-design.md).

Model e recomendações Q-C-61/62 aprovados; apenas Design autorizado.
Design para revisão: contexto local imutável de perda/sobrevivente capturado
por cada QueryContext, commit serial da autorização antes dos efeitos, nova
consulta pós-perda e cancelamento só lógico das antigas. Responder a QUERY é
independente da autorização de aprendizagem do respondente. Watermark continua
na mesma SourceIdentity, sem reset por janela; TTL60 s começa na consulta,
com prazo lógico2 s e quotas/tickets/cadência herdados.

A janela fecha em redundância/isolamento/substituição/shutdown sem apagar
claims já aceites. A prova selecionada pelo recovery conserva geração/âncora/
prazo originais e não exige a fonte ou a janela ainda abertas. Após DNS e antes
de admitir connect, revalidar contexto exato, vencedor, isolamento/lifecycle,
endpoint/AVAILABLE, TTL e orçamento da tentativa; tick não é condição para
expirar. Atualização da cache não amplia o prazo antigo. Operações físicas
admitidas continuam reservadas até término real; sem novos budgets/filas.

Produção futura prevista: só NeighborManager.java e NeighborDiscovery.java;
A01–A08 emADR devem conferir APIs, predicados e allowlist antes deImplement.
Ausência de ponte/guarda exige proposta de âmbito prévia, não mudança inferida.
Nenhum fonte/teste Java foi analisado ou alterado; V-035/M01–M24/D01–D24,
regressões pertinentes/V-033/V-034/JDK21, manual humano antes de aprovar Test,
revisão técnica final e integração continuam futuros. Design não aprovado;
G-EXTRA-ADR temporal pendente, sem novo gate externo. Sem ADR/Implement/Test,
Maven/build/aplicações/GUI/CORE, fecho, commits, push ou outro IMP.

LOCAL-01 resolvida só após patch documental exclusivo de4 caminhos e V-ADD na
árvore real0 erros; originais e negativos preservados. Os corpos/valores dos
três fechos históricos ficaram iguais;014-core continua planned, só blocks
corrigido. Fechos históricos intactos; R17 e recusa original sem causa exata.
036-overlay in-progress,current_stage=design,stages_completed=[model],completed=null;
história008 planned/implemented=false.25complete,1in-progress,10planned.

## IMP-036 — revisão ADR com Q-C-63/64 propostas (2026-12-03T12:08:23Z)

[Revisão A01–A08](../../../memory-bank/bolts/036-overlay/adr-review.md).

Revisão A01–A08 nas APIs e assinaturas compiladas preparada, não aprovada.
Há ponte serial e identidade suficientes dentro de NeighborManager.java e
NeighborDiscovery.java; a janela deve atualizar-se sem up/retire do mesmo Peer,
preservando watermark/TTL. resolve já posta o resultado DNS no owner, mas
não revalida eligible antes de connect; o predicado existe em OverlayRecovery,
com prova/prazo originais, e já é usado antes de HELLO/ACTIVE. Guarda ausente
localizada no gestor autorizado, sem necessidade de alterar recovery/transporte.

Duas propostas apresentadas antes de código: Q-C-63 conserva watermark de
snapshot validado mesmo com filtros da cache (accept é void); Q-C-64 propõe
observação local limitada DiscoveryAccepted dentro dos mesmos dois caminhos
para provar a cache entre mortes nas JVMs App. A CLI não tem candidates e não
há Received18/19; vídeo/sleep não substituem a prova. Três testes adicionais
diretamente afetados apresentados: OverlayNodeMonitoringTest, routing/RecoveryTest
e integration/MultiStreamIntegrationTest. Mudanças de contrato/allowlist não
foram aplicadas ou presumidas aprovadas. A assimetria não exige cache recíproca.

ADR-037 Proposta registra o delta temporal parcial de034/035; Q-C-20, protocolo,
admissão cooperativa, recursos físicos/quotas e lifecycle herdados preservados.
Model/Design aprovados; G-EXTRA-ADR temporal e Q-C-63/64 pendentes da aprovação
própria da revisão. LOCAL-01 validada resolvida. V-035/D01–D24, regressões
pertinentes/V-033/V-034/JDK21, manual humano antes de aprovar Test, revisão final
e integração continuam obrigatórios e não executados nesta etapa.79 hashes
fontes/POM intactos, nenhum Java alterado; javap/leitura estática não são testes.
R17/recusa original sem causa exata. Sem Implement, fecho, commits, push ou
outro IMP; nenhum gate externo novo.036 emADR,stages_completed=[model,design],
completed=null,história008 planned/implemented=false.25complete,1in-progress,10planned.

## IMP-036 — Implement pendente; Q-C-65 proposta (2026-12-03T12:44:06Z)

[Walkthrough](../../../memory-bank/bolts/036-overlay/implementation-walkthrough.md). ADR-037/A01–A08/Q-C-63/64 formalizadas antes deJava;
G-EXTRA-ADR satisfeito, LOCAL-01 continua resolvida. Produção só2caminhos,
6testes autorizados. Janela pós-perda e watermark preservado; guarda apósDNS
sem tick; DiscoveryAccepted imutável/limitado, observado até console das JVMs.
Migrações preservam asserções funcionais/prazos; ausência/lista vazia do evento
não avançam o ensaio. Negativos e117ficheiros de evidência anteriores intactos.

Focused2/0/0/0;6classes168/0/0/0;controlos adicionais117/0/0/0.
**clean verify JDK21:1736/1/0/0,33XML; BUILD FAILURE.** +15testes,0removidos.
Única falha:OttApplicationTest.D11a exige rejeição de cache sem perda ACTIVE,
fora dos8caminhos aprovados. Todas as6classes autorizadas passaram na regressão.
Não há novoJAR. [Q-C-65](../../../experiments/construction/036-overlay/implement-01/q-c-65-proposal/README.md):patch exclusivo não aplicado, git apply --check
passou; ampliar só um caminho de teste e substituir a expectativa pré-perda por
oráculos de ausência de aprendizagem, conservando handshake/CLI/fecho/prazos.
Aguardar autorização antes de tocar nesse ficheiro; não repetir para obter verde.

Implement não aprovado;current_stage=implement,stages_completed=[model,design,adr],
completed=null,história008 planned/implemented=false.25complete,1in-progress,10planned.
V-035/Test/manual/revisão final/integração pendentes; consolidação global exige
regressão verde. R17 e recusa original sem causa exata estabelecida; diagnóstico
atual não explica as falhas históricas. Sem Test,manual,fecho,commits,push,outroIMP.

## IMP-036 — Q-C-65 aplicada; Implement reapresentado (2026-12-03T12:54:52Z)

[Walkthrough](../../../memory-bank/bolts/036-overlay/implementation-walkthrough.md). Q-C-65 registada antes da alteração no ADD/Design/docs07,
índices e dúvidas:9caminhos Java,2produção/7testes. Aplicado **exclusivamente** o
patch aprovado em OttApplicationTest.D11a. Restantes78fontes/POM idênticos à entrada;
produção e outras6classes intactas. Asserções funcionais/prazos preservados.

Resultados JDK21 em diretórios novos: **D11a1/0/0/0; classe54/0/0/0;
clean verify1736/0/0/0,33XML,BUILD SUCCESS**. Mesmos1736casos do negativo anterior,
0casos adicionados/removidos por Q-C-65. Novo JAR de Implement por SHA-256:
`67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81` (760988bytes).
[Resultados/JAR](../../../experiments/construction/036-overlay/implement-q-c-65-01/README.md),79fontes/POM e logs/XML fixados porhash.
Negativo1736/1/0/0 e todos os anteriores preservados, sem os substituir pelo verde.

Implement continua **pendente de revisão/aprovação**. current_stage=implement,
stages_completed=[model,design,adr],completed=null;história008planned/implemented=false.
V-035 consolidado, manual humano antes de aprovar Test, revisão final e integração
continuam pendentes. G-EXTRA-ADR satisfeito, LOCAL-01 resolvida, sem novo gate.
Não se atribui a causa atual às falhas históricas de D11a/R17 ou à recusa original.
Sem avanço a Test,manual,fecho,commits,push,outroIMP. Fechos históricos intactos.

## IMP-036 — V-035 consolidado em Test (2026-12-03T15:58:10Z)

Utilizador aprovou Implement, incluindo Q-C-65, e autorizou Test. Versão fixada
com 79 fontes/POM e JAR SHA-256
`67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`.
Regressão aprovada com 1736 testes, zero falhas, erros e ignorados, 33 XML.
Suplementares com nove verificações controladas e seis variantes JVM/TCP reais.
Os dois grafos aprenderam entre mortes com bootstrap parado. O losango concorrente
convergiu para um TCP. O assimétrico preservou a sessão saudável. Sem intervalo
para aprender, os dois sobreviventes ficaram isolados. Negativos preservados,
incluindo as duas falhas iniciais de configuração do auxiliar. R17 e D11a
históricos e recusa original de Play continuam sem causa estabelecida.
[Relatório Test](../../../memory-bank/bolts/036-overlay/ddd-03-test-report.md) · [Roteiro pessoal](../../../experiments/construction/036-overlay/test-manual-tools/README.md)

Test pendente da repetição pessoal e aprovação. `current_stage: test`,
`stages_completed: [model, design, adr, implement]`, `completed: null`.
História 008 continua planeada. Revisão final e integração pendentes para DONE.

## IMP-036 — Test aprovado e fecho preparado (2026-12-03T16:02:49Z)

O utilizador aprovou Test e V-035/D01–D24. Luis confirmou as nove etapas pessoais
nos dois grafos com o JAR fixado e bootstrap parado. Os 68 ficheiros enumerados
no relatório conferem com os hashes. O original e os negativos foram preservados.
Regressão JDK21 com 1736 testes, zero falhas, erros ou ignorados e 33 XML.
As causas históricas de D11a, R17 e recusa original de Play continuam por estabelecer.

As cinco etapas estão aprovadas. A revisão final e a integração da versão revista
continuam pendentes. Bolt `in-progress`, `current_stage: test`, `completed: null`.
[Relatório Test](../../../memory-bank/bolts/036-overlay/ddd-03-test-report.md) · [Pacote de revisão](../../../memory-bank/bolts/036-overlay/closure-review.md)

## IMP-036 e TASK-035 — DONE (2026-12-03T16:13:38Z)

O utilizador confirmou a validação final do pacote e autorizou o fecho.
Versão `9336b391be717752c59a5ab09e5d8c188511d4b3` integrada por fast-forward em `main` local. O arquivo Git da
base integrada confirmou os 79 hashes Java/POM, JAR, relatório manual, delta e
2001 ficheiros de evidência. V-ADD passou com zero erros. Test e V-035/D01–D24
estão aprovados, com 1736 testes JDK21 sem falhas e as nove confirmações de Luis.
O bolt 036 e a história 008 estão `complete`. O plano mantém 26 bolts completos
e 10 planeados. [Registo de fecho](../../../memory-bank/bolts/036-overlay/closure-walkthrough.md)
