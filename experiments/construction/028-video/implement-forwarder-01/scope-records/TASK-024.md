# TASK-024 — Integrar duas origens e quatro streams ponta a ponta

## 1. Identificação

- ID: TASK-024
- Fase: [PHASE-05 — Vídeo, replicação e reprodução](../../phases/PHASE-05-STREAMING.md)
- Prioridade: P0
- Estado: IN PROGRESS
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

- [ ] Integrar source demand com alterações da tabela ativa.
- [ ] Preencher perfis locais sem colisões e identificar vídeos/hashes.
- [ ] Executar casos multi-cliente e multi-stream com verificações de conteúdo.
- [ ] Registar evidência integrada e limitações antes de iniciar emulação.

## 8. Regras e restrições

Respeitar a natureza dos requisitos ligados: obrigações do PDF prevalecem; escolhas propostas só mudam com decisão registada. Usar o mínimo necessário e manter isolamento por stream. Não declarar testes executados sem resultados. Não adicionar funcionalidades, bibliotecas ou alterações de infraestrutura fora do objetivo. Rever [segurança](../../10-SECURITY.md) para as entradas e recursos afetados.

## 9. Casos limite e tratamento de erros

Fonte B indisponível não afeta A, catálogo em atraso, desativação durante frame, cliente troca stream rapidamente e início de fontes depois dos clientes.

## 10. Testes necessários

V-024: duas origens anunciam e fornecem quatro vídeos; sinks confirmam stream/session/conteúdo; partilha e isolamento são medidos; GUI reproduz pelo menos uma amostra de cada UUID com evidência.

Detalhes gerais em [09](../../09-TESTING-STRATEGY.md). Estado inicial da validação: NÃO EXECUTADO. Guardar comandos, ambiente e resultado; verificações manuais devem identificar operador e evidência.

## 11. Critérios de aceitação

- [ ] Quatro fluxos distintos são utilizáveis.
- [ ] Partilha e isolamento passam a validação local.
- [ ] Versão integrada encerra sem threads/sockets pendentes.
- [ ] Validação V-024 executada e evidência ligada no progresso.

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
