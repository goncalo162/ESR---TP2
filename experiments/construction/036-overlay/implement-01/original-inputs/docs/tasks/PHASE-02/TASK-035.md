# TASK-035 — Corrigir o momento de aprendizagem de candidatos do overlay

## 1. Identificação

- ID: TASK-035
- Fase: PHASE-02, correção planeada depois do fecho de EXTRA-01.
- Estado: IN PROGRESS
- Dependências: [TASK-034](TASK-034.md), que depende da aprendizagem implementada na [TASK-033](TASK-033.md).
- Fonte: [REQ-025](../../../specs.md#req-025), [IMP-036](../../../add.md#imp-036) e [especificação de origem](../../../memory-bank/intents/001-ott-streaming/units/002-overlay/aprendizagem-tardia-de-candidatos-a-reparacao.md).

## 2. Objetivo e âmbito

Adiar a aprendizagem de candidatos a novas adjacências até uma perda confirmada deixar um único vizinho `ACTIVE`. O sobrevivente fornece o snapshot pela sessão atual. A reparação autónoma continua a consumir a cache válida apenas com zero `ACTIVE`. A alteração concentra-se no gestor de vizinhos, descoberta, testes diretamente afetados e contrato temporal documentado. [Bolt](../../../memory-bank/bolts/036-overlay/bolt.md)

## 3. Critérios de aceitação

- [ ] Antes de uma perda confirmada que deixe exatamente um vizinho direto ACTIVE, o nó não aprende candidatos a novas adjacências, mesmo quando arranca com apenas um vizinho.
- [ ] Após a perda elegível, apenas o vizinho ACTIVE sobrevivente pode fornecer candidatos, através de uma consulta nova e correlacionada. Aprender o candidato não inicia reparação.
- [ ] Quando perde o último vizinho ACTIVE, o nó pode usar o candidato válido pelo IMP-035. Informação ausente, expirada, conflitante ou obsoleta não provoca dial inválido, incluindo expiração durante a resolução.
- [ ] V-035 demonstra os dois grafos com bootstrap parado, aprendizagem entre as mortes, reparação única em isolamento e sessões saudáveis preservadas. Preservar as garantias dos V-033 e V-034, os limites e o protocolo existente.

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
