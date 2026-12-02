# TASK-023 — Apresentar catálogo e vídeo numa janela Swing

## 1. Identificação

- ID: TASK-023
- Fase: [PHASE-05 — Vídeo, replicação e reprodução](../../phases/PHASE-05-STREAMING.md)
- Prioridade: P0
- Estado: DONE
- Responsável: [Denji](../../team/DENJI.md).
- Revisor: [Fillmore](../../team/FILLMORE.md), antes de integrar e marcar DONE.
- Dependências: [TASK-012](../PHASE-03/TASK-012.md), [TASK-022](../PHASE-05/TASK-022.md).
- Requisitos relacionados: [RF-015](../../02-REQUIREMENTS.md#rf-015), [RP-001](../../02-REQUIREMENTS.md#rp-001), [RP-003](../../02-REQUIREMENTS.md#rp-003).

## 2. Objetivo

Permitir escolher, ver e parar uma stream com feedback de disponibilidade.

## 3. Contexto

Esta tarefa contribui para o resultado da fase: Reprodução real das quatro streams, ramos independentes e tráfego de dados condicionado pela tabela ativa. A responsabilidade específica é apresentar catálogo e vídeo numa janela swing. Consultar [arquitetura](../../04-ARCHITECTURE.md) e [rastreabilidade](../../13-REQUIREMENTS-TRACEABILITY.md) para a ligação ao sistema completo.

## 4. Pré-requisitos

Concluir e verificar evidências das dependências acima. Confirmar o estado real dos ficheiros em [05](../../05-PROJECT-STRUCTURE.md) e os gates da fase em [12](../../12-RISKS-AND-DECISIONS.md). Ficheiros existentes podem estar vazios; os modelos e serviços planeados só ficam disponíveis após as suas tarefas. Não substituir dependências reais por componentes fictícios na demonstração de integração.

## 5. Especificação técnica

GUI mínima com catálogo, seleção de stream e área de imagem; permitir operação equivalente pela CLI para diagnóstico. Receber/descodificar fora do EDT, apresentar imagem pronta via SwingUtilities.invokeLater. Manter apenas último frame pronto se EDT estiver lento, sem criar fila visual ilimitada. Fechar janela equivale a stop/quit e remove intenção local. Headless serve testes de pipeline, mas não satisfaz demonstração de reprodução visual.

Contrato normativo e limites: [07 — Interfaces](../../07-API-AND-INTERFACES.md). Modelo e invariantes: [06](../../06-DATA-MODEL.md). Aplicar apenas as partes relacionadas com esta tarefa, sem implementar funcionalidades posteriores.

## 6. Ficheiros e componentes envolvidos

Existente: client/VideoPlayer.java e StreamingClient.java; planeados: client/VideoPlayerTest.java e roteiro de teste GUI.

Os caminhos de pacotes Java acima são relativos a Projeto/src/main/java/pt/uminho/esr/ott ou, nos testes, Projeto/src/test/java/pt/uminho/esr/ott, salvo prefixo explícito. Caminhos marcados planeados não existem necessariamente. Confirmar antes de editar e preservar alterações alheias.

## 7. Passos de implementação

- [x] Criar janela e seleção a partir do catálogo válido.
- [x] Ligar play/stop aos contratos de subscrição sem lógica de roteamento na GUI.
- [x] Descodificar JPEG e apresentar com EDT respeitado.
- [x] Mostrar estado esperando/ativo/indisponível e limpar recursos ao fechar.

## 8. Regras e restrições

Respeitar a natureza dos requisitos ligados: obrigações do PDF prevalecem; escolhas propostas só mudam com decisão registada. Usar o mínimo necessário e manter isolamento por stream. Não declarar testes executados sem resultados. Não adicionar funcionalidades, bibliotecas ou alterações de infraestrutura fora do objetivo. Rever [segurança](../../10-SECURITY.md) para as entradas e recursos afetados.

## 9. Casos limite e tratamento de erros

DISPLAY ausente, runtime sem java.desktop, JPEG corrompido, stream retirada durante seleção e janela lenta e JPEG com bytes completos mas conteúdo inválido. Não implementar pause/seek ou autenticação.

## 10. Testes necessários

V-023: testar presenter e frame sink sem GUI; na bancada gráfica verificar vídeo, seleção e fecho manualmente, registando imagem/roteiro. Ausência de display é erro explicativo, não sucesso GUI.

Detalhes gerais em [09](../../09-TESTING-STRATEGY.md). O V-023 foi executado,
incluindo validação do presenter e roteiro gráfico humano; ver o [fecho IMP-022](../../../memory-bank/bolts/013-video/closure-walkthrough.md)
e a confirmação de revisão Fillmore nele referenciada.

## 11. Critérios de aceitação

- [x] Janela reproduz frames de conteúdo identificável.
- [x] Seleção e stop respeitam uma subscrição local.
- [x] Rede e descodificação não bloqueiam EDT.
- [x] Validação V-023 executada e evidência ligada no progresso.

## 12. Definition of Done

Todos os critérios acima satisfeitos, dependências verificadas, falhas relevantes resolvidas e [DoD](../../14-DEFINITION-OF-DONE.md) aplicável cumprida. Atualizar este estado, [15](../../15-PROJECT-PROGRESS.md) e [13](../../13-REQUIREMENTS-TRACEABILITY.md), distinguindo requisito parcialmente coberto de concluído. Nenhuma evidência de execução foi produzida por este ficheiro de planeamento.

## 13. Notas para a IA implementadora

Executar esta tarefa numa unidade de trabalho; se surgir decisão que afete tarefas seguintes, registá-la antes de avançar. Não alargar o objetivo para compensar uma dependência incompleta.

Na retoma de sessão, seguir [o guia](../../AI-IMPLEMENTATION-GUIDE.md). Se houver bloqueio real, registar causa, condição de desbloqueio e próxima ação; não inventar comportamento para contornar obrigação do enunciado.

## 14. IMP-022 iniciado apenas em Plan — 2026-12-01T12:49:07Z

[Plano](../../../memory-bank/bolts/013-video/implementation-plan.md) para revisão, Q-C-55/56 propostas: fronteira real das portas/
composição e pipeline limitado/decoder/EDT/fecho. Dois ficheiros cliente vazios,
play NOT_IMPLEMENTED e entrega local recusada; APIs ausentes apresentadas,
sem novos contratos presumidos. Manter três caminhos; expansão só após proposta.

current_stage=plan, stages_completed=[], completed=null; TASK-023 IN PROGRESS,
história005 planned. U01–U20/V-023 e G-GUI não executados; nenhum Java/POM alterado,
Maven/testes/GUI, Implement, commits/push ou outro IMP. Fecho exige regressão
JDK21, manual humano gráfico aplicável antes de aprovar Test, Fillmore e integração,
sem gate externo novo. IMP-021/negativos/remoção da demo/R17 sem causa preservados.

## 15. Plan/Q-C-55 A/Q-C-56 aprovados; Implement para revisão — 2026-12-01T13:32:43Z

[Implement](../../../memory-bank/bolts/013-video/implementation-walkthrough.md): três caminhos, biblioteca presenter/decoder e vista
Swing por portas explícitas; retirada confirmada/contexto/recursos limitados.
UNWIRED recusado; App/UDP/assembler/tick reservado a IMP-023, com conferência
prévia de contratos/âmbito. Sem presumir subscrição ou reprodução operacional.
U01–U19:31 testes; regressão JDK21 final1683/0/0/0,29XML,1652 históricos intactos.
Negativo de oráculo e de cleanup da vista preservados; nenhum teste/prazo removido.

U20/manual gráfico pessoal/G-GUI e V-023 consolidado pendentes; headless não
satisfaz reprodução visual. current_stage=implement, só Plan aceite, completed=null;
Implement não aprovado, sem Test/fecho/commits/push/outro IMP. Fillmore e
integração para DONE; nenhum gate externo adicional. R17 inicial sem causa.

## 16. Implement pendente; desvio de cleanup corrigido — 2026-12-01T14:32:45Z

[Walkthrough](../../../memory-bank/bolts/013-video/implementation-walkthrough.md): negativo de IOException + dispose RuntimeException/Error
no presenter preservado; erro de cleanup agora impede recuperar como JPEG
inválido, produz FAILED e mantém primária/secundária consultáveis. Outro frame
é recusado; controlo positivo de cleanup bem-sucedido recupera. Só dois dos
três caminhos alterados;31 oráculos anteriores preservados e3 adicionados.
Foco34/34, clean verify JDK21 atual1686/0/0/0,29XML. Implement não aprovado,
current_stage=implement, só Plan aceite; U20/G-GUI/manual gráfico antes de aprovar
Test, V-023 consolidado/Test/Fillmore/integração pendentes. Sem Test/fecho/
commits/push/outro IMP. Sem integração App/UDP/assembler/tick, R17 sem causa.

## 17. Implement aprovado; Test aguarda manual gráfico pessoal — 2026-12-01T14:53:34Z

[Test](../../../memory-bank/bolts/013-video/test-walkthrough.md) e [sete etapas](../../../memory-bank/bolts/013-video/manual-grafico.md) preparadas. U01–U19/34 testes e regressão
JDK21 aceite1686/0/0/0,29XML consolidados por hashes de74 fontes/POM iguais,
JAR fixado98ec54ef…376b85 sem rebuild. Quatro binários completos aprovados
conferidos por SHA; ensaio automático apresentou amostras e terminou recursos.
Sem janela/manual humano nesta etapa: U20/G-GUI/Test não aprovados.
Portas controladas do roteiro explícitas; UNWIRED recusa. App/UDP/assembler/
tick ficam IMP-023, sem fingir integração pela construção de Frame de fixture.
current_stage=test, só Plan/Implement aceites; TASK-023 IN PROGRESS, sem fecho/
commits/push/outro IMP. Fillmore e integração pendentes; negativos/R17 sem causa preservados.

## 18. IMP-022 — Test aprovado e fecho preparado para revisão (2026-12-01T15:08:21Z)

[Test aprovado](../../../memory-bank/bolts/013-video/test-walkthrough.md) e
[preparação de fecho](../../../memory-bank/bolts/013-video/closure-review.md).
[Execução pessoal Luis](../../../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json): sete etapas confirmadas, janela real,
seleção/Stop A/B/C/D, X pessoal e recursos terminados. [Confirmação posterior separada](../../../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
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

## 19. IMP-022 — DONE após revisão e integração local (2026-12-01T15:16:14Z)

[Fecho](../../../memory-bank/bolts/013-video/closure-walkthrough.md), [Fillmore confirmado pelo utilizador](../../../experiments/construction/013-video/closure-01/review-confirmation.json)
e [integração local da versão](../../../experiments/construction/013-video/integration-01/integration-proof.json),commit `a193014eb70c191dd8e2929ac33f68d7c0029062`.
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
