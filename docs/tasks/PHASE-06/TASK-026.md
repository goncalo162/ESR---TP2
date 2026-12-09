# TASK-026 — Demonstrar alternativas e adaptação no cenário de seis nós

## 1. Identificação

- ID: TASK-026
- Fase: [PHASE-06 — Integração e avaliação em CORE](../../phases/PHASE-06-CORE-VALIDATION.md)
- Prioridade: P0
- Estado: IN PROGRESS
- Responsável: [Fillmore](../../team/FILLMORE.md).
- Revisor: [Waheed](../../team/WAHEED.md), antes de integrar e marcar DONE.
- Dependências: [TASK-025](../PHASE-06/TASK-025.md).
- Requisitos relacionados: [RF-006](../../02-REQUIREMENTS.md#rf-006), [RF-009](../../02-REQUIREMENTS.md#rf-009), [RF-014](../../02-REQUIREMENTS.md#rf-014), [RNF-003](../../02-REQUIREMENTS.md#rnf-003), [RC-001](../../02-REQUIREMENTS.md#rc-001), [RP-005](../../02-REQUIREMENTS.md#rp-005).

## 2. Objetivo

Comprovar escolha por RTT, recuperação e retorno de nós em rede emulada.

## 3. Contexto

Esta tarefa contribui para o resultado da fase: Manifestos, logs, capturas e resultados reais dos três cenários; as metas são aprovadas ou limitações registadas. A responsabilidade específica é demonstrar alternativas e adaptação no cenário de seis nós. Consultar [arquitetura](../../04-ARCHITECTURE.md) e [rastreabilidade](../../13-REQUIREMENTS-TRACEABILITY.md) para a ligação ao sistema completo.

## 4. Pré-requisitos

Concluir e verificar evidências das dependências acima. Confirmar o estado real dos ficheiros em [05](../../05-PROJECT-STRUCTURE.md) e os gates da fase em [12](../../12-RISKS-AND-DECISIONS.md). Ficheiros existentes podem estar vazios; os modelos e serviços planeados só ficam disponíveis após as suas tarefas. Não substituir dependências reais por componentes fictícios na demonstração de integração.

## 5. Especificação técnica

Reutilizar CORE/topologies/cenario2.xml e os seis equipamentos atuais: Servidor, Router1/2/3 e Cliente1/2. Definir explicitamente onde correm S, R1/R2/R3 e C1/C2; os routers Linux do CORE podem alojar os relays sem perder o seu papel IP. Construir o grafo de vizinhança a partir de endpoints alcançáveis nesse cenário, verificando caminhos alternativos e a sua dependência da underlay. As ligações overlay podem atravessar vários links IP; não são obrigadas a replicar todas as arestas físicas. Não criar outro XML por defeito nem impor o grafo alternativo anteriormente proposto. Fixar duas condições de atraso para tornar um caminho preferível e depois inverter. Testar separadamente morte de processo relay, quebra de TCP/UDP da aresta overlay e falha física com recuperação IP. Falha de processo ou da ligação TCP deve provocar recuperação aplicacional quando há alternativa. No ensaio exclusivo de UDP, com TCP/sondas saudáveis, a resposta 3B aprova declarar a limitação: não exigir troca de parent nem recuperação automática. Registar perda/frames e ausência de mecanismo de deteção UDP. Uma falha física pode ser resolvida pelo IP; registar a rota IP antes/depois.

Contrato normativo e limites: [07 — Interfaces](../../07-API-AND-INTERFACES.md). Modelo e invariantes: [06](../../06-DATA-MODEL.md). Aplicar apenas as partes relacionadas com esta tarefa, sem implementar funcionalidades posteriores.

## 6. Ficheiros e componentes envolvidos

Existente: CORE/topologies/cenario2.xml; planeados: perfis .properties para os seus processos e experiments/scenario-2/. Só adaptar o XML por necessidade concreta documentada, preservando o original.

Os caminhos de pacotes Java acima são relativos a Projeto/src/main/java/pt/uminho/esr/ott ou, nos testes, Projeto/src/test/java/pt/uminho/esr/ott, salvo prefixo explícito. Caminhos marcados planeados não existem necessariamente. Confirmar antes de editar e preservar alterações alheias.

## 7. Passos de implementação

- [ ] Criar configuração e verificar dois percursos overlay válidos.
- [ ] Iniciar consumo partilhado e capturar seleção inicial.
- [ ] Aplicar falhas separadas com instantes registados e observar reativação.
- [ ] Alterar atraso sustentado e medir histerese, retomar nó e repetir.

## 8. Regras e restrições

Respeitar a natureza dos requisitos ligados: obrigações do PDF prevalecem; escolhas propostas só mudam com decisão registada. Usar o mínimo necessário e manter isolamento por stream. Não declarar testes executados sem resultados. Não adicionar funcionalidades, bibliotecas ou alterações de infraestrutura fora do objetivo. Rever [segurança](../../10-SECURITY.md) para as entradas e recursos afetados.

## 9. Casos limite e tratamento de erros

A alternativa overlay pode partilhar underlay com o ramo falhado; assegurar que a falha não corta os dois caminhos. Numa partição total esperar UNAVAILABLE, não recuperação.

## 10. Testes necessários

V-026: três repetições por condição; medir fim do vídeo antes e primeiro frame após falha; snapshots e logs mostram parent alterado; jitter pequeno não gera oscilações; um consumidor sair não interrompe o outro.

Detalhes gerais em [09](../../09-TESTING-STRATEGY.md). Estado inicial da validação: NÃO EXECUTADO. Guardar comandos, ambiente e resultado; verificações manuais devem identificar operador e evidência.

Resposta 3B / ADR-025: ensaio de bloqueio exclusivo UDP deve ser separado das falhas TCP/processo; não apresentar recuperação IP ou descarte como recuperação automática da overlay.

## 11. Critérios de aceitação

- [ ] Caminhos e condições estão identificados.
- [ ] Recuperação é atribuível ao mecanismo correto.
- [ ] Resultados incluem sucesso, interrupção e limites reais.
- [ ] Validação V-026 executada e evidência ligada no progresso.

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

## Parte A — Plan para revisão

O 015-core está em Plan para V-026-A. O mapeamento, os oráculos e os
prazos propostos aguardam aprovação. A extensão CORE de V-035 continua
em proposta separada e a parte B pertence ao 030-core.
[Plan](../../../memory-bank/bolts/015-core/implementation-plan.md)

## Parte A — Implement para revisão

Plan aprovado, com A1–A6 e três repetições por condição. Perfis e
auxiliares preparados. Preflight real confirmou os percursos IP, o
volume e o JDK 21 gráfico. O V-026-A consolidado e G-CORE aguardam
a prova real e o manual pessoal antes da aprovação de Test. Revisão
de Waheed e integração precedem o fecho.
[Implement](../../../memory-bank/bolts/015-core/implementation-walkthrough.md)

## Extensão V-035/D22 no CORE aprovada

Luis aprovou Implement de A1–A6 e o âmbito do subensaio separado,
dependente de IMP-036 integrado. A aprendizagem nos dois extremos
precede a segunda morte e a retoma de vídeo é verificada pela aresta
direta. Implement da extensão aguarda revisão. Test requer A1–A6,
o subensaio V-035/D22 em CORE real e o manual pessoal de Luis.
[Protocolo do subensaio](../../../experiments/scenario-2/failures/d22.md)

## Parte A — Série em CORE real executada

Implement foi aprovado, incluindo D22. Em Test, as 18 tentativas de
A1–A6 registaram 5 PASS, 5 FAIL e 8 INCONCLUSIVE. As três repetições D22
confirmaram a aprendizagem antes da segunda perda, a ligação TCP direta
e a retoma do vídeo com a intenção original. O fecho foi verificado nas
21 sessões. V-026-A, o manual, G-CORE e Test continuam pendentes de aceitação.
Revisão de Waheed e integração continuam necessárias para o fecho do 015-core.
[Relatório de Test](../../../memory-bank/bolts/015-core/test-walkthrough.md)

Luis aprovou D22 tecnicamente (3/3). A2 passou uma nova repetição com corte
seletivo efetivo e a sessão alternativa intacta. A5 tem recolha temporal
mais precisa por observação. O manual completo fica adiado até haver nova
evidência técnica suficiente. V-026-A, Test, G-CORE, Waheed e integração
permanecem pendentes. [Prova A2 e propostas](../../../experiments/construction/015-core/test-a2-01/follow-up.md)

A série complementar completou os três PASS de A1 e A2. A3, A4 e A6
passaram uma nova repetição cada e ficam em 2/3. A5 comprovou o registo
temporal em CORE e continua sem classificação aprovada. D22 mantém 3/3
tecnicamente aceite. V-026-A, o manual, Test, G-CORE, Waheed e integração
permanecem pendentes. [Matriz consolidada](../../../experiments/construction/015-core/test-follow-up-01/matrix.json)

Luis aceitou A1, A2 e D22 como 3/3. A3, A4 e A6 completaram três
repetições positivas. A5 aguarda aprovação do perfil com um único relay
de vídeo em C1 e caminho IP alternativo. V-026-A, o manual, Test,
G-CORE, Waheed e integração permanecem pendentes.
[Matriz atual](../../../experiments/construction/015-core/test-completion-01/matrix.json) · [Proposta A5](../../../experiments/construction/015-core/test-completion-01/a5-profile-proposal.md)

Luis aceitou A3, A4 e A6 e aprovou o perfil A5. Três cortes no CORE
confirmaram o desvio IP, a ligação C1↔R2 e novos frames de R2. A
ligação R1↔R2 mudou de sessão e tuplo e os três veredictos de A5
ficaram FAIL. A parte A permanece em Test, com V-026-A, manual, G-CORE,
Waheed e integração pendentes. [A5](../../../experiments/construction/015-core/test-a5-profile-01/report.md)

A revisão de A5 aprovada passou os controlos offline e três sessões
CORE na classe de reconvergência IP seguida de reconexão R1↔R2.
V-026-A está tecnicamente consolidado, com Test ainda em curso.
O manual pessoal, G-CORE, Waheed e integração ficam pendentes.
[Prova A5 revista](../../../experiments/construction/015-core/test-a5-oracle-01/report.md)

A parte A está DONE com Test, G-CORE, parecer final de Waheed e integração
local. Luis dispensou a repetição manual completa. TASK-026 permanece em
curso até à parte B, V-026-B, no 030-core.
[Fecho da parte A](../../../memory-bank/bolts/015-core/closure-walkthrough.md)

Em 9 de dezembro de 2026, Luis confirmou que os testes da parte B passaram,
informou que os logs ficaram fora do Git e autorizou o fecho de 030-core
e IMP-027. A TASK-026 permanece em curso para consolidar os resultados
por condição e a identificação da versão ensaiada. O parecer final de
Waheed sobre a parte B fica por documentar.
[Fecho da parte B](../../../memory-bank/bolts/030-core/closure-walkthrough.md)
