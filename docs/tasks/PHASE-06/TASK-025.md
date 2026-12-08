# TASK-025 — Preparar CORE e comprovar replicação no cenário de quatro nós

## 1. Identificação

- ID: TASK-025
- Fase: [PHASE-06 — Integração e avaliação em CORE](../../phases/PHASE-06-CORE-VALIDATION.md)
- Prioridade: P0
- Estado: DONE
- Responsável: [Waheed](../../team/WAHEED.md).
- Revisor: [Denji](../../team/DENJI.md), antes de integrar e marcar DONE.
- Dependências: [TASK-024](../PHASE-05/TASK-024.md).
- Requisitos relacionados: [RF-011](../../02-REQUIREMENTS.md#rf-011), [RNF-004](../../02-REQUIREMENTS.md#rnf-004), [RC-001](../../02-REQUIREMENTS.md#rc-001), [RP-005](../../02-REQUIREMENTS.md#rp-005), [RP-008](../../02-REQUIREMENTS.md#rp-008).

## 2. Objetivo

Validar replicação em quatro processos overlay numa bancada CORE reproduzível.

## 3. Contexto

Esta tarefa contribui para o resultado da fase: Manifestos, logs, capturas e resultados reais dos três cenários; as metas são aprovadas ou limitações registadas. A responsabilidade específica é preparar core e comprovar replicação no cenário de quatro nós. Consultar [arquitetura](../../04-ARCHITECTURE.md) e [rastreabilidade](../../13-REQUIREMENTS-TRACEABILITY.md) para a ligação ao sistema completo.

## 4. Pré-requisitos

Concluir e verificar evidências das dependências acima. Confirmar o estado real dos ficheiros em [05](../../05-PROJECT-STRUCTURE.md) e os gates da fase em [12](../../12-RISKS-AND-DECISIONS.md). Ficheiros existentes podem estar vazios; os modelos e serviços planeados só ficam disponíveis após as suas tarefas. Não substituir dependências reais por componentes fictícios na demonstração de integração.

## 5. Especificação técnica

Reutilizar CORE/topologies/cenario1.xml existente, sem criar uma topologia alternativa por defeito. Confirmar JDK/GUI e mapear os equipamentos atuais para os processos: Servidor→S, Router1→R, Cliente1→C1 e Cliente2→C2. No CORE é possível executar o relay no namespace Linux do router, como admite o enunciado (p. 2); a recomendação de terminais não obriga a recriar o cenário. Bootstrap é serviço adicional no host de S. Arestas overlay propostas S–R,R–C1,R–C2; X=1,3,1,1. Derivar os IPs/interfaces do XML e da sessão real; substituir os endpoints 127.0.0.1 dos exemplos locais por endereços CORE. Confirmar alcance antes de avaliar vídeo. Só propor alterações mínimas ao XML se uma limitação concreta impedir requisitos, preservando o original e registando motivo.

Contrato normativo e limites: [07 — Interfaces](../../07-API-AND-INTERFACES.md). Modelo e invariantes: [06](../../06-DATA-MODEL.md). Aplicar apenas as partes relacionadas com esta tarefa, sem implementar funcionalidades posteriores.

## 6. Ficheiros e componentes envolvidos

Existentes: CORE/container/Dockerfile, docker-compose.yml e CORE/topologies/cenario1.xml; planeados: perfis .properties específicos deste cenário em CORE/volume/ott/ e evidências em experiments/scenario-1/. Não há novo XML obrigatório.

Os caminhos de pacotes Java acima são relativos a Projeto/src/main/java/pt/uminho/esr/ott ou, nos testes, Projeto/src/test/java/pt/uminho/esr/ott, salvo prefixo explícito. Caminhos marcados planeados não existem necessariamente. Confirmar antes de editar e preservar alterações alheias.

## 7. Passos de implementação

- [x] Validar runtime, X11, volume /volume e MTU, sem permissões globais desnecessárias.
- [x] Abrir cenario1.xml existente e preparar a tabela processo→equipamento→IP/porto e os perfis de configuração correspondentes.
- [x] Copiar JAR/config/media e iniciar manualmente por terminal de nó CORE.
- [x] Capturar tronco e ramos durante play de um e dois clientes e após stop.

## 8. Regras e restrições

Respeitar a natureza dos requisitos ligados: obrigações do PDF prevalecem; escolhas propostas só mudam com decisão registada. Usar o mínimo necessário e manter isolamento por stream. Não declarar testes executados sem resultados. Não adicionar funcionalidades, bibliotecas ou alterações de infraestrutura fora do objetivo. Rever [segurança](../../10-SECURITY.md) para as entradas e recursos afetados.

## 9. Casos limite e tratamento de erros

JAR não montado, JAVA_HOME incompatível com arquitetura, JDK headless, IP publicitado errado e captura da mesma trama em interfaces diferentes. Não multiplicar contagem por capturar vários pontos da underlay.

## 10. Testes necessários

V-025: no estado estável comparar chaves (stream,session,seq,index) por ligação lógica; S→R tem uma cópia, R→C1 e R→C2 uma cada; depois do último stop não há datagramas de vídeo após o prazo de poda.

Detalhes gerais em [09](../../09-TESTING-STRATEGY.md). Estado inicial da validação: NÃO EXECUTADO. Guardar comandos, ambiente e resultado; verificações manuais devem identificar operador e evidência.

## 11. Critérios de aceitação

- [x] Cenário tem quatro processos overlay identificados.
- [x] Mapeamento overlay→host→IP/porto é reproduzível.
- [x] Capturas e counters demonstram cópia única no tronco.
- [x] Validação V-025 executada e evidência ligada no progresso.

## 12. Definition of Done

Todos os critérios acima satisfeitos, dependências verificadas, falhas relevantes resolvidas e [DoD](../../14-DEFINITION-OF-DONE.md) aplicável cumprida. Atualizar este estado, [15](../../15-PROJECT-PROGRESS.md) e [13](../../13-REQUIREMENTS-TRACEABILITY.md), distinguindo requisito parcialmente coberto de concluído. Nenhuma evidência de execução foi produzida por este ficheiro de planeamento.

## 13. Notas para a IA implementadora

Executar esta tarefa numa unidade de trabalho; se surgir decisão que afete tarefas seguintes, registá-la antes de avançar. Não alargar o objetivo para compensar uma dependência incompleta.

Na retoma de sessão, seguir [o guia](../../AI-IMPLEMENTATION-GUIDE.md). Se houver bloqueio real, registar causa, condição de desbloqueio e próxima ação; não inventar comportamento para contornar obrigação do enunciado.

## Implement do 014-core — 2026-12-03T16:55:59Z

A parte A tem perfis e [guia de sessão](../../../experiments/scenario-1/environment.md)
com mapa estático, arranque normal e apresentação. As verificações locais de
Implement estão no [walkthrough](../../../memory-bank/bolts/014-core/implementation-walkthrough.md).

## Test e fecho do 014-core — 2026-12-03T17:20:25Z

Na sessão CORE 1, o ensaio automático verificou o mapa e os cinco processos,
observou frames apresentados em C1 e C2 e confirmou o fecho das cinco JVMs.
Luis confirmou o teste positivo e revisto após a repetição pessoal e autorizou
o fecho de Test, V-025-A, G-CORE e G-GUI. `014-core`/IMP-024 está concluído e
integrado localmente; V-025-B continua por executar no 029-core. A TASK-025
mantém-se IN PROGRESS até V-025-B e à revisão do pai.
[Resultados e limitações](../../../memory-bank/bolts/014-core/test-walkthrough.md) ·
[Fecho do bolt](../../../memory-bank/bolts/014-core/closure-walkthrough.md)

## Parte B — checkpoint Plan,por aprovar

IMP-025/029-core preparado apenas emPlan na base8f88fd2a.
[Plano](../../../memory-bank/bolts/029-core/implementation-plan.md):capturas
canónicas deR porinterface/direção,mesmaA emC1/C2,chaves/bytes/contadores,janelas
pré-fixadas,Stop parcial e final,poda medida,perdas de captura e cleanup limitados.
ParteA não é reexecutada nesta etapa;histórico/negativos preservados. Os sources
transitóriosA/B faltam,mas os mesmos binários porhash existem nos recursos do
projeto;origem equivalente proposta emLOCAL01. LOCAL02 distingue contadores
PCAP de contadores internos não expostos pelaCLI,sem extensão Java inferida.
V-025-B/G-CORE desta parte,manual humano,Denji e integração ainda pendentes.
TASK-025 continua IN PROGRESS;apenas conferência dos critériosA+B permite propor
fecho do pai. Nenhuma sessão/medição ou aprovação atual foi inventada.

## ParteB — Implement para revisão,prova real pendente

[Walkthrough029-core](../../../memory-bank/bolts/029-core/implementation-walkthrough.md).
Plan/LOCAL01/02 aprovados;49 testes offline atuais do analisador/coletor OK.
Negativos preservados,sem alterar Java/topologia/infraestrutura. Docker indisponível
e runtime antigo ausente impediram prova CORE:nenhuma medição/captura real ou
manual humano desta parte executado. métricasCSV só com cabeçalho.
V-025-B integral,G-CORE,manual humano,Test,revisão Denji e integração pendentes.
TASK-025 mantém IN PROGRESS;A+B têm de ser conferidas antes de DONE.

## Parte B — retoma em CORE real

O coletor foi executado no cenário 1 com cinco JVMs reais, CORE 9.2.1 e
capturas nos três pontos previstos. A terceira execução chegou ao fim
de W1 com uma sequência em falta nos dois pontos ativos. C2 recusou
Play antes de W2. As correções do coletor e os negativos estão arquivados.
V-025-B integral, G-CORE desta parte, Test, manual humano, revisão de Denji
e integração continuam pendentes.
[Implement e evidência](../../../memory-bank/bolts/029-core/implementation-walkthrough.md)

O ensaio seguinte com o JAR aprovado completou W1/W2/W3. Em W1 faltou a
sequência 601, em W2 e W3 houve faltas nos ramos. O cliente restante
continuou a apresentar vídeo após o primeiro Stop e foi observado
silêncio após o último. V-025-B reprovou os critérios de continuidade
e igualdade por chave. A TASK-025 continua em curso.
[Resultados da repetição](../../../experiments/construction/029-core/diagnosis-jfr-01/README.md)

A decisão de manter o 029-core em Implement fica registada. A proposta
de diagnóstico em R aguarda autorização própria. G-CORE e Test desta
parte continuam pendentes. Luis fará o manual antes de aprovar Test.
Revisão Denji e integração precedem o fecho da tarefa.
[Decisão e correlação arquivada](../../../memory-bank/bolts/029-core/bolt.md#decisão-de-estado--7-de-dezembro)

## Parte B — correção da cache UDP para revisão

Luis aceitou o diagnóstico da ocorrência instrumentada em R e autorizou
a renovação antecipada da cache UDP nos dois ficheiros registados. A
série W1/W2/W3 só será repetida após revisão da correção e do JAR normal.
A lacuna canónica de 601 e as faltas W2/W3 mantêm causas por confirmar.
V-025-B permanece reprovado. G-CORE e Test ficam pendentes. Luis fará
o manual após uma execução válida e antes de aprovar Test. O fecho
exige revisão de Denji e integração.
[Pacote de revisão](../../../experiments/construction/029-core/cache-refresh-correction-01/README.md)

## Parte B — série técnica com o JAR revisto

Passaram três repetições independentes de W1/W2/W3 no CORE com o JAR
revisto, preservando o negativo canónico anterior. O 029-core continua
em Implement para revisão. G-CORE, manual humano, aprovação de Test,
revisão de Denji e integração mantêm a TASK-025 em curso.
[Série técnica e critérios verificados](../../../experiments/construction/029-core/verify-cache-core-01/README.md)

## Parte B — Implement aprovado e Test em curso

Luis aprovou Implement e a série técnica V-025-B. O manual pessoal com
o JAR revisto está preparado. G-CORE, aprovação de Test, revisão de Denji
e integração mantêm a TASK-025 em curso.
[Relatório de Test e roteiro](../../../memory-bank/bolts/029-core/test-walkthrough.md)

## Parte B — Test, V-025-B e G-CORE aprovados

Luis aprovou Test depois do ensaio pessoal com o JAR revisto, a análise
PASS das três janelas e a remoção da sessão. A TASK-025 continua em curso
até à revisão de Denji e à integração da versão revista.
[Relatório de Test](../../../memory-bank/bolts/029-core/test-walkthrough.md) · [Pacote para Denji](../../../memory-bank/bolts/029-core/closure-review.md)

## Fecho de V-025-A e V-025-B — 8 de dezembro

TASK-025 fica DONE. A parte A foi aceite no 014-core. A parte B passou
três repetições técnicas e o ensaio de Luis com o JAR revisto. Luis
confirmou o parecer final de Denji e a integração em `main` local foi
conferida. O agregado inclui 140 linhas das quatro execuções aprovadas.
As faltas históricas de 601 e W2/W3 continuam sem causa confirmada.
[Parte A](../../../memory-bank/bolts/014-core/closure-walkthrough.md) · [Parte B e integração](../../../memory-bank/bolts/029-core/closure-walkthrough.md) · [Métricas](../../../experiments/scenario-1/metrics.csv)
