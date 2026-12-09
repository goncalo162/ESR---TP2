# Rastreabilidade de requisitos

> Arquitetura normativa: [add.md](../add.md). Requisitos consolidados: [specs.md](../specs.md). Este documento mantém detalhe técnico/proveniência e deve ser interpretado pela precedência do ADD; não é uma autoridade arquitetural concorrente.

As classificações atuais estão na tabela e só são promovidas a DONE quando as
tarefas e oráculos relevantes têm evidência. Com o fecho da PHASE-05,
RF-010, RF-015, RP-001, RP-003 e RP-006 estão concluídos; requisitos transversais que
dependem de PHASE-06/07 permanecem nos estados indicados na tabela. Os detalhes
e fontes estão em [02](02-REQUIREMENTS.md); V-XXX é definido em
[09](09-TESTING-STRATEGY.md).

Um requisito só passa a DONE quando todas as tarefas necessárias e os oráculos relevantes estiverem concluídos. Pode passar a IN PROGRESS com evidência parcial ou BLOCKED com causa concreta; nunca usar DONE por a documentação estar escrita. Registar ligações para evidências na coluna final durante a implementação.

Atualização documental: TASK-015/IMP-012/023-arvores DONE após integração local
4d18d1d comprovada,Test1379/0/0/0,19 XML,V-015/L01–L24,V-ADD,manual humano
Francisco30 e revisão final Denji. [Fecho](../memory-bank/bolts/023-arvores/closure-walkthrough.md)
e [prova de integração](../experiments/construction/023-arvores/integration-proof-01/README.md).
Acrescenta prova de controlo/renovação/poda/procura à ativação de IMP-011;
nenhum requisito global é promovido a DONE. Vídeo/GUI/CORE e consumidores
restantes mantêm os estados anteriores. Unidade004/PHASE-04 em progresso.
IMP-013/008-arvores/TASK-016 concluído após integração em main 447ae4b.
Bolt/história complete,implemented=true,TASK-016 DONE. Test1419/0/0/0,20 XML,
V-016/R01–R18,manual humano Luis7etapas/28checks e revisão final Fillmore
aprovados. [Fecho](../memory-bank/bolts/008-arvores/closure-walkthrough.md). Código/JAR/hashes/negativos preservados;
R17 inicial continua sem causa estabelecida e métricas controladas não a
demonstram. Estado reconciliado em 2026-11-22T23:10:04Z: **024-arvores/IMP-014 e 009-arvores/IMP-015 complete; TASK-017/018 DONE**, com V-017/S01–S18 e V-018 executadas. Manual humano e Test aprovados; revisão final de Waheed das duas versões confirmada pelo utilizador. Integração em main comprovada pelos PRs #5 (ce76726) e #6 (1ee8db6). Regressão atual JDK21: **1459/0/0/0, 21 XML**. PHASE-04/unidade004 **DONE/complete**, com coordenação de Fillmore e revisão dos três membros confirmadas pelo utilizador. Total: **17 bolts complete, 0 in-progress, 18 planned**; nenhum novo IMP iniciado. Negativos e hashes preservados. R17 inicial continua sem causa estabelecida; a integração com métricas controladas não demonstra a sua causa. G-ASSESSMENTS mantém a pendência de informação docente sobre data/conteúdo; o marco técnico concluído não prova avaliação ou submissão externa. [Evidência e proveniência das confirmações](../experiments/construction/024-arvores/closure-reconciliation-01/README.md).


| ID | Descrição | Componente responsável | Fases | Tarefas | Testes / verificações | Estado | Evidência |
|---|---|---|---|---|---|---|---|
| [RF-001](02-REQUIREMENTS.md#rf-001) | Executar nós como aplicações em máquinas IP | app/config/overlay | 01, 02 | [TASK-003](tasks/PHASE-01/TASK-003.md), [TASK-008](tasks/PHASE-02/TASK-008.md) | V-003, V-008 | IN PROGRESS | [V-003: configuração e 65 testes](../experiments/task-003-configuration-validation.md); [V-008](../memory-bank/bolts/020-overlay/test-walkthrough.md); [V-009: CLI em quatro JVMs](../memory-bank/bolts/004-overlay/test-walkthrough.md) |
| [RF-002](02-REQUIREMENTS.md#rf-002) | Entrada e saída dinâmica de nós | bootstrap/overlay/routing | 02, 04 | [TASK-006](tasks/PHASE-02/TASK-006.md), [TASK-007](tasks/PHASE-02/TASK-007.md), [TASK-008](tasks/PHASE-02/TASK-008.md), [TASK-015](tasks/PHASE-04/TASK-015.md), [TASK-016](tasks/PHASE-04/TASK-016.md) | V-006, V-007, V-008, V-015, V-016 | TODO | [V-008](../memory-bank/bolts/020-overlay/test-walkthrough.md); cobertura parcial, TASK-008 DONE ; [V-015/renovação e poda](../memory-bank/bolts/023-arvores/closure-walkthrough.md) |
| [RF-003](02-REQUIREMENTS.md#rf-003) | Estabelecer e manter X vizinhos TCP ou UDP | transport/overlay/monitoring | 02, 03 | [TASK-005](tasks/PHASE-02/TASK-005.md), [TASK-006](tasks/PHASE-02/TASK-006.md), [TASK-007](tasks/PHASE-02/TASK-007.md), [TASK-010](tasks/PHASE-03/TASK-010.md) | V-005, V-006, V-007, V-010 | IN PROGRESS | [V-005: TCP real, 18 testes](../experiments/task-005-transport-validation.md); [V-006](../memory-bank/bolts/002-overlay/ddd-03-test-report.md), [V-007](../memory-bank/bolts/003-overlay/ddd-03-test-report.md); V-010 pendente |
| [RF-004](02-REQUIREMENTS.md#rf-004) | Descobrir vizinhos por contacto conhecido | config/bootstrap/overlay | 01, 02 | [TASK-003](tasks/PHASE-01/TASK-003.md), [TASK-006](tasks/PHASE-02/TASK-006.md), [TASK-007](tasks/PHASE-02/TASK-007.md) | V-003, V-006, V-007 | IN PROGRESS | [V-003: configuração e 65 testes](../experiments/task-003-configuration-validation.md); [V-006](../memory-bank/bolts/002-overlay/ddd-03-test-report.md) e [V-007](../memory-bank/bolts/003-overlay/ddd-03-test-report.md) comprovam descoberta e vizinhança locais |
| [RF-005](02-REQUIREMENTS.md#rf-005) | Manter tabela por fluxo com custo, origem, destinos e estado | routing | 03, 04 | [TASK-011](tasks/PHASE-03/TASK-011.md), [TASK-012](tasks/PHASE-03/TASK-012.md), [TASK-014](tasks/PHASE-04/TASK-014.md), [TASK-015](tasks/PHASE-04/TASK-015.md) | V-011, V-012, V-014, V-015 | IN PROGRESS | [V-011/IMP-008 parcial](../memory-bank/bolts/021-rotas/ddd-03-test-report.md); routing/árvores restantes pendentes; [V-012 anúncios/catálogo](../memory-bank/bolts/006-rotas/closure-walkthrough.md), restantes consumidores pendentes ; [V-014/ativação](../memory-bank/bolts/007-arvores/closure-walkthrough.md), restantes tarefas pendentes ; [V-015/renovação e poda](../memory-bank/bolts/023-arvores/closure-walkthrough.md) |
| [RF-006](02-REQUIREMENTS.md#rf-006) | Suportar caminhos alternativos | routing/CORE | 03, 04, 06 | [TASK-011](tasks/PHASE-03/TASK-011.md), [TASK-012](tasks/PHASE-03/TASK-012.md), [TASK-016](tasks/PHASE-04/TASK-016.md), [TASK-026](tasks/PHASE-06/TASK-026.md) | V-011, V-012, V-016, V-026 | IN PROGRESS | [V-011/IMP-008 parcial](../memory-bank/bolts/021-rotas/ddd-03-test-report.md); routing/árvores restantes pendentes; [V-012 anúncios/catálogo](../memory-bank/bolts/006-rotas/closure-walkthrough.md), restantes consumidores pendentes |
| [RF-007](02-REQUIREMENTS.md#rf-007) | Servir vários clientes em simultâneo | routing/streaming/client | 04, 05, 06 | [TASK-014](tasks/PHASE-04/TASK-014.md), [TASK-015](tasks/PHASE-04/TASK-015.md), [TASK-021](tasks/PHASE-05/TASK-021.md), [TASK-024](tasks/PHASE-05/TASK-024.md), [TASK-027](tasks/PHASE-06/TASK-027.md) | V-014, V-015, V-021, V-024, V-027 | IN PROGRESS | V-014/V-015/V-021/V-024 concluídos; C3.1 apresentou nos cinco clientes, mas falhou estabilidade de autoridade. V-027: 3 FAIL e 1 INCONCLUSIVE. [Matriz](../memory-bank/bolts/016-core/test-walkthrough.md). |
| [RF-008](02-REQUIREMENTS.md#rf-008) | Monitorizar a rede overlay | monitoring/experiments | 03, 06 | [TASK-010](tasks/PHASE-03/TASK-010.md), [TASK-028](tasks/PHASE-06/TASK-028.md) | V-010, V-028 | IN PROGRESS | V-028 executada (IMP-029/031-core, 2026-12-09): 6/6 oráculos PASS, eventos de rota correlacionados. [V-028](../memory-bank/bolts/031-core/test-walkthrough.md) |
| [RF-009](02-REQUIREMENTS.md#rf-009) | Atualizar rotas perante entradas, saídas e condições de rede | routing/monitoring | 03, 04, 06 | [TASK-012](tasks/PHASE-03/TASK-012.md), [TASK-015](tasks/PHASE-04/TASK-015.md), [TASK-016](tasks/PHASE-04/TASK-016.md), [TASK-017](tasks/PHASE-04/TASK-017.md), [TASK-026](tasks/PHASE-06/TASK-026.md) | V-012, V-015, V-016, V-017, V-026 |  [V-012 anúncios/catálogo](../memory-bank/bolts/006-rotas/closure-walkthrough.md); adaptação de árvores/dados/CORE pendente ; [V-015/renovação e poda](../memory-bank/bolts/023-arvores/closure-walkthrough.md) ; [V-017 executado (técnico) 2026-11-22, S01–S18 34/34 + 6 compat](../memory-bank/bolts/024-arvores/ddd-03-test-report.md)|
| [RF-010](02-REQUIREMENTS.md#rf-010) | Reencaminhar dados segundo a tabela | routing/streaming | 03, 05 | [TASK-013](tasks/PHASE-03/TASK-013.md), [TASK-019](tasks/PHASE-05/TASK-019.md), [TASK-021](tasks/PHASE-05/TASK-021.md) | V-013, V-019, V-021 | DONE | V-013, V-019 e V-021 executados e aceites; ver [V-013](../memory-bank/bolts/022-rotas/test-walkthrough.md), [V-019](../memory-bank/bolts/010-video/closure-walkthrough.md) e [V-021](../memory-bank/bolts/012-video/ddd-03-test-report.md). |
| [RF-011](02-REQUIREMENTS.md#rf-011) | Partilhar segmentos comuns e replicar nos pontos de ramificação | routing/streaming/experiments | 04, 05, 06 | [TASK-014](tasks/PHASE-04/TASK-014.md), [TASK-015](tasks/PHASE-04/TASK-015.md), [TASK-021](tasks/PHASE-05/TASK-021.md), [TASK-025](tasks/PHASE-06/TASK-025.md), [TASK-028](tasks/PHASE-06/TASK-028.md) | V-014, V-015, V-021, V-025, V-028 | IN PROGRESS | V-014/V-015/V-021/V-025-A/B concluídos. V-028 executada (031-core): O2 confirma sem duplicados no tronco. [V-028](../memory-bank/bolts/031-core/test-walkthrough.md), [V-021](../memory-bank/bolts/012-video/ddd-03-test-report.md), [V-015](../memory-bank/bolts/023-arvores/closure-walkthrough.md), [V-025](../memory-bank/bolts/029-core/closure-walkthrough.md). |
| [RF-012](02-REQUIREMENTS.md#rf-012) | Disponibilizar pelo menos dois servidores de conteúdos | config/server/app | 01, 03, 05, 06 | [TASK-003](tasks/PHASE-01/TASK-003.md), [TASK-012](tasks/PHASE-03/TASK-012.md), [TASK-020](tasks/PHASE-05/TASK-020.md), [TASK-024](tasks/PHASE-05/TASK-024.md), [TASK-027](tasks/PHASE-06/TASK-027.md) | V-003, V-012, V-020, V-024, V-027 | IN PROGRESS | Duas origens e dois conteúdos por origem foram observados no cenário ampliado, mas a aceitação de V-027 falhou: 3 FAIL e 1 INCONCLUSIVE. [Matriz](../memory-bank/bolts/016-core/test-walkthrough.md). |
| [RF-013](02-REQUIREMENTS.md#rf-013) | Cada servidor oferece pelo menos dois vídeos distintos | config/server/media | 01, 05, 06 | [TASK-003](tasks/PHASE-01/TASK-003.md), [TASK-020](tasks/PHASE-05/TASK-020.md), [TASK-024](tasks/PHASE-05/TASK-024.md), [TASK-027](tasks/PHASE-06/TASK-027.md) | V-003, V-020, V-024, V-027 | IN PROGRESS | Dois vídeos por origem foram identificados e apresentados; a estabilidade do cenário alargado não foi demonstrada em V-027 (3 FAIL e 1 INCONCLUSIVE). [Matriz](../memory-bank/bolts/016-core/test-walkthrough.md). |
| [RF-014](02-REQUIREMENTS.md#rf-014) | Usar métricas de rede para construir rotas | monitoring/routing | 03, 04, 06 | [TASK-010](tasks/PHASE-03/TASK-010.md), [TASK-011](tasks/PHASE-03/TASK-011.md), [TASK-012](tasks/PHASE-03/TASK-012.md), [TASK-017](tasks/PHASE-04/TASK-017.md), [TASK-026](tasks/PHASE-06/TASK-026.md) | V-010, V-011, V-012, V-017, V-026 |  [V-011/IMP-008 parcial](../memory-bank/bolts/021-rotas/ddd-03-test-report.md); routing/árvores restantes pendentes; [V-012 anúncios/catálogo](../memory-bank/bolts/006-rotas/closure-walkthrough.md), restantes consumidores pendentes ; [V-017 executado (técnico) 2026-11-22, S01–S18 34/34 + 6 compat](../memory-bank/bolts/024-arvores/ddd-03-test-report.md)|
| [RF-015](02-REQUIREMENTS.md#rf-015) | Entregar e reproduzir vídeo com objetivo de tempo real | server/streaming/client | 05 | [TASK-019](tasks/PHASE-05/TASK-019.md), [TASK-020](tasks/PHASE-05/TASK-020.md), [TASK-021](tasks/PHASE-05/TASK-021.md), [TASK-022](tasks/PHASE-05/TASK-022.md), [TASK-023](tasks/PHASE-05/TASK-023.md), [TASK-024](tasks/PHASE-05/TASK-024.md) | V-019, V-020, V-021, V-022, V-023, V-024 | DONE | V-019–V-024 executados e aceites; integração e reprodução das quatro streams demonstradas em [TASK-024](tasks/PHASE-05/TASK-024.md). |
| [RNF-001](02-REQUIREMENTS.md#rnf-001) | Atraso baixo e utilização eficiente de largura de banda | routing/streaming/experiments | 04, 05, 06 | [TASK-017](tasks/PHASE-04/TASK-017.md), [TASK-019](tasks/PHASE-05/TASK-019.md), [TASK-020](tasks/PHASE-05/TASK-020.md), [TASK-021](tasks/PHASE-05/TASK-021.md), [TASK-022](tasks/PHASE-05/TASK-022.md), [TASK-028](tasks/PHASE-06/TASK-028.md) | V-017, V-019, V-020, V-021, V-022, V-028 | IN PROGRESS | V-017 e V-019–V-022 concluídos; V-028 executada com tabela de condições e limitações. [V-028](../memory-bank/bolts/031-core/test-walkthrough.md), [V-017](../memory-bank/bolts/024-arvores/ddd-03-test-report.md), [V-021](../memory-bank/bolts/012-video/ddd-03-test-report.md). |
| [RNF-002](02-REQUIREMENTS.md#rnf-002) | Escalabilidade para N clientes | streaming/CORE/experiments | 05, 06 | [TASK-021](tasks/PHASE-05/TASK-021.md), [TASK-027](tasks/PHASE-06/TASK-027.md), [TASK-028](tasks/PHASE-06/TASK-028.md) | V-021, V-027, V-028 | IN PROGRESS | V-021 validou fan-out para dois sinks; V-027: 3 FAIL e 1 INCONCLUSIVE. V-028 executada: limites de 5 clientes documentados. [V-028](../memory-bank/bolts/031-core/test-walkthrough.md), [Matriz V-027](../memory-bank/bolts/016-core/test-walkthrough.md). |
| [RNF-003](02-REQUIREMENTS.md#rnf-003) | Fiabilidade sob alterações e falhas | overlay/routing/client | 02, 04, 05, 06 | [TASK-008](tasks/PHASE-02/TASK-008.md), [TASK-015](tasks/PHASE-04/TASK-015.md), [TASK-016](tasks/PHASE-04/TASK-016.md), [TASK-017](tasks/PHASE-04/TASK-017.md), [TASK-022](tasks/PHASE-05/TASK-022.md), [TASK-026](tasks/PHASE-06/TASK-026.md) | V-008, V-015, V-016, V-017, V-022, V-026 | IN PROGRESS | V-008/V-015–V-017 e V-022 concluídos; cenários adicionais de falha/alternativas permanecem em V-026/PHASE-06. [V-022](../memory-bank/bolts/027-video/closure-walkthrough.md). |
| [RNF-004](02-REQUIREMENTS.md#rnf-004) | Overlay aplicacional sobre transporte IP | transport/overlay/CORE | 02, 06 | [TASK-005](tasks/PHASE-02/TASK-005.md), [TASK-007](tasks/PHASE-02/TASK-007.md), [TASK-025](tasks/PHASE-06/TASK-025.md) | V-005, V-007, V-025 | IN PROGRESS | [V-005: TCP real, 18 testes](../experiments/task-005-transport-validation.md); [V-007](../memory-bank/bolts/003-overlay/ddd-03-test-report.md); V-025-A/G-CORE/G-GUI aceites em [014-core](../memory-bank/bolts/014-core/closure-walkthrough.md); [V-025-B aceite](../memory-bank/bolts/029-core/closure-walkthrough.md) |
| [RNF-005](02-REQUIREMENTS.md#rnf-005) | Especificação, implementação e avaliação crítica verificáveis | protocol/tests/report | 01, 02, 04, 06, 07 | [TASK-002](tasks/PHASE-01/TASK-002.md), [TASK-004](tasks/PHASE-01/TASK-004.md), [TASK-009](tasks/PHASE-02/TASK-009.md), [TASK-018](tasks/PHASE-04/TASK-018.md), [TASK-028](tasks/PHASE-06/TASK-028.md), [TASK-029](tasks/PHASE-07/TASK-029.md), [TASK-031](tasks/PHASE-07/TASK-031.md) | V-002, V-004, V-009, V-018, V-028, V-029, V-031 | IN PROGRESS | V-002/V-004/V-009/V-018 concluídos; V-028 executada (031-core) com limitações documentadas. [V-028](../memory-bank/bolts/031-core/test-walkthrough.md); restantes validações e relatório final pendentes |
| [RC-001](02-REQUIREMENTS.md#rc-001) | Usar CORE como bancada principal | CORE/experiments | 06 | [TASK-025](tasks/PHASE-06/TASK-025.md), [TASK-026](tasks/PHASE-06/TASK-026.md), [TASK-027](tasks/PHASE-06/TASK-027.md), [TASK-028](tasks/PHASE-06/TASK-028.md) | V-025, V-026, V-027, V-028 | IN PROGRESS | V-025 validado; V-027: 3 FAIL e 1 INCONCLUSIVE. V-028 executada (031-core): métricas consolidadas dos 3 cenários CORE. [V-028](../memory-bank/bolts/031-core/test-walkthrough.md), [Matriz V-027](../memory-bank/bolts/016-core/test-walkthrough.md). |
| [RC-002](02-REQUIREMENTS.md#rc-002) | Relatório em formato de artigo | report | 07 | [TASK-029](tasks/PHASE-07/TASK-029.md) | V-029 | TODO | — |
| [RC-003](02-REQUIREMENTS.md#rc-003) | Relatório com máximo de 12 páginas | report/delivery | 07 | [TASK-029](tasks/PHASE-07/TASK-029.md), [TASK-030](tasks/PHASE-07/TASK-030.md) | V-029, V-030 | TODO | — |
| [RC-004](02-REQUIREMENTS.md#rc-004) | Arquivo de código ZIP ou RAR | delivery | 07 | [TASK-030](tasks/PHASE-07/TASK-030.md) | V-030 | TODO | — |
| [RC-005](02-REQUIREMENTS.md#rc-005) | Nomes de entrega com turno e grupo | delivery | 07 | [TASK-030](tasks/PHASE-07/TASK-030.md), [TASK-031](tasks/PHASE-07/TASK-031.md) | V-030, V-031 | TODO | — |
| [RC-006](02-REQUIREMENTS.md#rc-006) | Submeter na troca de ficheiros do grupo Blackboard | equipa/Blackboard | 07 | [TASK-031](tasks/PHASE-07/TASK-031.md) | V-031 | TODO | — |
| [RC-007](02-REQUIREMENTS.md#rc-007) | Preparar duas avaliações intermédias e defesa final | experiments/report/equipa | 02, 04, 07 | [TASK-009](tasks/PHASE-02/TASK-009.md), [TASK-018](tasks/PHASE-04/TASK-018.md), [TASK-031](tasks/PHASE-07/TASK-031.md) | V-009, V-018, V-031 | IN PROGRESS | [V-009: primeiro marco técnico](../memory-bank/bolts/004-overlay/test-walkthrough.md); [V-018: segundo marco executado em 009-arvores, 44/44 checks, mvn test 1459/0/0/0](../memory-bank/bolts/009-arvores/test-walkthrough.md). Data e conteúdo oficiais pendentes |
| [RP-001](02-REQUIREMENTS.md#rp-001) | Catálogo e seleção explícita de stream | streaming/client | 01, 03, 05 | [TASK-003](tasks/PHASE-01/TASK-003.md), [TASK-012](tasks/PHASE-03/TASK-012.md), [TASK-023](tasks/PHASE-05/TASK-023.md), [TASK-024](tasks/PHASE-05/TASK-024.md) | V-003, V-012, V-023, V-024 | DONE | V-003/V-012 e os consumidores V-023/V-024 concluídos; ver [V-012](../memory-bank/bolts/006-rotas/closure-walkthrough.md), [V-023](../memory-bank/bolts/013-video/closure-walkthrough.md) e [V-024](tasks/PHASE-05/TASK-024.md). |
| [RP-002](02-REQUIREMENTS.md#rp-002) | Ativar sob pedido e podar ramo sem recetores | routing | 04 | [TASK-014](tasks/PHASE-04/TASK-014.md), [TASK-015](tasks/PHASE-04/TASK-015.md) | V-014, V-015 | IN PROGRESS | [V-014/ativação confirmada](../memory-bank/bolts/007-arvores/closure-walkthrough.md); restantes tarefas/oráculos pendentes ; [V-015/renovação e poda](../memory-bank/bolts/023-arvores/closure-walkthrough.md) |
| [RP-003](02-REQUIREMENTS.md#rp-003) | MJPEG, pacotes numerados e janela de reprodução | server/streaming/client | 05 | [TASK-019](tasks/PHASE-05/TASK-019.md), [TASK-020](tasks/PHASE-05/TASK-020.md), [TASK-022](tasks/PHASE-05/TASK-022.md), [TASK-023](tasks/PHASE-05/TASK-023.md) | V-019, V-020, V-022, V-023 | DONE | V-019/V-020/V-022/V-023 executados e aceites; ver a [estratégia de testes](09-TESTING-STRATEGY.md) e os fechos das tarefas correspondentes. |
| [RP-004](02-REQUIREMENTS.md#rp-004) | Diagnóstico do percurso antes do vídeo | routing/app | 03 | [TASK-013](tasks/PHASE-03/TASK-013.md) | V-013 | DONE | [V-013/Test1296 e manual Luis34](../memory-bank/bolts/022-rotas/test-walkthrough.md) |
| [RP-005](02-REQUIREMENTS.md#rp-005) | Testar cenários de 4, 6 e overlay complexa | CORE/experiments | 06 | [TASK-025](tasks/PHASE-06/TASK-025.md), [TASK-026](tasks/PHASE-06/TASK-026.md), [TASK-027](tasks/PHASE-06/TASK-027.md) | V-025, V-026, V-027 | IN PROGRESS | O cenário de quatro nós foi validado; o cenário complexo foi executado mas V-027 teve 3 FAIL e 1 INCONCLUSIVE. [Matriz](../memory-bank/bolts/016-core/test-walkthrough.md). |
| [RP-006](02-REQUIREMENTS.md#rp-006) | Código testável, entradas validadas e recursos limitados | config/protocol/transport/routing/client | 01, 02, 03, 04, 05 | [TASK-001](tasks/PHASE-01/TASK-001.md), [TASK-003](tasks/PHASE-01/TASK-003.md), [TASK-004](tasks/PHASE-01/TASK-004.md), [TASK-005](tasks/PHASE-02/TASK-005.md), [TASK-007](tasks/PHASE-02/TASK-007.md), [TASK-010](tasks/PHASE-03/TASK-010.md), [TASK-011](tasks/PHASE-03/TASK-011.md), [TASK-014](tasks/PHASE-04/TASK-014.md), [TASK-019](tasks/PHASE-05/TASK-019.md), [TASK-021](tasks/PHASE-05/TASK-021.md), [TASK-022](tasks/PHASE-05/TASK-022.md) | V-001, V-003, V-004, V-005, V-007, V-010, V-011, V-014, V-019, V-021, V-022 | DONE | Todas as tarefas e validações aplicáveis concluídas; V-001 segue a exceção documentada no DoD. Evidência consolidada em [09](09-TESTING-STRATEGY.md), [V-005](../experiments/task-005-transport-validation.md) e [V-021](../memory-bank/bolts/012-video/ddd-03-test-report.md). |
| [RP-007](02-REQUIREMENTS.md#rp-007) | Usar o template aprovado para o artigo | Projeto/docs/Report | 07 | [TASK-029](tasks/PHASE-07/TASK-029.md) | V-029 | IN PROGRESS | [Q-C-66](construction-duvidas.md#q-c-66--template-e-caminhos-do-artigo-do-imp-030) |
| [RP-008](02-REQUIREMENTS.md#rp-008) | Documentar comandos, logs e operação reproduzível | app/experiments/delivery | 02, 03, 05, 06, 07 | [TASK-008](tasks/PHASE-02/TASK-008.md), [TASK-013](tasks/PHASE-03/TASK-013.md), [TASK-024](tasks/PHASE-05/TASK-024.md), [TASK-025](tasks/PHASE-06/TASK-025.md), [TASK-028](tasks/PHASE-06/TASK-028.md), [TASK-030](tasks/PHASE-07/TASK-030.md) | V-008, V-013, V-024, V-025, V-028, V-030 | IN PROGRESS | V-008/V-013/V-024/V-025 concluídos. V-028 executada: comandos, logs e tabela reproduzível. [V-028](../memory-bank/bolts/031-core/test-walkthrough.md), [V-008](../memory-bank/bolts/020-overlay/test-walkthrough.md), [V-013](../memory-bank/bolts/022-rotas/test-walkthrough.md), [V-025](../memory-bank/bolts/029-core/closure-walkthrough.md) |

## Interpretação dos estados

Correção ADR-013 por instrução do utilizador: a parte bootstrap de RF-004/TASK-006 é apenas consulta inicial de localizações configuradas. Entrada/saída e unicidade de vizinhos em RF-002/003 continuam responsabilidade da overlay, não de registo central. V-006/007/009 foram alinhadas para consultas sem estado e reconexão sem bootstrap. [Codec e fixtures revalidados](../experiments/bootstrap-discovery-correction.md); nenhum requisito global é promovido a DONE por esta correção.

RF/RNF/RC são obrigações quando assim identificadas em 02; RP são escolhas/recomendações adotadas. Uma recomendação só pode ser retirada por decisão explícita sem perder cobertura de obrigações. Nenhuma tarefa fica órfã: a coluna de requisitos de cada tarefa permite navegar no sentido inverso. As verificações de entrega V-029–031 usam inspeção de artefactos e confirmação humana, não testes de aplicação.

Depois de alterar o plano, rever caminhos, dependências, requisitos ligados e o catálogo V-XXX. A validação estrutural inicial é descrita em [16](16-PLAN-VALIDATION.md).


## Extensões e matriz normativa do ADD

IMP-001: a verificação da base e os resultados do checkpoint 4 foram aprovados
pelo utilizador, com registo em 2026-11-03T21:40:56Z. [Validação atual](../memory-bank/bolts/001-base-validada/test-walkthrough.md):
149 testes aprovados (65 configuração, 66 codec, 18 transporte), 45 fixtures,
16 tipos ativos, V-ADD sem erros e teste manual com 22 checks. Luis executou
também o roteiro: [22 CHECK_PASS e MANUAL_PASS](../experiments/construction/001-base-validada/manual-smoke-luis.log).
[Fecho aprovado e aplicado](../memory-bank/bolts/001-base-validada/closure-walkthrough.md)
em 2026-11-03T21:56:48Z após integração em main (d65f947). Bolt/história/unidade
complete; nenhum requisito global é promovido a DONE.
Os estados e evidências legados acima conservam-se como histórico das TASK.

IMP-002/REQ-024: Test aprovado, incluindo repetição pessoal de Luis; [prova executada](../memory-bank/bolts/019-overlay/ddd-03-test-report.md),
com 30 chaves/sete grupos, erros agregados e construtor anterior preservado.
Clean verify/JDK21: 824 testes aprovados (740 configuração, 66 codec, 18 TCP real),
zero falhas/erros/skips; 45 fixtures intactas e manual do agente com 25 checks.
D01–D17/V-032 executados e Test aprovado: Luis repetiu em 2026-11-04T10:15:14Z,
25 CHECK_PASS/MANUAL_PASS, saída Java 0 confirmada; log pessoal separado do agente.
[Fecho concluído](../memory-bank/bolts/019-overlay/closure-walkthrough.md) em 2026-11-04T10:33:12Z:
TASK-032 DONE e bolt/história complete, revisão final confirmada por Luis e
versão revista integrada em main. G-REVIEW-032 cumprido; unidade e requisitos
globais mantêm os respetivos estados, sem antecipar consumers/GUI/CORE.

IMP-003/REQ-002–004: [Implement preparado para revisão](../memory-bank/bolts/002-overlay/implementation-walkthrough.md)
em 2026-11-04T12:04:53Z, com consulta ao grafo/identidade/endpoint e confirmação de escrita,
856 testes incrementais aprovados, M01–M18 mapeados e bytes/fixtures preservados.
Implement aprovado em 2026-11-04T12:18:01Z; [Test para revisão](../memory-bank/bolts/002-overlay/ddd-03-test-report.md)
com clean verify/JDK21/856 testes e manual Codex/34 checks, saídas 0. V-006/M01–M18
com execução técnica e Test aprovado, registado em 2026-11-04T14:05:14Z. Luis repetiu
pessoalmente em 2026-11-04T13:58:36Z–13:58:38Z, 34 CHECK_PASS/MANUAL_PASS/JAVA_EXIT=0,
mesmo JAR e log separado de Codex. [Fecho concluído](../memory-bank/bolts/002-overlay/closure-walkthrough.md)
em 2026-11-04T14:18:23Z, após revisão final atribuída a Waheed confirmada pelo utilizador,
registada em 2026-11-04T14:18:23Z, e versão revista 03345e9e1ab56ec04302676cca6fce32d168223d integrada em main.
TASK-006 DONE, bolt/história complete, implemented=true. Unidade mantém in-progress;
não promove requisito global nem demonstra HELLO/CLI, streaming ou CORE.
Código congelado desde Test; nenhuma execução Java nova no fecho.

Aliases REQ/NFR/CON/INT em [specs](../specs.md); a matriz completa está no
[ADD, secção 12](../add.md). REQ-024 é satisfeito pela nova TASK-032/V-032.
CON-008 formaliza a limitação UDP aprovada; CON-009 mantém a qualidade existente.
O índice derivado inclui as partes IMP e não transforma a cobertura documental
em implementação DONE.

IMP-004/REQ-002–004/021/NFR-004: [Model para revisão](../memory-bank/bolts/003-overlay/ddd-01-domain-model.md),
preparado em 2026-11-10T14:11:43Z, após seleção explícita e dependências integradas em
26aaa4ae6775e9c78e1d7658472ccaca0b376427. Estados, identidades, handshake, retry e oráculos M01–M22 definidos;
V-007 NÃO EXECUTADO, 155 ficheiros de Projeto/ preservados. TASK-007/bolt/história
em progresso, sem critério de implementação ou requisito global promovido.
Revisor final atribuído Denji e integração exigidos antes de DONE; parar antes de Design.

Revisão Model do IMP-004 em 2026-11-10T14:24:46Z: erro 17 explicitado na descoberta/handshake/
sessão ACTIVE, preservando correlação e identidade para consumidores futuros.
M02/M07/M11 ampliados; Q-C-05 pendente, sem aprovação de Model ou política nova
aceite por inferência. Sem alteração de cobertura executada: V-007 NÃO EXECUTADO.

IMP-004 em Design: Model revisto e Q-C-05 aprovados explicitamente em 2026-11-10T14:48:50Z.
[Design](../memory-bank/bolts/003-overlay/ddd-02-technical-design.md) preparado em 2026-11-10T15:00:14Z,
com D01–D22 ligados a M01–M22/V-007 e políticas ERROR aprovadas preservadas.
Retenção/DNS/dials/estado serial concretizados; nenhuma prova funcional nova,
alteração Java ou requisito global promovido. V-007 NÃO EXECUTADO; revisão final
atribuída a Denji e integração antes de DONE. Parar antes de ADR/Implement/Test.

IMP-004 em ADR: Design/Q-C-06 aprovados em 2026-11-10T15:13:50Z, Q-C-05 mantida.
[Revisão ADR](../memory-bank/bolts/003-overlay/adr-review.md) preparada em 2026-11-10T15:20:09Z: compatibilidade
no desenho com as ADR aceites e APIs/bytes atuais, sem comportamento implementado
por esta revisão. D01–D22 preservados; V-007 NÃO EXECUTADO. TASK/bolt/história
em progresso, revisão final Denji/integração pendentes; parar antes de Implement/Test.

## Evidência incremental IMP-004 — Implement

ADR explicitamente aprovada; Q-C-07 resolvida com reposição externa autorizada
de EventLoop/RealDeadlines. [Implement para checkpoint](../memory-bank/bolts/003-overlay/implementation-walkthrough.md)
preparado em 2026-11-10T16:12:36Z. Regressão incremental: `mvn -B -ntp test`,
903 testes (740 configuração +66 codec +31 TCP +19 bootstrap +47 vizinhança),
zero falhas/erros/ignorados. V-007 tem execução automatizada TCP local;
Q-C-05/Q-C-06 e D01–D22 preservados. Três ficheiros do IMP +1745/−0;
BootstrapServer externo +482/−142 separado, 151 ficheiros restantes preservados.
Implement ainda aguarda aprovação; Test/clean verify/JAR/manual não iniciados,
revisão final atribuída a Denji e integração pendentes. TASK/bolt/história/unidade
continuam em progresso, sem implemented=true, commits/push ou fecho.

## IMP-004 — Test preparado, aceitação pendente

Implement aprovado explicitamente pelo utilizador; [relatório Test](../memory-bank/bolts/003-overlay/ddd-03-test-report.md)
preparado em 2026-11-10T16:26:35Z. Clean verify atual: 903 testes (47 de vizinhança),
zero falhas/erros/ignorados. Manual interativo executado pelo agente Codex no
JAR verificado: 49 CHECK_PASS, MANUAL_PASS/CLEANUP_COMPLETE, saída Java 0.
XML/JAR/hash/perfis/log e instruções de repetição pessoal preservados em
experiments/construction/003-overlay/. Código aprovado e ferramentas intactos
durante Test. V-007/D01–D22 têm consolidação técnica local, com limites explícitos.
Q-C-08 continua aberta: V-ADD reprovado com três erros, sem alteração de ferramentas
ou redução do alcance. Test ainda não aprovado; revisão final humana e integração
pendentes. TASK/bolt/história/unidade permanecem em progresso, sem implemented=true,
commits/push/fecho ou GUI/CORE presumidos.

## Manual humano aprovado — Test ainda aberto

Registo de conferência em 2026-11-10T16:38:44Z.
Manual humano executado e aprovado por Francisco, confirmado pelo utilizador.
Conferência do log original: 49 CHECK_PASS distintos, zero CHECK_FAIL,
MANUAL_PASS CHECKS=49 e CLEANUP_COMPLETE; hash do JAR coincide com o clean verify
e os cinco hashes de configuração coincidem com os ficheiros da execução.
JAVA_EXIT=0 é confirmação explícita do utilizador; esse marcador não consta
do log original do driver, que foi preservado sem edição.
Test continua por aprovar até tratar V-ADD. Q-C-08 continua aberta; correção
mínima preparada e ensaiada apenas em cópia isolada, não aplicada às ferramentas.
Sem fecho/commits/push; revisão humana final e integração continuam pendentes.

[Log Francisco](../experiments/construction/003-overlay/manual-Francisco-execucao-01/manual.log) · [Conferência](../experiments/construction/003-overlay/manual-Francisco-evidence.json) · [Proposta Q-C-08](../experiments/construction/003-overlay/q-c-08-proposal.md).

## Test para aprovação — Q-C-08 resolvida

Estado registado em 2026-11-10T16:41:30Z. Patch Q-C-08 aplicado exclusivamente
como autorizado: [diff +5/−3](../experiments/construction/003-overlay/q-c-08-applied.diff), três ficheiros, restante conteúdo
local preservado. [V-ADD real](../experiments/construction/003-overlay/q-c-08-v-add-applied.log) passou: saída 0, zero erros;
validador/alcance intactos. Q-C-08 resolvida. As anteriores referências a
V-ADD reprovado são históricas. Código Java/testes/configurações sem alteração;
clean verify de 903 testes e JAR/hash/XML preservados. Manual humano Francisco
cumprido e aprovado, 49 checks/Java 0. [Checkpoint Test atualizado](../memory-bank/bolts/003-overlay/ddd-03-test-report.md).
Test ainda por aprovar, current_stage=test, completed=null; não há fecho,
commits/push ou nova integração. Revisão humana final e integração pendentes.

## IMP-004 — Test aprovado; fecho pendente

Test aprovado explicitamente pelo utilizador, registo em 2026-11-10T16:44:29Z.
903 testes do clean verify aprovados, manual humano de Francisco cumprido
(49 checks/Java 0) e V-ADD aprovado; Q-C-08 resolvida.
[Resumo/diff para revisão humana final](../memory-bank/bolts/003-overlay/final-review-summary.md).
As cinco etapas estão concluídas; bolt in-progress, current_stage=null,
completed=null. TASK/história/unidade continuam em progresso, sem implemented=true
ou DONE. Não há gates externos adicionais; faltam revisão humana final e
integração. Não executar o fecho nem fazer commits/push nesta autorização.

## Revisão final Denji aprovada — integração por autorizar

O utilizador confirmou explicitamente que Denji realizou e aprovou a revisão
humana final desta versão, sem alterações pendentes. Confirmação registada em
2026-11-10T17:00:44Z; data de execução da revisão não fornecida e não inventada.
Código permanece idêntico ao aprovado em Test; manual humano de Francisco
já cumprido, sem repetição. Q-C-08 resolvida, Test/V-ADD aprovados.
Falta integração autorizada/comprovada para poder tratar DONE. Sem staging,
commits/push, integração ou fecho nesta autorização.

[Registo da confirmação](../experiments/construction/003-overlay/denji-final-review-confirmation.json).

## Estado atual — IMP-004 fechado

Registo documental em 2026-11-10T17:12:15Z.
IMP-004/003-overlay/TASK-007 fechado documentalmente por autorização explícita
do utilizador. Integração local comprovada em main: `8db7b78`
(`8db7b78950e444f3c2917844617be4b9b236ec0f`), com 145 caminhos e hashes conferidos.
Test aprovado: clean verify/903 testes, manual humano Francisco/49 checks/Java 0
confirmado pelo utilizador, V-ADD aprovado; revisão final de Denji aprovada sem
alterações pendentes. Q-C-08 resolvida e limitada a patch/evidência na integração.
Bolt complete; história complete/implemented=true; TASK-007 DONE. A unidade
002-overlay mantém in-progress: 020-overlay e 004-overlay continuam planned,
sem início de outro IMP. Fecho documental sem alteração Java ou repetição do manual.
Sem push ou alegação de integração remota/entrega do projeto.

[Fecho documental](../memory-bank/bolts/003-overlay/closure-walkthrough.md). As referências anteriores a estados
pendentes são históricas; não descrevem o estado atual. Não se promovem
requisitos globais, PHASE-02, unidade ou intent a concluídos por este fecho.

## Extra posterior ao âmbito base

| Requisito | TASK / IMP | Estado | Evidência |
|---|---|---|---|
| [REQ-025](../specs.md#req-025) | TASK-033/034, IMP-034/035 | IN PROGRESS apenas na integração futura de vídeo | Controlo EXTRA-01 concluído: V-033/1065/Luis53 e V-034/1113/Luis66, SIGKILL reais, sessões únicas e S–R1 preservada; tarefas e PHASE-02 DONE. [Fecho IMP-035](../memory-bank/bolts/035-overlay-extra/closure-walkthrough.md). Continuidade do vídeo por validar após routing/streaming. |

## IMP-034 — fecho integrado

2026-11-11T19:45:51Z: V-033 executado (1065 testes), manual humano Luis/53 checks/saída 0 e Test aceites; revisão técnica final do validador concluída. Versão f650be02f2af10b95328f5b50c3d6941e2e75c15 integrada em main local antes do fecho. TASK-033/bolt/história DONE/complete; Q-C-19 retira arquivos TCP v1, preservando testes operacionais v2 e UDP OTT1. [Fecho](../memory-bank/bolts/034-overlay-extra/closure-walkthrough.md). Sem push. IMP-035 mantém planned e gate próprio; REQ-025 e unidade/fase continuam em curso.

## IMP-035 e PHASE-02 concluídos

Registo 2026-11-12T10:46:24Z. Aceitação explícita de fecho pelo utilizador após Test1113/
manual Luis66 e versão integrada em mainff0ef0b. [Fecho e evidência](<../memory-bank/bolts/035-overlay-extra/closure-walkthrough.md>).
Bolt/história/unidade002-overlay complete; TASK-034 e PHASE-02 DONE no âmbito
de controlo incluindo EXTRA-01. Oito bolts complete no projeto;27 planned.
005-rotas desimpedido e planned, sem início. Continuidade de vídeo nas novas
arestas fica para routing/streaming; projeto/intent não concluídos.


## IMP-008 — Model iniciado, sem validação funcional

2026-11-13T16:04:28Z: 021-rotas/TASK-011 em Model para aprovação; Q-C-26 proposta,
não decidida. REQ-005/006/014/021 e V-011 têm M01–M18 planeados no
[modelo](../memory-bank/bolts/021-rotas/ddd-01-domain-model.md), sem prova funcional
nova nem requisito global promovido. Dependências integradas; sem código alterado.
Design/ADR/Implement/Test, manual, revisão final Waheed e integração pendentes.


## IMP-008 / 021-rotas — Model aprovado; Design para revisão

Registo 2026-11-13T16:19:45Z. Utilizador aprovou Model e os três princípios de Q-C-26;
autorizou apenas Design. APIs/tipos imutáveis, limites exatos propostos, retenção,
transição atómica de época, snapshots sem upstream confirmado e D01–D22 descritos
em memory-bank/bolts/021-rotas/ddd-02-technical-design.md. Q-C-26 conserva valores
e horizonte pendentes de revisão; não são ADR aceite nem implementação.
current_stage=design, stages_completed=[model], completed=null; critérios funcionais
por cumprir. Seis caminhos mantidos, nenhum Java/Maven/socket/commit/push/outro IMP.
V-011/regressão atual/manual offline antes de aprovar Test/revisão final Waheed/
integração pendentes; sem gates externos adicionais. Unidade/PHASE-03 em progresso.
Registos de Model para aprovação acima são históricos; só Model está concluído.


## IMP-008 / 021-rotas — Design aprovado; ADR para aprovação

Registo 2026-11-13T16:41:04Z. Utilizador aprovou Design e limites/horizontes concretos de
Q-C-26, exigindo alocação por necessidade. Apenas revisão ADR autorizada.
APIs reais de LinkMetrics/NetworkMonitor/Neighbor/config e DTOs inspecionadas
estaticamente; custo já fornecido em µs/ceil, sem segunda conversão. ADD6.1,
contratos e índice recebem detalhe aprovado, sem ADR nova ou substituição.
Futura ponte de eventos/owner ainda não existe; não se presume integração pronta
nem se alarga âmbito. current_stage=adr, stages_completed=[model,design],
completed=null; revisão ADR para aprovação, Implement/Test não iniciados.
Seis caminhos preservados; nenhum Java alterado/Maven/commit/push/outro IMP.
V-011/regressão atual/manual offline antes de aprovar Test/revisão final Waheed/
integração pendentes; sem gates externos adicionais. Unidade/PHASE-03 em progresso.


## IMP-008 / 021-rotas — Implement para aprovação

Registo 2026-11-13T17:18:48Z. Revisão ADR aprovada pelo utilizador; Implement autorizado só
nos seis caminhos. Dados/custos/tabela implementados aditivamente, +851/−0 contra
cc952c5; nenhum teste anterior alterado. Incrementais novos:33/30falhas→33/27→
33/10→33/0; revisão de record:35/1→35/0. Regressão incremental07:1211/0falhas/
72erros de SocketException por sandbox; preservada. Repetição08 autorizada fora
da sandbox, mesmo código/JDK21:1211/0/0/0,14 XML,35 novos+1176 anteriores.
Walkthrough e D01–D22 em memory-bank/bolts/021-rotas/implementation-walkthrough.md.
D22 parcial: clean verify/JAR/manual offline humano/revisão final Waheed/integração
pendentes. Sem composição RoutingService/OverlayNode ou alteração de wire/caps.
current_stage=implement, stages_completed=[model,design,adr], completed=null;
Implement para revisão, Test não iniciado. História/unidade/TASK/PHASE-03 em
progresso, sem implemented=true ou fecho. Sem gates externos adicionais,
commits/push ou outro IMP. Target gerado inventariado separadamente.


## IMP-008 / 021-rotas — Test técnico executado; manual humano pendente

Registo 2026-11-13T17:43:51Z. Utilizador aprovou Implement e autorizou apenas Test. Novo
clean verify com JDK21:1211 testes/0falhas/0erros/0ignorados,14 XML,exit0.
JAR novo364704 bytes,SHA256 366210cf8c7656ad2948ae1c842796632085aaa4f09afcedcd00a49db0a0ecee,
cópia em experiments/construction/021-rotas/test-build-01/. Fontes aprovados
intactos antes/depois; nenhum Java ou teste do projeto alterado nesta etapa.
Manual técnico Codex em test-manual-runs/20261113T173843Z-92dfcjfm:43 CHECK_PASS,
MANUAL_PASS,compile0,Java0,passed=true,hashes/JAR corretos,JVM terminada.
Não conta como humano. Roteiro guiado para Luis em manual-instructions.md;
execução humana ainda inexistente/pendente. D22 parcial: manual humano antes de
aprovar Test, aprovação de Test, revisão final Waheed e integração pendentes.
current_stage=test, stages_completed=[model,design,adr,implement], completed=null;
bolt/história/TASK/unidade/PHASE-03 em progresso, sem implemented=true ou fecho.
Planeamento EXTRA-02 preexistente preservado; diff separado do Test e de target.
Sem gates externos adicionais, commits/push ou início de outro IMP.


## IMP-008 — Test/manual Luis e revisão final aceites; integração autorizada

Registo 2026-11-13T17:59:03Z. Test aprovado incluindo manual humano Luis em
20261113T174838Z-y23kpe_b:43 CHECK_PASS/MANUAL_PASS/Java0/passed=true/JVM terminada,
mesmo JAR e fontes do clean verify1211/0/0/0. Original preservado por hash.
Utilizador confirmou revisão final por Luis substituindo Waheed; não se presume
revisão de Waheed. Commits, integração e push main/fecho autorizados. Cinco etapas
concluídas; bolt/história/TASK ainda em progresso até integração comprovada;
D22 parcial só por integração. Sem novo Java/build/manual ou outro IMP.


## IMP-008 / 021-rotas / TASK-011 — fecho após integração comprovada

Registo 2026-11-13T18:09:37Z. Versão revista integrada em main: 3b7aa745cac62b71ac8ce7e036656bf7ab21692f;192 caminhos/hashes
iguais ao pacote, V-ADD0/78 numa cópia extraída do commit. Fontes/JAR e relatório
humano Luis conferidos no commit, sem overlay do diretório de trabalho.
Test1211/0/0/0,JDK21/14XML; manual humano Luis43 CHECK_PASS/MANUAL_PASS/Java0/
passed=true/JVM terminada aceites. Revisão final Luis confirmada pelo utilizador,
substituindo Waheed. D22 cumprido; fecho explicitamente autorizado.
Bolt/história complete, implemented=true, TASK-011 DONE. Dez bolts complete,
25 planned, nenhum em execução. Unidade003-rotas/PHASE-03 continuam em progresso;
006-rotas apenas desimpedido, sem início ou autorização para outro IMP.
Código/JAR/logs originais preservados, sem repetição de build/manual. EXTRA-02
preexistente e target gerado fora dos commits. Publicação main autorizada,
resultado só será declarado após push efetivo; nenhum force push.


## IMP-009 / 006-rotas — Model iniciado, para revisão

Registo 2026-11-14T11:54:45Z. Opção1 do utilizador autoriza apenas Model. Base limpa
164ac0dc477c02bc7fde816c761d137ee18ea55d, Denji/main alinhados; dependências
004-overlay/021-rotas e unidade002-overlay complete, IMP-007 transitivo complete.
JAR e seis hashes revistos do IMP-008 conferidos. Modelo de anúncios/catálogo,
validação/path, gerações, cache/quotas, épocas, callbacks e M01–M22/V-012 preparados.
Q-C-28 propõe composição em OverlayNode/OverlayNodeRoutingTest além dos quatro
caminhos; Q-C-29 propõe concretização de geração/retirada/publicidade/saturação.
Ambas pendentes, sem ADD/ADR/âmbito alterado por inferência. current_stage=model,
stages_completed=[],completed=null; critérios funcionais por cumprir. V-012,
regressão/manual atuais, revisão final Denji e integração pendentes. Sem gates
externos adicionais. Sem análise/alteração Java, Maven, sockets, commits/push
ou outro IMP. Unidade003-rotas/PHASE-03 permanecem em progresso.
Artefacto: memory-bank/bolts/006-rotas/ddd-01-domain-model.md; evidência em
experiments/construction/006-rotas/. Parar antes de Design.

## IMP-009 / 006-rotas — Model aprovado; Design para revisão

Registo 2026-11-14T12:31:20Z. Utilizador aprovou Model, Q-C-28 Opção1 e princípios Q-C-29.
ADD/IMP-009 agora explicita seis caminhos: os quatro originais mais OverlayNode
java e OverlayNodeRoutingTest java, compondo routing no owner/lifecycle existentes.
Design propõe limites de cache/pendências/quotas/tickets, ordens de retirada e
publicação por geração, preservação de TTL e tratamento de callbacks antigos.
D01–D32/V-012 planeados, nenhum executado. Só Model concluído; current_stage=design,
stages_completed=[model], completed=null. ADR/Implement/Test não iniciados.
V-012, regressão atual, manual humano antes de aprovar Test, revisão final atribuída
a Denji e integração pendentes; sem gates externos adicionais. Nenhum Java,
Maven, sockets, commit/push ou início de outro IMP. Parar antes de ADR.
Artefacto: memory-bank/bolts/006-rotas/ddd-02-technical-design.md; evidência em
experiments/construction/006-rotas/. Registos anteriores de Model pendente são histórico.

## IMP-009 / 006-rotas — Design aprovado; revisão ADR para aprovação

Registo 2026-11-14T12:53:08Z. Utilizador aprovou Design completo, limites/ordens Q-C-29 e
metadados Q-C-30. ADD e decisões registados; seis caminhos mantidos. Assinaturas
reais conferidas: quatro ficheiros vazios, OverlayNode com owner/monitor/lifecycle
existentes, OverlayNodeRoutingTest novo; dependências apenas lidas.
Revisão ADR preparada, incluindo Q-C-31 proposta para explicitar recusa fatal
real do owner.offer e OVERFLOW terminal só na ligação. Não inventar retoma nem
alterar fundações. Sem nova ADR/substituição aceite, sem Java/Maven/socket.
current_stage=adr; stages_completed=[model,design]; completed=null;32 oráculos
continuam por executar. Implement/Test/V-012/regressão atual/manual humano antes
de Test aprovado/revisão final Denji/integração pendentes. Sem gates externos
adicionais, commits/push ou outro IMP. Parar na revisão ADR.
Artefacto: memory-bank/bolts/006-rotas/adr-review.md; evidência em
experiments/construction/006-rotas/adr-review/. Estados anteriores de Design
pendente são histórico e não anulam esta aprovação explícita.

## IMP-009 / 006-rotas — Implement para revisão antes de Test

Registo 2026-11-14T14:36:19Z. Revisão ADR/Q-C-31 aprovadas explicitamente; Design6/7 e
D14/D15/D29 clarificados conforme contratos reais. Código nos seis caminhos:
RoutingService/StreamInfo/StreamCatalog, composição aditiva OverlayNode e dois
testes autorizados. APIs/testes antigos preservados, sem alterações a codec/
transporte/manager/monitor/tabela/config/POM/fixtures. Sem ampliar âmbito.
Regressão incremental JDK21:1254/0/0/0 em16 XML,43 testes novos. Falhas reais
anteriores e restrições/erro da bancada preservados no walkthrough. D32 parcial;
V-012 com prova incremental, Test/clean verify/JAR novo/manual humano antes da
aprovação Test/revisão final Denji/integração pendentes. D29/D31 incluem detalhes
estáticos ainda sujeitos à revisão; não alegar prova exaustiva em todos os caps.
current_stage=implement; stages_completed=[model,design,adr]; completed=null.
Implement por aprovar; nenhum fecho/commit/push ou outro IMP, sem gates externos.
Artefacto: memory-bank/bolts/006-rotas/implementation-walkthrough.md.
Evidência: experiments/construction/006-rotas/implement/.

## IMP-009 / 006-rotas — Test técnico, repetição humana pendente

Registo 2026-11-14T15:24:36Z. Implement e correções TTL/visibleAt aprovados explicitamente;
Model/Design/ADR/Implement concluídos, current_stage=test, completed=null.
Clean verify JDK21:1256 testes/0 falhas/0 erros/0 skips,16 XML,45 testes
novos e1211 anteriores. JAR novo411736bytes/SHA256
1a1beb8b849ccf505e4266dda199fe439f93e2a54e2297058a2d43eb2265af93.
237 hashes de Projeto/ preservados, nenhum Java/teste alterado nesta etapa.
Manual Codex53 checks/MANUAL_PASS/Java0/recursos terminados passou; ensaio inicial
falhado e ajuste de observação do auxiliar preservados, sem alterar JAR/fontes.
Roteiro humano pronto; nenhuma execução humana ou aprovação Test presumida.
D32 parcial; revisão final atribuída a Denji e integração pendentes. Sem gates
externos adicionais; sem fecho/commits/push ou início de outro IMP.
Relatório: memory-bank/bolts/006-rotas/ddd-03-test-report.md.
Manual: experiments/construction/006-rotas/manual-instructions.md.

## IMP-009 — Test/manual humano/revisão final aceites; integração pendente

Registo 2026-11-14T15:35:23Z. Utilizador aprovou Test, incluindo manual Luis da execução
20261114T152915Z-8s1k6ruu:53 CHECK_PASS/MANUAL_PASS/Java0,passed=true,
hashes corretos e recursos terminados. Report original preservado. Revisão final
atribuída a Denji confirmada concluída pelo utilizador; sem contacto inferido.
Clean verify1256/0/0/0 e JAR1a1beb8b... intactos. Fecho e commit para main
autorizados. Integração será comprovada antes de DONE; bolt/história/TASK ainda
em progresso, D32 parcial apenas até integração. Sem push/novo IMP.
Artefactos de aprovação em experiments/construction/006-rotas/closure/.

## IMP-009 / 006-rotas / TASK-012 — fecho após integração comprovada

Registo 2026-11-14T15:43:38Z. Versão revista integrada localmente em main: b7d74be5d9bad9fe7f598f29fa17188037647cf2;
268 caminhos e267 hashes do pacote conferidos,237 hashes de Projeto/ iguais ao
Test, V-ADD0/78 numa cópia extraída do commit. Fontes/JAR/manual humano imutáveis.
Clean verify JDK21:1256/0/0/0,16 XML; manual Luis53 CHECK_PASS/MANUAL_PASS/Java0/
passed=true e recursos terminados. Test aprovado; revisão final atribuída a Denji
confirmada pelo utilizador. D32 cumprido após integração; cinco etapas completas.
Bolt/história complete, implemented=true,TASK-012 DONE. Onze bolts complete,
24 planned, nenhum em execução. Unidade003-rotas/PHASE-03 continuam in-progress;
022-rotas apenas desimpedido,planned/não iniciado. Nenhum push solicitado.
Fontes/logs/XML/report humano originais preservados; target/classes/backups
transitórios fora dos commits, mantidos no disco. Commit de fecho posterior;
nenhum hash autorreferente ou resultado de publicação inventado.
Fecho: memory-bank/bolts/006-rotas/closure-walkthrough.md.
Prova: experiments/construction/006-rotas/closure/integration-proof.json.


## IMP-010 / TASK-013 — fecho de bolt e PHASE-03 após integração

Registo 2026-11-15T16:36:52Z. Test e manual humano Luis aprovados explicitamente pelo utilizador;
revisão final Luis confirmada, substituindo Fillmore. Versão revista integrada
em main 3349d575ae38c772b38496cc08bc1d44ded764ff, antes de marcar DONE. Prova:
experiments/construction/022-rotas/closure/integration-proof.json.
1296 testes/0falhas/0erros/0ignorados,17XML preservados; manual Luis34 checks,
passed=true,cinco JVM recolhidas,zero UDP no intervalo e hashes intactos.
JAR SHA2565f51dddc6482496f18c772f414788995ae53706511601712c3d0babcd1f5fe52.
NO_ROUTE antes das falhas e falha histórica m13 de shutdown conservados;
retiradas127/anúncios128 observados não provam a causa de cada retirada;
a causa histórica de m13 permanece desconhecida. Sem disponibilidade contínua
alegada nem alteração de fontes/testes/prazos para obter aprovação.
Bolt022 e história complete/implemented=true,TASK-013 DONE,unidade003-rotas
complete e PHASE-03 DONE. V-010–V-013 e demonstração integrada ligadas no fecho;
quatro streams/duas origens são prova controlada automatizada,losango humano
usa dois streams. Sem alegar vídeo,GUI,CORE ou medição de desempenho.
Doze bolts complete,23 planned,nenhum em execução.007-arvores apenas
desimpedido; PHASE-04 e restantes fases não iniciadas. Commits e push autorizados;
o resultado de publicação só será declarado após execução e conferência remota.

## IMP-016 — evidência parcial de protocolo,integração72c9f92

[TASK-019 DONE/fecho](../memory-bank/bolts/010-video/closure-walkthrough.md):V-019,
78 U01–U08,clean verify1537/0/0/0,22 XML,manual Francisco24 e revisão final Denji.
Codec OTT1/caps/fragmentação validados; não conclui requisitos compostos de
forwarding,vídeo,latência ou reprodução. TASK-020–024 e unidade005/PHASE-05
permanecem pendentes/em progresso. Sem alegar emissão,GUI ou CORE neste codec.

## IMP-018 / TASK-020-B concluído — 2026-11-25T17:11:00Z

[Fecho](../memory-bank/bolts/025-video/closure-walkthrough.md):leitura local com45 oráculos novos M01–M14 e22687
frames completos dos quatro conteúdos (hashes/contagens/EOF/cleanup). Test
aceite pela condição expressa após execução delegada em Codex e Denji aprovado;
integrado localmente em maine896643. Não conclui requisitos de pacing/emissão,
transporte/reprodução ou TASK-020 inteira; C/IMP-019 não iniciada.

## IMP-021 — V-022 e Test aprovados; entrega ainda sem DONE (2026-12-01T12:24:07Z)

[Test](../memory-bank/bolts/027-video/ddd-03-test-report.md): F01–F20/40 testes, regressão JDK21 preservada1652/0/0/0,
28XML e [manual pessoal de Luis](../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json) confirmado em sete etapas/exit0.
Aceitação explícita do utilizador registada [separadamente](../experiments/construction/027-video/test-acceptance-01/acceptance.json), sem alterar
originais. A biblioteca cobre montagem/ordenação/prazo/overflow/contexto na sua
fronteira autónoma. Não demonstra integração com App/player/scheduler ou
reprodução de vídeo e não promove requisitos globais a DONE.

[Fecho preparado para revisão](../memory-bank/bolts/027-video/closure-review.md); revisão final Waheed e integração da versão revista
pendentes. Bolt/TASK-022/unidade005/PHASE-05 continuam em progresso; sem
fecho/commits/push/outroIMP/gates novos. R17 inicial mantém causa desconhecida.

## IMP-021/TASK-022 DONE — requisitos globais continuam parciais (2026-12-01T12:34:39Z)

[Fecho](../memory-bank/bolts/027-video/closure-walkthrough.md), Test/V-022/40 testes, regressão JDK21 preservada1652/0/0/0,
manual Luis7/7, revisão final Waheed confirmada e [integração local](../experiments/construction/027-video/integration-01/integration-proof.json)
em main `09e72f3d23b168c934ad6c9359eb612e435b9ee5`. Bolt/história004 complete/implemented=true,
TASK-022 DONE. Esta biblioteca autónoma não demonstra reprodução de vídeo ou
composição App/player/scheduler, nem conclui RF-015/PHASE-05/requisitos globais.
Originais/negativos preservados, R17 inicial sem causa estabelecida; sem push/outroIMP.

## IMP-022 — Test aprovado e fecho preparado para revisão (2026-12-01T15:08:21Z)

[Test aprovado](../memory-bank/bolts/013-video/test-walkthrough.md) e
[preparação de fecho](../memory-bank/bolts/013-video/closure-review.md).
[Execução pessoal Luis](../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json): sete etapas confirmadas, janela real,
seleção/Stop A/B/C/D, X pessoal e recursos terminados. [Confirmação posterior separada](../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
«todas as etapas funcionaram e consegui ver os quatro vídeos». Aprovação explícita
Test/V-023/U20/G-GUI; originais/capturas/hashes/negativos preservados, sem alterar
o campo Test_approval=pending do relatório original.34 testes do presenter,
regressão JDK21 aceite1686/0/0/0,29XML; fontes/JAR inalterados, sem novo build.

Portas controladas; UNWIRED recusa. App/UDP/assembler/tick ficam IMP-023.
R17 histórico sem causa estabelecida, sem inferência pela regressão verde.
Fillmore e integração pendentes para DONE; fecho apenas preparado.
status=in-progress, current_stage=test, stages_completed=[plan,implement,test],
completed=null. História005 planned, TASK-023/unidade005/PHASE-05 em progresso.
Sem fecho, commits, push ou outro IMP e sem gates externos adicionais.

Prova local do presenter/Swing: não promove requisitos globais a DONE nem comprova integração OTT ponta a ponta.

## IMP-022 — DONE após revisão e integração local (2026-12-01T15:16:14Z)

[Fecho](../memory-bank/bolts/013-video/closure-walkthrough.md), [Fillmore confirmado pelo utilizador](../experiments/construction/013-video/closure-01/review-confirmation.json)
e [integração local da versão](../experiments/construction/013-video/integration-01/integration-proof.json),commit `a193014eb70c191dd8e2929ac33f68d7c0029062`.
Test/V-023/U20/G-GUI e manual gráfico pessoal Luis de sete etapas aprovados;
confirmação posterior dos quatro vídeos separada, originais/capturas/hashes e
negativos preservados.34 testes do presenter,regressão JDK21 aceite1686/0/0/0,
29XML,sem novo build após a aceitação;74 fontes/POM e JAR iguais por hash.

Cascata oficial exit0:013-video/história005 complete,implemented=true,
current_stage=null; TASK-023 DONE.24 bolts complete,0 in-progress,11 planned.
Unidade005/PHASE-05 em progresso,PHASE-06/07 TODO;028-video/IMP-023 apenas
planned e desbloqueado pelas dependências,sem iniciar outro IMP.
Integração funcional App/UDP/assembler/tick fica IMP-023;prova com portas
controladas,UNWIRED recusa. R17 inicial sem causa conhecida. Sem push nem
novos gates externos; remoções da demo e históricos mantidos.

Prova local da biblioteca/presenter/Swing aceite; nenhum requisito global de streaming OTT é promovido a DONE apenas por este fecho.
