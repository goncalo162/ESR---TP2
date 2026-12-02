# TASK-024 — Integrar duas origens e quatro streams ponta a ponta

## 1. Identificação

- ID: TASK-024
- Fase: [PHASE-05 — Vídeo, replicação e reprodução](../../phases/PHASE-05-STREAMING.md)
- Prioridade: P0
- Estado: DONE
- Responsável: [Denji](../../team/DENJI.md).
- Revisor: [Waheed](../../team/WAHEED.md), antes de integrar e marcar DONE.
- Dependências: [TASK-008](../PHASE-02/TASK-008.md), [TASK-018](../PHASE-04/TASK-018.md), [TASK-020](../PHASE-05/TASK-020.md), [TASK-021](../PHASE-05/TASK-021.md), [TASK-022](../PHASE-05/TASK-022.md), [TASK-023](../PHASE-05/TASK-023.md).
- Requisitos relacionados: [RF-007](../../02-REQUIREMENTS.md#rf-007), [RF-012](../../02-REQUIREMENTS.md#rf-012), [RF-013](../../02-REQUIREMENTS.md#rf-013), [RF-015](../../02-REQUIREMENTS.md#rf-015), [RP-001](../../02-REQUIREMENTS.md#rp-001), [RP-008](../../02-REQUIREMENTS.md#rp-008).

## 2. Objetivo

Obter versão integrada com todas as funcionalidades principais antes do CORE.

## 3. Contexto

Esta tarefa contribui para o resultado da fase: Reprodução real das quatro streams, ramos independentes e tráfego de dados condicionado pela tabela ativa. A responsabilidade específica é integrar duas origens e quatro streams ponta a ponta. Consultar [arquitetura](../../04-ARCHITECTURE.md) e [rastreabilidade](../../13-REQUIREMENTS-TRACEABILITY.md) para a ligação ao sistema completo.

## 4. Pré-requisitos

Concluir e verificar evidências das dependências acima. Confirmar o estado real dos ficheiros em [05](../../05-PROJECT-STRUCTURE.md) e os gates da fase em [12](../../12-RISKS-AND-DECISIONS.md). Ficheiros existentes podem estar vazios; os modelos e serviços planeados só ficam disponíveis após as suas tarefas. Não substituir dependências reais por componentes fictícios na demonstração de integração.

## 5. Especificação técnica

Compor transporte de dados, fontes, tabelas e cliente. Iniciar duas origens com dois vídeos cada, relays e pelo menos dois clientes em loopback com portas distintas. Catálogo deve expor quatro UUID e cada um ser reproduzível. Testar dois clientes na mesma stream, em streams diferentes e troca play/stop. Não forçar GUI em CI: receção automática usa headless e reprodução visual tem roteiro próprio. Atualizar comandos para os comportamentos agora disponíveis.

Contrato normativo e limites: [07 — Interfaces](../../07-API-AND-INTERFACES.md). Modelo e invariantes: [06](../../06-DATA-MODEL.md). Aplicar apenas as partes relacionadas com esta tarefa, sem implementar funcionalidades posteriores.

## 6. Ficheiros e componentes envolvidos

Existentes: app/OttApplication.java, OverlayNode.java, StreamingServer.java, StreamingClient.java e config/*.properties; planeado: integração MultiStreamIntegrationTest.java.

Os caminhos de pacotes Java acima são relativos a Projeto/src/main/java/pt/uminho/esr/ott ou, nos testes, Projeto/src/test/java/pt/uminho/esr/ott, salvo prefixo explícito. Caminhos marcados planeados não existem necessariamente. Confirmar antes de editar e preservar alterações alheias.

## 7. Passos de implementação

- [x] Integrar source demand com alterações da tabela ativa.
- [x] Preencher perfis locais sem colisões e identificar vídeos/hashes.
- [x] Executar casos multi-cliente e multi-stream com verificações de conteúdo.
- [x] Registar evidência integrada e limitações antes de iniciar emulação.

## 8. Regras e restrições

Respeitar a natureza dos requisitos ligados: obrigações do PDF prevalecem; escolhas propostas só mudam com decisão registada. Usar o mínimo necessário e manter isolamento por stream. Não declarar testes executados sem resultados. Não adicionar funcionalidades, bibliotecas ou alterações de infraestrutura fora do objetivo. Rever [segurança](../../10-SECURITY.md) para as entradas e recursos afetados.

## 9. Casos limite e tratamento de erros

Fonte B indisponível não afeta A, catálogo em atraso, desativação durante frame, cliente troca stream rapidamente e início de fontes depois dos clientes.

## 10. Testes necessários

V-024: duas origens anunciam e fornecem quatro vídeos; sinks confirmam stream/session/conteúdo; partilha e isolamento são medidos; GUI reproduz pelo menos uma amostra de cada UUID com evidência.

Detalhes gerais em [09](../../09-TESTING-STRATEGY.md). Estado inicial da validação: NÃO EXECUTADO. Guardar comandos, ambiente e resultado; verificações manuais devem identificar operador e evidência.

## 11. Critérios de aceitação

- [x] Quatro fluxos distintos são utilizáveis.
- [x] Partilha e isolamento passam a validação local.
- [x] Versão integrada encerra sem threads/sockets pendentes.
- [x] Validação V-024 executada e evidência ligada no progresso.

## 12. Definition of Done

Todos os critérios acima satisfeitos, dependências verificadas, falhas relevantes resolvidas e [DoD](../../14-DEFINITION-OF-DONE.md) aplicável cumprida. Atualizar este estado, [15](../../15-PROJECT-PROGRESS.md) e [13](../../13-REQUIREMENTS-TRACEABILITY.md), distinguindo requisito parcialmente coberto de concluído. Nenhuma evidência de execução foi produzida por este ficheiro de planeamento.

## 13. Notas para a IA implementadora

Executar esta tarefa numa unidade de trabalho; se surgir decisão que afete tarefas seguintes, registá-la antes de avançar. Não alargar o objetivo para compensar uma dependência incompleta.

Na retoma de sessão, seguir [o guia](../../AI-IMPLEMENTATION-GUIDE.md). Se houver bloqueio real, registar causa, condição de desbloqueio e próxima ação; não inventar comportamento para contornar obrigação do enunciado.

## Integração futura de EXTRA-01

O utilizador aprovou construir primeiro a aresta S–C no
[IMP-034/035](../../../add.md#imp-035), antes de 005-rotas. Quando os componentes
desta tarefa estiverem disponíveis, ligar a evidência de recuperação do
caminho e do vídeo ao cenário S–R1–C / S–R2–C, com morte sequencial dos
relays e formação de S–C. A aprendizagem e a reparação da overlay demonstram a conectividade.
O teste integrado deve identificar stream, origem, nova aresta, percurso
selecionado, confirmação de ativação e resultado observado.

## IMP-023 / 028-video — Plan para revisão (2026-12-02T14:51:04Z)

[Plan](../../../memory-bank/bolts/028-video/implementation-plan.md), Q-C-57/58 propostas; [ADR-036 proposta local](../../../memory-bank/bolts/028-video/adr-proposal.md).
Oito caminhos propostos antes de código: cinco ficheiros de produção, um teste
específico e dois diretórios. ADD mantém três entradas vigentes; ampliação não
aplicada. Pontes owner/admissão/retirada e contexto de entrega ausentes estão
identificadas por [APIs/linhas/hashes](../../../experiments/construction/028-video/plan-01/api-inspection.json).

Coordenador/assembler/tick/CLI/GUI e grants/retirada reais propostos; sem polling
ou sucesso fictício. V-024/I01–I24/G-GUI não executados; baseline histórico
JDK21 1686/0/0/0,29XML não foi repetido. Nenhum Java/POM, build/teste/GUI,
Implement/Test,commit/push/fecho/outro IMP. Regressão JDK21/manual humano antes
de Test, revisão final Waheed/integração para DONE; nenhum novo gate externo.

status=in-progress,current_stage=plan,stages_completed=[],completed=null.
História006 planned,TASK-024 IN PROGRESS,unidade005/PHASE-05 em progresso.
24 bolts complete,1 in-progress,10 planned. PHASE-06/07 TODO; IMP-022 DONE,
originais/manuais/capturas/hashes/negativos e R17 inicial sem causa preservados.

## IMP-023 / 028-video — Implement para revisão (2026-12-02T16:09:23Z)

[Walkthrough](../../../memory-bank/bolts/028-video/implementation-walkthrough.md) e [I01–I24](../../../experiments/construction/028-video/implement-01/I01-I24-matrix.md).
Plan/Q-C-57 B/Q-C-58/ADR-036 incorporados no ADD/índices antes de Java;
Q-C-59 autoriza apenas o patch END em StreamingServer.java como nono caminho.
Admissão/retirada no owner, grant capturado, coordenador/assembler/tick sem
tráfego e CLI/GUI compostos; wire/caps/configuração e bibliotecas anteriores
preservados. Snapshot mantém6 componentes e construtores4/5/6.

[Clean verify JDK21 final](../../../experiments/construction/028-video/implement-01/regression-03/result.json):1709/0/0/0,
33XML,1686 históricos+23 novos; fontes/POM79 por hash. JAR SHA-256
`054226a9553546b1a49054e75c2899f8bca572b04f89d75fe252c7f78045a6d4`. Oito JVMs para quatro streams e nove para recuperação
canónica, TCP/UDP reais; partilha por aresta/seq/fragmento e poda observadas.
Fixtures pequenas independentes identificadas; não substituem os quatro vídeos
aprovados nem manual humano. I23/G-GUI pendente pela composição TCP/UDP real.

Negativos de catálogo/cleanup/contexto/fixtures/compatibilidade e regressão
1708/3/0/0 preservados; nenhuma asserção/prazo histórico removido. Q-C-59
confirma handle substituto CLOSED,coordenador parado,workers0,complete=true,
preservando FAILED/CLOSE_FAILED. Sem avanço a Test ou V-024 global aceite.

IMP-023-LOCAL-01/TASK-020 continuam abertas, sem presumir manual/revisão Denji;
[reconciliação factual](../../../experiments/construction/028-video/implement-01/local-01-reconciliation.json). R17 inicial
continua sem causa conhecida. Revisão final Waheed e integração para DONE;
manual humano antes de aprovar Test, sem gate externo novo. Sem fecho,commits,
push,outro IMP ou alteração de estado de PHASE-06/07.

status=in-progress,current_stage=implement,stages_completed=[plan],completed=null.
24 bolts complete,1 in-progress,10 planned; história006 planned,TASK-024 e
unidade005/PHASE-05 em progresso.

## IMP-023 — I24/Q-C-58 corrigido; regressão pendente (2026-12-02T16:34:25Z)

[Walkthrough](../../../memory-bank/bolts/028-video/implementation-walkthrough.md) e [evidência nova](../../../experiments/construction/028-video/implement-budget-01/diagnosis.md).
Apenas ClientRuntime.java, OttApplication.java e ClientRuntimeTest.java mudaram
nesta correção. Zero é consulta sem espera,com prova física; o saldo esgotado
não chega à API positiva do presenter. App conserva o prazo original e o erro
primário e sinaliza os outros recursos mesmo após falha/timeout do cliente.
Retirada confirmada,limites,asserções/prazos históricos e Q-C-59 preservados.

Negativo6/5/0/0 preservado; sete novos oráculos verdes,ClientRuntimeTest26/26.
[Testes pertinentes](../../../experiments/construction/028-video/implement-budget-01/pertinent-01/result.json):92/0/0/0 em seis classes.
[Clean verify JDK21 atual](../../../experiments/construction/028-video/implement-budget-01/regression-01/result.json):1716 testes,1 falha,
0 erros/skips,33XML;79 fontes/POM por hash. Falha histórica em StreamForwarderTest,
sent esperado1/observado0. Não é regressão aprovada e não produziu novo JAR.
O1709/0/0/0 e o artefacto anterior continuam históricos,preservados.

[Diagnóstico controlado](../../../experiments/construction/028-video/implement-budget-01/forwarder-diagnostic-01/result.json) prova a janela
senderCount=1 antes de sent=1; não existe trace do interleaving original.
[Patch exclusivo proposto](../../../experiments/construction/028-video/implement-budget-01/forwarder-proposal/resolution.patch) passou
apply--check e apenas alinha a condição de espera com a métrica verificada,
conservando todas as asserções,50×10ms e timeout15s. Teste fora dos nove caminhos;
patch por aplicar/autorizar. Não houve repetição até verde ou correção fora do âmbito.

Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
I23/G-GUI humano,TASK-020/LOCAL-01,revisão final Waheed e integração pendentes;
R17 histórico sem causa conhecida. Sem Test,fecho,commits,push,outro IMP ou
novo gate externo. Testes/manuais/negativos e evidências anteriores preservados.

## IMP-023 — exceção exclusiva StreamForwarderTest autorizada (2026-12-02T17:09:29.047835+00:00)

Décimo caminho: `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java`. Apenas o patch
em experiments/construction/028-video/implement-budget-01/forwarder-proposal/resolution.patch,
autoridade expressa do utilizador, registada no ADD/índices antes de aplicar.
Condição aguarda também metrics.sent; mantém todas as asserções,50×10ms e
@Timeout(15). Nenhuma produção ou outro teste alterado nesta correção.
Negativos/fontes/evidência anterior preservados; executar teste afetado,classe
e clean verify JDK21 separadamente. Novo JAR só de build aprovado destas fontes.
Implement pendente; I23/G-GUI humano,TASK-020/LOCAL-01,Waheed e integração
pendentes. Sem Test,fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — exceção de espera aplicada; Implement para revisão (2026-12-02T17:12:56Z)

[Walkthrough](../../../memory-bank/bolts/028-video/implementation-walkthrough.md) e [evidência nova](../../../experiments/construction/028-video/implement-forwarder-01/README.md).
Décimo caminho StreamForwarderTest.java registado antes da aplicação;
exclusivamente o patch autorizado. Produção,outros testes,asserções,50×10ms e
timeout15s intactos. I24/Q-C-58 preservado: consulta zero/prova física,prazo
original,cleanup dos restantes recursos após falha/timeout e erro primário.

[Teste afetado](../../../experiments/construction/028-video/implement-forwarder-01/affected-01/result.json):1/1;
[classe](../../../experiments/construction/028-video/implement-forwarder-01/class-01/result.json):6/6.
[Clean verify JDK21 novo](../../../experiments/construction/028-video/implement-forwarder-01/regression-01/result.json):1716/0/0/0,33XML,
1686 históricos+30 novos;79 fontes/POM por hash. Sem casos acrescentados/removidos
neste patch. JAR deste build:753780bytes,SHA-256
`cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f`. JAR só copiado depois do build exit0.

Negativos6/5/0/0,I09/regressão1716/1/0/0,1708/3/0/0 e demais evidências
preservados; diagnóstico da janela não fornece trace do interleaving original.
Nenhuma produção/outro teste foi alterado para obter verde.
Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
I23/G-GUI humano,TASK-020/LOCAL-01,Waheed e integração pendentes;R17 histórico
sem causa conhecida. Sem Test,fecho,commits,push,outro IMP ou gate externo novo.

## IMP-023 — Implement aprovado;Test com manual humano pendente (2026-12-02T17:29:39Z)

Utilizador aprovou Implement,I24/Q-C-58 e patches exclusivos. Apenas Test
iniciado,current_stage=test,stages_completed=[plan,implement],completed=null.
[Test](../../../memory-bank/bolts/028-video/test-walkthrough.md),[V-024/I01–I24](../../../experiments/construction/028-video/test-01/V-024-I01-I24.md) e
[fontes/JAR fixados](../../../experiments/construction/028-video/test-01/fixed-artifact.json):79 fontes/POM,JAR
cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f.
Clean verify aprovado1716/0/0/0,33XML,reconferido e reutilizado sem rebuild.

[Ensaio automático novo](../../../experiments/construction/028-video/test-01/real-media-automatic-consolidation.json):quatro
binários completos,hashes aprovados,scan independente500/5965/8880/7342frames,
EOF;amostras em seis JVMs,TCP/UDP reais,catálogo,Play/Stop,partilha/isolamento,
exit0/readers terminados e11portas reutilizáveis. Headless não satisfaz G-GUI.
Fixtures JUnit são evidência distinta;nenhum playback integral é alegado.
[Roteiro humano](../../../memory-bank/bolts/028-video/manual-grafico.md) preparado
com sete etapas,janela real C1,quatro descrições,botões e fecho peloX;por repetir.
Negativo do lançador preservado;corrigido só o roteiro,sem Java/POM/testes/build.

TASK-020/LOCAL-01 abertas,sem presumir manual ou revisão Denji em falta.
Test depende da repetição humana e pendências aplicáveis;Waheed/integração
para DONE. R17 inicial sem causa conhecida;negativos/históricos preservados.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — Implement reaberto:bloqueio catálogo/grant/contexto (2026-12-02T20:25:47Z)

Utilizador não aprova Test e reabre Implement. Preservada integralmente a run
20261202T174313Z-660a6ae6; timeout de video após etapas1/2,não aprovação I23.
Corrigir coordenação após retirada do anúncio com autorização válida e novoANN
na mesmaSession/época/grant,sem Play/intenção/T/A novos;conservar watermark e
rejeição de callbacks antigos. Corrigir só a cadência do auxiliar,sem mudar
oráculos/prazos ou mascarar UNAVAILABLE. Bibliotecas fora do âmbito exigem
proposta antes de alterar. Testes/regressão/JAR pertinentes e reapresentar
Implement antes de novo manual. I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração
pendentes;R17 histórico sem causa conhecida. Sem Test,fecho,commits,push,outro IMP.

## IMP-023 — recuperação de contexto/cadência;Implement para revisão (2026-12-02T20:33:29Z)

Test não aprovado;Implement reaberto por instrução expressa.
[Walkthrough](../../../memory-bank/bolts/028-video/implementation-walkthrough.md),[diagnóstico](../../../experiments/construction/028-video/implement-context-01/diagnosis.md) e
[oráculos/JAR](../../../experiments/construction/028-video/implement-context-01/regression-01/result.json). A run humana
20261202T174313Z-660a6ae6 fica integralmente preservada e copiada no incremento;
não há novo manual nem aprovação presumida.

Somente ClientRuntime.java/ClientRuntimeTest.java e auxiliar/manifesto de
evidência mudaram. Catálogo indisponível revoga contexto local,sem remover
intenção/grant válidos;ANN novo permite nova revisão local,sem Play/T/A novos,
com watermark e rejeição de imagens/callbacks antigos. Contexto vivo conserva
identidade. Cadência do auxiliar continua150ms;notificações não antecipam envio,
oráculos/prazos inalterados eUNAVAILABLE não é sucesso. Bibliotecas intactas.
Negativo contexto2/1/0/0 e cadência3/3falhas preservados. Testes pertinentes147/0/0/0,
classe final29/29 e3oráculos do auxiliar verdes. Clean verify JDK21:
1719/0/0/0,33XML,79 fontes/POM por hash;mais3testes sem remoções.
JAR754103bytes,SHA-256 `f3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb`.

Implement para aprovação,current_stage=implement,stages_completed=[plan],completed=null.
Manual só após nova aceitação/autorizaçãoTest e fixação de versão,em diretório
novo. I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 inicial sem
causa conhecida. Sem Test,fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — Implement corrigido aprovado;Test02 preparado (2026-12-02T20:48:31Z)

Apenas Test autorizado.[Walkthrough](../../../memory-bank/bolts/028-video/test-walkthrough.md),[manifesto novo](../../../experiments/construction/028-video/test-02/fixed-artifact.json)
e[V-024](../../../experiments/construction/028-video/test-02/V-024-I01-I24.md). JARf3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb,
79fontes/POM;regressão1719/0/0/0,33XML reconferida,sem rebuild/Java alterado.
Test01,manifesto/JAR anteriores e negativo174313 integralmente preservados.

Roteiro aponta paraTest02:8etapas,4descrições,GUI real,mesmos quatro conteúdos
aprovados eTCP/UDP reais. Ensaio automático novo passou,sem G-GUI:amostras dos
quatroUUID,Stop/partilha/isolamento,morte deS1 e recuperação sem novo Play,
mesma intenção/consumidor,D/S2continua. Reinício muda época;não é o oráculo
I07 do mesmo grant,que permanece separado. S1 original morto intencionalmente,
log preservado;seis JVMs finais exit0/readers terminados e11portas reutilizáveis.

Test/I23/G-GUI por aprovar,repetição humana em diretório novo pendente.
TASK-020/LOCAL-01,Waheed e integração pendentes;R17 sem causa estabelecida.
current_stage=test,stages_completed=[plan,implement],completed=null.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## Q-C-60 — proposta:continuidade com autoridade válida e resposta Play (2026-12-02T21:34:22Z)

Test não aprovado. Run20261202T211349Z-7c60f7b7 preservada integralmente e copiada,
sem alterar conclusões. [Diagnóstico/proposta](../../../experiments/construction/028-video/test-diagnosis-01/README.md):dois problemas
separados.3oscilações de catálogo reproduzidas no JAR aprovado,mesmo grant,
confirmação,Session/época elease6s válida;contexto é removido e reprodução corta.
Lease realmente expirada continua a revogar. A run real não regista cada lease
ancorada/grant do owner;essa prova precisa vem do diagnóstico controlado.

[Positivo parcial](../../../experiments/construction/028-video/test-diagnosis-01/positive-restart-recovery.json):Luis confirmou etapa5,
retoma após morte/reinício deS1 com mesmo consumidor e sem Play adicional;
não é aprovação global. Relatos de cortes A/B/C/D e falha posterior preservados.
Auxiliar ignorou requested=false e esperouPLAYING;isso prova recusa anterior
à admissão,sem estabelecer a causa atómica/falha de ativação.

[Patch de contrato proposto](../../../experiments/construction/028-video/test-diagnosis-01/proposal/library-contract.patch):modo
TRUST_CONFIRMED_CONTEXT na composição,preservando construtores/factories legados
REQUIRE_CATALOG e testes U08/I07 antigos. Catálogo continua a limitar novas
seleções;reprodução confirmada depende da autoridade real/lease. Revisão
ADR-036/ADD/Design/contratos e10→13caminhos exigem aprovação prévia:acrescentar
StreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java.
[Patch do auxiliar](../../../experiments/construction/028-video/test-diagnosis-01/proposal/auxiliary.patch):uma resposta Play exata,
false sem esperaPLAYING,recusa/elegibilidade/ativação distintos e20s globais,
150ms entre consultas;diagnóstico posterior não é causa atómica.

Ambos passaram git apply--check,só em proposta,não aplicados. Validação isolada
javacJDK21 e5métodos de asserção da proposta passaram;4controlos do auxiliar
passaram. Não é regressão/JAR novo nem aprovação de Implement/Test.
Nenhum Java/POM/teste aprovado/auxiliar em uso/artefacto fixado foi alterado;
nenhuma repetição humana. Roteiro suspenso até decisão sobre proposta/âmbito.
I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 sem causa estabelecida.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## Q-C-60 aprovada — revisão antes de código (2026-12-02T21:46:30Z)

Q-C-60 aceita: CatalogPolicy.REQUIRE_CATALOG conserva construtores/factories e testes legados. O modo integrado explícito TRUST_CONFIRMED_CONTEXT mantém reprodução já admitida/confirmada apenas com ClientGrant atual,confirmação,Session/época/path e lease válidos. Catálogo continua obrigatório para novas seleções;perda de catálogo isolada não revoga autoridade válida,não cria Play,intenção,T/A nem prolonga lease/reinicia watermark. Revogação real,Stop,substituição deSession/época/path e fecho continuam efetivos. O adapter revalida antes de ofertas e por prazo. Diagnóstico video aditivo authorityValid/clientDetail,limitado e sem nova fila/thread. Auxiliar confirma resposta exata ao Play:requested=false não esperaPLAYING;recusa,evidência posterior de elegibilidade e ativação no prazo são estados distintos,sem inventar causa atómica. Uma só data-limite20s e consultas150ms;diagnóstico secundário não substitui recusa. Nenhuma aprovação Test/I23/G-GUI,LOCAL-01,Waheed,integração ou causa R17/recusa inferida.

Âmbito10→13:StreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java
acrescentados exclusivamente. Apenas patcheslibrary-contract.patch/auxiliary.patch
de test-diagnosis-01/proposal. RevisãoADR-036/ADD/Design/contratos/índices
formalizada antes da aplicação. Histórico preservado;somente Implement.

## IMP-023 — Q-C-60 aplicada;Implement para revisão (2026-12-02T21:52:28Z)

[Walkthrough](../../../memory-bank/bolts/028-video/implementation-walkthrough.md),[relatório](../../../experiments/construction/028-video/implement-q-c-60-01/README.md) e
[regressão/JAR](../../../experiments/construction/028-video/implement-q-c-60-01/regression-01/result.json).ADR-036/ADD/Design/contratos/
índices formalizados antes deJava;13entradas.Só os2patches autorizados aplicados.
Modo integrado explícito conserva contexto com autoridade/lease válidas,catálogo
continua obrigatório para novas seleções;legado/Stop/revogação/fecho intactos.
Sem extensão delease/resetwatermark/T/A novo. Auxiliar confirma Playfalse,true,
recusa/observações posteriores/ativação distintos;20s globais e150ms.6+3controlos verdes.

Pertinentes150/0falhas/1erro U13 preservado;novo clean verify JDK21 pedido:
1721/0/0/0,33XML,79fontes/POM,JAR755852bytes,SHA-256
`78a07160070d2cf6a4b03ed224485deca70a930dc73f94db1c084c81e14cc2d8`. Não houve retry focado até verde.
Janela U13 demonstrada controladamente,sem trace do interleaving original.
[Patch adicional proposto](../../../experiments/construction/028-video/implement-q-c-60-01/u13-proposal/resolution.patch) só no teste,
partilhando2s originais decleanup;fora da autorização exclusiva de2patches,
por isso aguarda aprovação e não foi aplicado. Nenhuma correção extra deprodução.

Runs/negativos e positivo parcial de recuperação preservados;manual não repetido.
Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;causa exata da
recusa original eR17 desconhecidas.Sem Test,fecho,commits,push,outro IMP/gate externo.

## IMP-023 — autorização adicional exclusiva U13 (2026-12-02T21:56:18Z)

Utilizador autoriza exclusivamente experiments/construction/028-video/implement-q-c-60-01/u13-proposal/resolution.patch. Registo antes de aplicar;só U13 em
VideoPlayerTest.java,preserva produção/outros testes/asserções e2s totais de
cleanup,sem prazo novo. Âmbito mantém13entradas. Executar U13,classe e novo
clean verify JDK21,com resultados/JAR separados. Negativo150/0/1/0,diagnóstico
da janela e todos os anteriores preservados. Não aprova Implement/Test nem
permite repetição humana. I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;
recusa original eR17 sem causa exata estabelecida.Sem fecho,commits,push,outro IMP.

## IMP-023 — U13 exclusivo aplicado;Implement para revisão (2026-12-02T22:04:53Z)

[Walkthrough](../../../memory-bank/bolts/028-video/implementation-walkthrough.md),[relatório](../../../experiments/construction/028-video/implement-u13-01/README.md) e
[regressão/JAR](../../../experiments/construction/028-video/implement-u13-01/regression-01/result.json). Autorização adicional
registada antes da aplicação;somente U13 deVideoPlayerTest.java alterado.
Produção,outros testes,asserções,orçamento2s total e negativos preservados;
sem ampliar13entradas. Espera por registo físico deRELEASE antes da resposta.
U13:1/1,classe35/35,novo clean verify JDK21:1721/0/0/0,33XML,79fontes/POM porhash.
Sem casos adicionados/removidos. JAR755852bytes,SHA-256
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`. Resultados/artefactos anteriores mantidos separadamente.

Q-C-60 e auxiliar intactos;negativoU13150/0/1/0 e janela controlada preservados,
sem trace exato do interleaving original. Runs211349/174313 e positivo parcial
da recuperação preservados;manual não repetido. Implement pendente,
current_stage=implement,stages_completed=[plan],completed=null.
Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;recusa original eR17
sem causa exata estabelecida.Sem Test,fecho,commits,push,outro IMP/gate externo.

## IMP-023 — Implement aprovado;Test03 fixado e ensaio automático verde (2026-12-02T22:15:31Z)

[Walkthrough](../../../memory-bank/bolts/028-video/test-walkthrough.md),[manifesto](../../../experiments/construction/028-video/test-03/fixed-artifact.json) e
[V-024](../../../experiments/construction/028-video/test-03/V-024-I01-I24.md). JAR990156...e6e3d0,79fontes/POM;regressão
1721/0/0/0,33XML reconferida/arquivada sem rebuild ou mudança Java/POM.
Test01/Test02,JARs/manuais negativos e positivo parcial de recuperação preservados.

Roteiro9etapas:4conteúdos aprovados,TCP/UDP reais,continuidade durante anúncios,
resposta exata ao únicoPlay,Stop,recuperação sem novoPlay,partilha/isolamento,fecho.
Ensaio automático passou:A em41amostras/4gerações,authorityValid=true,PLAYING,
mesma seleção/token/época/grant,frames32→92;zero retiradas nessa janela,sem
inventar prova dewithdraw real. I07 determinístico cobre perda de catálogo com
autoridade válida.7controlos de resposta/elegibilidade,3cadência,2continuidade
verdes. Espera de elegibilidade antes dePlay é explícita,no mesmo20s;false
não é repetido nem confundido com falha de ativação. Humano/G-GUI ainda não.

Recuperação real muda época deS1,mesmo consumidor e sem Play;D/S2continua.
Seis JVMs finais exit0/readers parados e11portas reutilizáveis. Test/I23/G-GUI
por aprovar,repetição humana em diretório novo pendente. TASK-020/LOCAL-01,
Waheed,integração pendentes;recusa original eR17 sem causa exata estabelecida.
current_stage=test,stages_completed=[plan,implement],completed=null.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — I23/G-GUI aprovado; Test pendente de LOCAL-01 (2026-12-02T22:36:05Z)

As nove etapas de Luis estão aprovadas em I23/G-GUI, com o JAR
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
Na continuidade: 41 amostras em 6 s, anúncios 28/29/30, duas retiradas reais,
`PLAYING` e `authorityValid=true`, mesma seleção/admissão/consumidor/época/grant;
frames 401→459, sem novo Play. Os tempos internos da lease não foram
serializados e não se alega monitorização contínua entre amostras.
A recuperação após matar/reiniciar S1 conservou o consumidor, mudou época/grant
e manteve Play 6→6; D/S2 continuou. Partilha/isolamento e Stop passaram.
Seis JVMs finais terminaram com exit 0/readers fechados e 11 portas reutilizáveis;
a S1 original tem exit -9 por falha injetada, em log separado.

Test global continua pendente de TASK-020/LOCAL-01: faltam evidência humana
aplicável do produtor da parte C e aprovação final Denji dessa versão.
Os testes históricos de 026 e a sua integração não comprovam essas duas
obrigações. Waheed e integração da versão IMP-023 permanecem para DONE.
Recusa original e R17 continuam sem causa exata estabelecida.
Não repetir I23 sem alteração relevante de código/artefactos ou nova falha.
Sem fecho, commits, push, outro IMP ou gates externos adicionais.

[Nove etapas e aprovação](../../../experiments/construction/028-video/test-03/human-acceptance-01/README.md);
[reconciliação concreta de TASK-020](../../../experiments/construction/028-video/test-03/human-acceptance-01/local-01-reconciliation.md).

Estado atual: `status=in-progress`, `current_stage=test`,
`stages_completed=[plan,implement]`, `completed=null`. TASK-020/TASK-024
IN PROGRESS; PHASE-06/07 inalteradas. A aprovação parcial não conclui Test.

## TASK-024 — DONE após Test global, revisão Waheed e integração (2026-12-02T23:14:35Z)

- Test/V-024 aprovado: I23/G-GUI humano `9/9`, complemento humano do produtor
  `6/6`, clean verify JDK21 `1721/0/0/0`, 33 XML, 79 hashes fonte/POM e JAR
  `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
- `TASK-020` DONE e `IMP-023-LOCAL-01` CLOSED; aprovação explícita de Denji para
  parte C e revisão final de Waheed registadas nos artefactos de fecho do bolt.
- Versão IMP-023 integrada localmente por fast-forward em `main`, commit
  `2867c0dc2564d1b9bce8017f953234c08bed3f06`
  ([prova](../../../experiments/construction/028-video/integration-01/integration-proof.json)).
  Sem push. O bolt/história/unidade foram fechados pela cascata oficial
  `bolt-complete.cjs`; a saída está preservada em
  [bolt-complete.log](../../../experiments/construction/028-video/closure-01/bolt-complete.log).

Na data deste fecho, o estado agregado da fase ainda não tinha sido reconciliado.
PHASE-05 foi posteriormente fechada em 2026-12-02 após atualização da tabela,
dos critérios da fase e da rastreabilidade; ver
[PHASE-05](../../phases/PHASE-05-STREAMING.md).
