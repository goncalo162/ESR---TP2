# PHASE-05 — Vídeo, replicação e reprodução

## 1. Objetivo

Entregar vídeo MJPEG fragmentado a clientes, com quatro streams distintas em duas origens.

## 2. Contexto

Incremento 5 de sete, segundo [o roadmap](../08-IMPLEMENTATION-ROADMAP.md). O resultado é verificável antes da fase seguinte. Estado inicial: TODO. A fase descreve trabalho futuro; não atesta execução.

Estado atual: **DONE** (2026-12-02). TASK-019–024 estão DONE e V-019–V-024
foram executadas e aceites. A integração ponta a ponta e a revisão final da
versão estão registadas em [TASK-024](../tasks/PHASE-05/TASK-024.md) e no
[progresso do projeto](../15-PROJECT-PROGRESS.md). LOCAL-04/distribuição
permanecem no âmbito de TASK-030; a causa histórica de R17 continua
desconhecida e não foi inferida como resolvida.

## 3. Pré-requisitos

PHASE-04 concluída, com evidência do seu entregável; TASK-018 está DONE. Ler os contratos de [07](../07-API-AND-INTERFACES.md), a [arquitetura](../04-ARCHITECTURE.md) e os gates em [12](../12-RISKS-AND-DECISIONS.md). Dependências específicas estão na tabela e em cada tarefa.

## 4. Requisitos abrangidos

RF-007, RF-010, RF-011, RF-012, RF-013, RF-015, RNF-001, RNF-002, RNF-003, RP-001, RP-003, RP-006, RP-008. As descrições e critérios estão em [02](../02-REQUIREMENTS.md); esta fase pode implementar apenas parte de um requisito transversal, como mostra [13](../13-REQUIREMENTS-TRACEABILITY.md).

## 5. Tarefas

| Tarefa | Objetivo concreto | Dependências | Validação | Estado |
|---|---|---|---|---|
| [TASK-019](../tasks/PHASE-05/TASK-019.md) | Definir codec UDP e fragmentação de frames | TASK-002, TASK-004, TASK-011, TASK-018 | V-019 | DONE — 78 casos, clean verify 1537/0/0/0, manual Francisco 24/24, revisão Denji e integração `72c9f92` |
| [TASK-020](../tasks/PHASE-05/TASK-020.md) | Ler fontes MJPEG e controlar ritmo de publicação | TASK-002, TASK-003, TASK-019 | V-020 | DONE — partes A/B/C aceites; complemento humano C 6/6 e aprovação explícita Denji |
| [TASK-021](../tasks/PHASE-05/TASK-021.md) | Reencaminhar e replicar datagramas pela árvore ativa | TASK-014, TASK-015, TASK-016, TASK-017, TASK-019 | V-021 | DONE — V-021 aceite; limitação de revisão independente registada na tarefa e no relatório |
| [TASK-022](../tasks/PHASE-05/TASK-022.md) | Reconstituir frames com buffers e prazo limitados | TASK-019, TASK-021 | V-022 | DONE — V-022 40/40, manual Luis 7/7, revisão Waheed e integração local |
| [TASK-023](../tasks/PHASE-05/TASK-023.md) | Apresentar catálogo e vídeo numa janela Swing | TASK-012, TASK-022 | V-023 | DONE — V-023 e manual gráfico aceites; revisão Fillmore e integração local |
| [TASK-024](../tasks/PHASE-05/TASK-024.md) | Integrar duas origens e quatro streams ponta a ponta | TASK-008, TASK-018, TASK-020, TASK-021, TASK-022, TASK-023 | V-024 | DONE — I23/G-GUI 9/9, produtor 6/6, clean verify 1721/0/0/0, revisão Waheed e integração local |

## 6. Ordem de execução

TASK-019 → TASK-020 → TASK-021 → TASK-022 → TASK-023 → TASK-024. Esta ordem é segura; não iniciar a fase seguinte antes de cumprir o gate desta fase. A estrutura permite trabalho independente dentro da fase se as dependências explícitas estiverem concluídas e o progresso ficar coerente.

## 7. Dependências

O gate anterior e as dependências de cada tarefa são cumulativos. A tarefa inicial depende do fecho da fase anterior, direta ou transitivamente. Não há dependências em tarefas ainda não identificadas. Resolver recursos externos apenas no gate documentado, sem inventar resultados.

## 8. Componentes afetados

streaming, transporte UDP, server, client, app e perfis de conteúdos por origem. Os caminhos precisos e a distinção existente/planeado estão nas tarefas e em [05](../05-PROJECT-STRUCTURE.md).

## 9. Entregáveis

Reprodução real das quatro streams, ramos independentes e tráfego de dados condicionado pela tabela ativa. Preservar configurações, comandos e evidência de V-019 a V-024 nas tarefas e no progresso. Artefactos de testes não são prova de submissão ou de fases seguintes.

## 10. Estratégia de testes

Executar as validações da tabela nas tarefas correspondentes e a demonstração integrada da fase. Usar [09](../09-TESTING-STRATEGY.md) para oráculos, ambiente, evidência e casos de erro. Não adiar os unitários desta fase para PHASE-06.

## 11. Critérios de aceitação

- [x] Cada tarefa da tabela está DONE com critérios individuais satisfeitos.
- [x] Duas origens oferecem dois vídeos distintos cada, identificados e reproduzidos por UUID.
- [x] Fragmentação, reassemblagem, descarte de incompletos e replicação passam testes locais e GUI real.
- [x] O resultado «Reprodução real das quatro streams, ramos independentes e tráfego de dados condicionado pela tabela ativa.» é demonstrável no ambiente da fase.
- [x] Requisitos cobertos, limitações e recursos pendentes estão coerentes em 13 e 15.
- [x] Não há regressão nos componentes anteriores afetados pelas alterações.

## 12. Definition of Done

Coordenação do fecho: [Denji](../team/DENJI.md), com revisão dos três membros segundo a [coordenação da equipa](../team/00-COORDINATION.md). Autor e revisor de cada TASK constam na identificação; a atribuição não altera dependências ou estados.

Cumprir [14](../14-DEFINITION-OF-DONE.md), incluindo evidência real e passagem de contexto. Atualizar [15](../15-PROJECT-PROGRESS.md); marcar a fase DONE apenas depois de todas as tarefas e critérios.

## 13. Riscos e observações

Recurso MJPEG não confirmado, frames maiores que MTU, perda UDP e GUI headless devem ter tratamento explícito. Consultar [12](../12-RISKS-AND-DECISIONS.md) para mitigação e responsável. Metas numéricas do plano são propostas; obrigações do PDF continuam vinculativas.

## Fecho da fase — 2026-12-02

V-019–V-024, critérios da fase e Definition of Done foram verificados contra os
registos ligados nas tarefas e em [09](../09-TESTING-STRATEGY.md). O V-024
aprovado usou o JAR `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`,
79 hashes fonte/POM e clean verify JDK 21 `1721/0/0/0`, 33 XML; a versão foi
integrada localmente em `main` no commit
`2867c0dc2564d1b9bce8017f953234c08bed3f06`. Não foi feito push.

As revisões finais estão registadas nos fechos das tarefas: Denji em TASK-019 e
TASK-020/parte C, Fillmore em TASK-023, e Waheed na versão integrada de TASK-024.
Preserva-se a exceção já autorizada pelo utilizador em TASK-021: V-021 foi
aceite e fechada localmente sem revisão independente de Fillmore nem integração
em `main` naquele momento; não se afirma retroativamente que esses gates
ocorreram para V-021.

R17 permanece sem causa exata estabelecida. LOCAL-04 e G-MEDIA-DISTRIBUTION
continuam para TASK-030; não bloqueiam o entregável desta fase. PHASE-06 fica
disponível como fase seguinte, mas não é iniciada por este fecho.

## IMP-018 concluído — 2026-11-25T17:11:00Z

[Fecho](../../memory-bank/bolts/025-video/closure-walkthrough.md):leitor local e provas completos, versão integrada
localmente em maine896643. Sem pacing/loop/emissão/playback, sem iniciar
IMP-019 ou fechar TASK-020/PHASE-05. Test aceite após delegação expressa em
Codex, Denji confirmado; negativo pessoal preservado, sem manual humano fictício.
