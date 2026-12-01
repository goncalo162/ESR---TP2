# TASK-022 — Reconstituir frames com buffers e prazo limitados

## 1. Identificação

- ID: TASK-022
- Fase: [PHASE-05 — Vídeo, replicação e reprodução](../../phases/PHASE-05-STREAMING.md)
- Prioridade: P0
- Estado: DONE
- Responsável: [Denji](../../team/DENJI.md).
- Revisor: [Waheed](../../team/WAHEED.md), antes de integrar e marcar DONE.
- Dependências: [TASK-019](../PHASE-05/TASK-019.md), [TASK-021](../PHASE-05/TASK-021.md).
- Requisitos relacionados: [RF-015](../../02-REQUIREMENTS.md#rf-015), [RNF-001](../../02-REQUIREMENTS.md#rnf-001), [RNF-003](../../02-REQUIREMENTS.md#rnf-003), [RP-003](../../02-REQUIREMENTS.md#rp-003), [RP-006](../../02-REQUIREMENTS.md#rp-006).

## 2. Objetivo

Recuperar frames completos sob reordenação e descartar incompletos sem crescer memória.

## 3. Contexto

Esta tarefa contribui para o resultado da fase: Reprodução real das quatro streams, ramos independentes e tráfego de dados condicionado pela tabela ativa. A responsabilidade específica é reconstituir frames com buffers e prazo limitados. Consultar [arquitetura](../../04-ARCHITECTURE.md) e [rastreabilidade](../../13-REQUIREMENTS-TRACEABILITY.md) para a ligação ao sistema completo.

## 4. Pré-requisitos

Concluir e verificar evidências das dependências acima. Confirmar o estado real dos ficheiros em [05](../../05-PROJECT-STRUCTURE.md) e os gates da fase em [12](../../12-RISKS-AND-DECISIONS.md). Ficheiros existentes podem estar vazios; os modelos e serviços planeados só ficam disponíveis após as suas tarefas. Não substituir dependências reais por componentes fictícios na demonstração de integração.

## 5. Especificação técnica

Guardar até oito frames por stream/session, deadline de 250 ms desde primeiro fragmento. Validar consistência de todos os metadados e bitmap de fragmentos. Só entregar JPEG quando soma de bytes iguala frameLength e todos os índices estão presentes. Ordenar entrega por seq de frame e descartar frames mais antigos que o último mostrado; após timeout avançar sem esperar indefinidamente. Reinício de epoch limpa a sessão anterior. Relógio e frame sink são injetáveis.

Contrato normativo e limites: [07 — Interfaces](../../07-API-AND-INTERFACES.md). Modelo e invariantes: [06](../../06-DATA-MODEL.md). Aplicar apenas as partes relacionadas com esta tarefa, sem implementar funcionalidades posteriores.

## 6. Ficheiros e componentes envolvidos

Existente: client/StreamingClient.java; planeados: client/FrameAssembler.java e FrameAssemblerTest.java.

Os caminhos de pacotes Java acima são relativos a Projeto/src/main/java/pt/uminho/esr/ott ou, nos testes, Projeto/src/test/java/pt/uminho/esr/ott, salvo prefixo explícito. Caminhos marcados planeados não existem necessariamente. Confirmar antes de editar e preservar alterações alheias.

## 7. Passos de implementação

- [x] Implementar montagem indexada e validação do tamanho exato.
- [x] Eliminar duplicados e metadados contraditórios.
- [x] Implementar deadline/overflow com descarte contabilizado.
- [x] Entregar apenas frames completos e temporalmente admissíveis.

## 8. Regras e restrições

Respeitar a natureza dos requisitos ligados: obrigações do PDF prevalecem; escolhas propostas só mudam com decisão registada. Usar o mínimo necessário e manter isolamento por stream. Não declarar testes executados sem resultados. Não adicionar funcionalidades, bibliotecas ou alterações de infraestrutura fora do objetivo. Rever [segurança](../../10-SECURITY.md) para as entradas e recursos afetados.

## 9. Casos limite e tratamento de erros

Último fragmento chega primeiro, falta um fragmento, burst de frames fora de ordem, frame incompleto mais antigo, colisão de seq entre sessões e quantidade excessiva de frames.

## 10. Testes necessários

V-022: permutações determinísticas recuperam frame; perda expira; duplicado não aumenta memória nem deadline; flood não supera oito montagens; epoch novo limpa buffers. O teste de JPEG corrompido pertence ao decoder/player em V-023.

Detalhes gerais em [09](../../09-TESTING-STRATEGY.md). Estado inicial da validação: NÃO EXECUTADO. Guardar comandos, ambiente e resultado; verificações manuais devem identificar operador e evidência.

## 11. Critérios de aceitação

- [x] Reordenação não corrompe frames completos.
- [x] Perda e overflow têm fim e razão observáveis.
- [x] Não existe espera ilimitada por um fragmento.
- [x] Validação V-022 executada e evidência ligada no progresso.

## 12. Definition of Done

Todos os critérios acima satisfeitos, dependências verificadas, falhas relevantes resolvidas e [DoD](../../14-DEFINITION-OF-DONE.md) aplicável cumprida. Atualizar este estado, [15](../../15-PROJECT-PROGRESS.md) e [13](../../13-REQUIREMENTS-TRACEABILITY.md), distinguindo requisito parcialmente coberto de concluído. Nenhuma evidência de execução foi produzida por este ficheiro de planeamento.

## 13. Notas para a IA implementadora

Executar esta tarefa numa unidade de trabalho; se surgir decisão que afete tarefas seguintes, registá-la antes de avançar. Não alargar o objetivo para compensar uma dependência incompleta.

Na retoma de sessão, seguir [o guia](../../AI-IMPLEMENTATION-GUIDE.md). Se houver bloqueio real, registar causa, condição de desbloqueio e próxima ação; não inventar comportamento para contornar obrigação do enunciado.

## 14. Model de IMP-021 para revisão — 2026-11-30T16:24:02Z

Utilizador selecionou027 apenas Model; [modelo](../../../memory-bank/bolts/027-video/ddd-01-domain-model.md)
com Q-C-53/54 por aprovar. Sem fonte lido/analisado/alterado ou execução de
Java/Maven/testes. Dois caminhos do ADD preservados; F01–F20/V-022 por executar.
V-ADD interrompido por erro pré-existente de parse, não aprovado (LOCAL-01).
current_stage=model, stages_completed=[], completed=null; história004 planned.
Sem Design/ADR/Implement/commits/push/outro IMP. Regressão JDK21, manual humano
aplicável antes de Test, revisão final Waheed e integração para fecho; nenhum
novo gate externo. Não concluir TASK-020 ou fase nem resolver R17 por inferência.

## 15. Model/Q-C-53/54 aprovados; Design para revisão — 2026-11-30T16:41:23Z

[Design](../../../memory-bank/bolts/027-video/ddd-02-technical-design.md) concretiza a ordem M→D→O, contexto,
janela terminal512, limites e APIs de tempo/saída. Chamador deve executar tick
sem datagramas; não se presume scheduler/integração. Dois caminhos, sem fontes
Java/Implement/testes/Maven/commits/push. F01–F20/V-022 por executar.
LOCAL-01 preservado; correção documental apresentada, não aplicada, V-ADD
real não aprovado. current_stage=design, só Model concluído; revisão Waheed,
manual humano aplicável antes de Test, regressão JDK21 e integração mantidos.

## 16. Design aprovado; revisão ADR para aceitação — 2026-11-30T18:28:46Z

[A01–A06](../../../memory-bank/bolts/027-video/adr-review.md) conferidos nos fontes reais, sem impedimento
para a biblioteca limitada aos dois caminhos. Payload/cópias, contexto externo,
clock/tick, guard/reentrância e memória explicitados, sem composição fictícia
App/player/scheduler. LOCAL-01 resolvido após patch documental de oito paths
explicitamente autorizado e V-ADD real saída0; negativos e originais preservados.
Só Model/Design aceites, current_stage=adr. F01–F20/V-022 não executados; código/
POM/testes inalterados, sem Implement/Maven/commits/push/outro IMP. Mantêm-se
regressão JDK21, manual aplicável antes de Test, Waheed e integração, sem novos gates.

## 17. ADR aprovada; Implement para revisão — 2026-11-30T18:54:26Z

[Walkthrough](../../../memory-bank/bolts/027-video/implementation-walkthrough.md): apenas os dois caminhos
Java autorizados, biblioteca autónoma com contexto/tempo/sink explícitos.
F01–F20 atuais40/40 e clean verify JDK21:1652/0/0/0,28XML, BUILD SUCCESS.
Os1612 históricos mantêm fontes/asserções/prazos; sem novos componentes ou
integração App/player/scheduler. LOCAL-01/negativos/R17 sem causa preservados.

current_stage=implement, apenas Model/Design/ADR aceites. Implement/Test não
aprovados, sem fecho/commits/push/outro IMP. V-022 consolidado, manual humano
aplicável antes de aprovar Test, revisão final Waheed e integração continuam
pendentes; nenhum gate externo adicional. Não concluir TASK-020 ou fase.

## 18. Implement aprovado; Test técnico consolidado — 2026-12-01T12:19:41Z

[Relatório](../../../memory-bank/bolts/027-video/ddd-03-test-report.md): V-022/F01–F20 consolidado20/20 famílias,
40/40 testes. Regressão JDK21 aceite1652/0/0/0,28XML reutilizada com73 hashes
Java/POM iguais. JAR fixado76c61122…620b96, sem rebuild ou mudança de código.
[Manual pessoal](../../../memory-bank/bolts/027-video/manual-humano.md) preparado; ensaio automático7/7 não o substitui.
Falhas auxiliares anteriores e históricos preservados, sem integração alegada.

current_stage=test, só Model/Design/ADR/Implement aceites, completed=null.
Test depende da repetição pessoal do utilizador antes de aprovação. Waheed e
integração pendentes para DONE; TASK-022 IN PROGRESS, sem fecho/commits/push/
outroIMP/gates externos novos. R17 inicial sem causa; TASK-020 não concluída.

## 19. Test aprovado; fecho preparado para revisão — 2026-12-01T12:24:07Z

O utilizador aprovou V-022/Test e o [manual pessoal de Luis](../../../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json):
sete etapas técnicas positivas, sete respostas sim, exit0. [Aceitação](../../../experiments/construction/027-video/test-acceptance-01/acceptance.json)
registada sem reescrever o report original. [Preparação de fecho](../../../memory-bank/bolts/027-video/closure-review.md),
fontes/JAR/históricos/negativos preservados, sem novo build/teste ou código.
V-022/F01–F20:40/40; regressão JDK21 preservada1652/0/0/0,28XML.

Todas as cinco etapas aceites; bolt in-progress/current_stage=test/completed=null.
TASK-022 mantém IN PROGRESS até revisão final Waheed e integração da versão
revista. Sem integração App/player/scheduler alegada; R17 inicial sem causa
estabelecida. Não há gates externos adicionais, fecho, commits, push ou outroIMP.
TASK-020 e fases restantes não são concluídas por esta aceitação.

## 20. DONE após revisão e integração — 2026-12-01T12:34:39Z

Fecho e commits autorizados; revisão final de Waheed desta versão explicitamente
confirmada pelo utilizador. [Integração local](../../../experiments/construction/027-video/integration-01/integration-proof.json)
em main `09e72f3d23b168c934ad6c9359eb612e435b9ee5`. [Fecho](../../../memory-bank/bolts/027-video/closure-walkthrough.md)
e cascata specsmd: bolt/história complete, implemented=true; TASK-022 DONE.
Test/V-022/F01–F20/40 testes e manual pessoal Luis7/7 aceites; regressão JDK21
preservada1652/0/0/0. Unidade005/PHASE-05 mantêm IN PROGRESS.

Código/JAR/negativos/originais preservados; sem App/player/scheduler integrado,
R17 inicial sem causa estabelecida. Sem novo build, push, outroIMP ou gate externo.
