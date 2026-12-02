# TASK-021 — Reencaminhar e replicar datagramas pela árvore ativa

## 1. Identificação

- ID: TASK-021
- Fase: [PHASE-05 — Vídeo, replicação e reprodução](../../phases/PHASE-05-STREAMING.md)
- Prioridade: P0
- Estado: DONE — V-021 automatizada aceite pelo utilizador em 2026-11-28; fecho local autorizado explicitamente.
- Responsável: [Waheed](../../team/WAHEED.md).
- Revisor: [Fillmore](../../team/FILLMORE.md); revisão independente não ocorreu no fecho local de V-021, autorizado explicitamente pelo utilizador. Essa limitação é preservada abaixo; não se afirma uma revisão retroativa.
- Dependências: [TASK-014](../PHASE-04/TASK-014.md), [TASK-015](../PHASE-04/TASK-015.md), [TASK-016](../PHASE-04/TASK-016.md), [TASK-017](../PHASE-04/TASK-017.md), [TASK-019](../PHASE-05/TASK-019.md).
- Requisitos relacionados: [RF-007](../../02-REQUIREMENTS.md#rf-007), [RF-010](../../02-REQUIREMENTS.md#rf-010), [RF-011](../../02-REQUIREMENTS.md#rf-011), [RF-015](../../02-REQUIREMENTS.md#rf-015), [RNF-001](../../02-REQUIREMENTS.md#rnf-001), [RNF-002](../../02-REQUIREMENTS.md#rnf-002), [RP-006](../../02-REQUIREMENTS.md#rp-006).

## 2. Objetivo

Implementar e compor o caminho UDP de vídeo OTT1 desde a injeção local da
origem até ao fan-out por snapshot ativo, sem bloquear o controlo TCP.

## 3. Contexto

Esta tarefa contribui para o resultado da fase: Reprodução real das quatro streams, ramos independentes e tráfego de dados condicionado pela tabela ativa. A responsabilidade específica é reencaminhar e replicar datagramas pela árvore ativa. Consultar [arquitetura](../../04-ARCHITECTURE.md) e [rastreabilidade](../../13-REQUIREMENTS-TRACEABILITY.md) para a ligação ao sistema completo.

## 4. Pré-requisitos

Concluir e verificar evidências das dependências acima. Confirmar o estado real dos ficheiros em [05](../../05-PROJECT-STRUCTURE.md) e os gates da fase em [12](../../12-RISKS-AND-DECISIONS.md). Ficheiros existentes podem estar vazios; os modelos e serviços planeados só ficam disponíveis após as suas tarefas. Não substituir dependências reais por componentes fictícios na demonstração de integração.

## 5. Especificação técnica

Integrar `UdpTransport` e `StreamForwarder` com snapshot imutável e composição
de `OttApplication`. O socket UDP de vídeo liga a `advertised.host:data.port`;
controlo continua TCP e `Transport.java` não se altera. Validar endpoint contra
upstream confirmado, epoch e StreamKey antes de entregar localmente/replicar;
SERVER injeta frames pelo `StreamingServer.FramePort` existente, sem fingir
origem UDP externa. Deduplicar por stream/session/frame/fragmento em janela
limitada. Destinos são conjunto de vizinhos confirmados, nunca lista por
cliente final. Cada sessão downstream tem FIFO egress partilhada por streams,
capacidade total `video.egress.capacity` (1..256); saturação remove o item mais
antigo independentemente de `streamId`, conta a perda para a stream removida e
admite o mais recente. Controlo e outras saídas mantêm progresso.

Hostnames ASCII continuam suportados: o transporte resolve peers em background,
com a política por-host de Q-C-52 (3 tentativas totais por ciclo, cooldown de
5 s, falha não fatal). Warmup considera apenas grants visíveis com o relógio
injetado; hosts que desaparecem de todas as rotas visíveis e os retries pendentes
são removidos. Drops enquanto a resolução aquece não contam como prova V-021.

Contrato normativo e limites: [07 — Interfaces](../../07-API-AND-INTERFACES.md). Modelo e invariantes: [06](../../06-DATA-MODEL.md). Aplicar apenas as partes relacionadas com esta tarefa, sem implementar funcionalidades posteriores.

## 6. Ficheiros e componentes envolvidos

Ficheiros de produção abrangidos pelo âmbito original de V-021, posteriormente
implementado e validado conforme a evidência indicada na secção 10:

1. `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java`: autorização, deduplicação, entrega local, fan-out, FIFO partilhada por sessão downstream e counters.
2. `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java`: bind `advertised.host:data.port`, ingresso/egresso UDP OTT1 não bloqueante, limites e fecho; exclusivamente dados de vídeo.
3. `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java`: ligar transporte e forwarder aos papéis overlay, `routingSnapshot`, `FramePort` da origem e ciclo de vida.

Ficheiros de teste usados no âmbito V-021:

1. `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java` (existe): domínio, autorização, dedup/fan-out, counters, injeção local e política drop-oldest cruzada.
2. `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java` (novo): socket UDP loopback, limites, callbacks e fecho.
3. `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java` (existe): wiring de portas e lifecycle.
4. `Projeto/src/test/java/pt/uminho/esr/ott/integration/VideoForwardingIntegrationTest.java` (novo): V-021 com composição de produção e UDP loopback origem→relay→dois sinks.

`Projeto/src/main/java/pt/uminho/esr/ott/transport/Transport.java` ficou
inalterado. Os limites de âmbito acima são os do V-021; os resultados reais e
a exceção de revisão/integração na aceitação original estão registados na
[evidência V-021](../../../memory-bank/bolts/012-video/ddd-03-test-report.md).

## 7. Passos de implementação

- [x] Criar UDP ingress/egress OTT1 e compor na aplicação, com encerramento e limites.
- [x] Aplicar filtragem de upstream/sessão/epoch e deduplicação por stream.
- [x] Replicar bytes para cada downstream uma única vez.
- [x] Aplicar FIFO agregada por sessão downstream; drop-oldest global entre streams quando saturada.
- [x] Instrumentar admissão/envio/entrega/descarte e provar saturação/isolamento de saídas.

## 8. Regras e restrições

Respeitar a natureza dos requisitos ligados: obrigações do PDF prevalecem; escolhas propostas só mudam com decisão registada. Usar o mínimo necessário e manter isolamento por stream. Não declarar testes executados sem resultados. Não adicionar funcionalidades, bibliotecas ou alterações de infraestrutura fora do objetivo. Rever [segurança](../../10-SECURITY.md) para as entradas e recursos afetados.

## 9. Casos limite e tratamento de erros

Pacote de vizinho válido mas não upstream, duplicado, época antiga, mudança de parent durante receção, destino lento, child lease expirado e stream inativa.

## 10. Testes necessários

V-021: com UDP loopback real e composição de produção, para F fragmentos há
exatamente F datagramas no tronco e F em cada uma das duas saídas, uma cópia
por chave OTT1 e bytes inalterados. Origem não autorizada/epoch antiga gera
zero envios/entregas. Para capacidade C, saturar a FIFO partilhada com C itens
intercalados de pelo menos duas streams e inserir mais um mantém profundidade
C, descarta exatamente o mais antigo global (inclusive de outra stream), admite
o novo e atribui o descarte à stream removida. A saída congestionada não
bloqueia outra saída nem controlo TCP, que responde dentro do timeout
configurado. Encerramento termina sockets/workers dentro do orçamento
configurado.

Detalhes gerais em [09](../../09-TESTING-STRATEGY.md). A validação automatizada e o respetivo ambiente/resultados estão no [relatório IMP-020](../../../memory-bank/bolts/012-video/ddd-03-test-report.md). Não foi executada reprodução manual nem revisão independente por Fillmore; o utilizador autorizou explicitamente o fecho local sem alegar esses gates como concluídos.

## 11. Critérios de aceitação

- [x] Envios correspondem apenas ao snapshot ativo.
- [x] Replicação é única por destino em estado estável.
- [x] Counters distinguem descarte, envio e entrega local.
- [x] Transporte UDP de vídeo está composto sem alterar o transporte TCP de controlo.
- [x] Drop-oldest usa a FIFO agregada por sessão e ignora `streamId` na escolha do item removido.
- [x] Validação V-021 executada e evidência ligada no progresso.

## 12. Definition of Done

Todos os critérios acima satisfeitos, dependências verificadas, falhas relevantes resolvidas e [DoD](../../14-DEFINITION-OF-DONE.md) aplicável cumprida. Atualizar este estado, [15](../../15-PROJECT-PROGRESS.md) e [13](../../13-REQUIREMENTS-TRACEABILITY.md), distinguindo requisito parcialmente coberto de concluído. Nenhuma evidência de execução foi produzida por este ficheiro de planeamento.

## 13. Notas para a IA implementadora

Executar esta tarefa numa unidade de trabalho. O ADD/Design e Q-C-51 opção 1
foram aprovados como documentação em 2026-11-28T20:34:05Z. **Gate obrigatório:**
obter autorização explícita separada do utilizador antes de qualquer alteração
Java/teste ou entrada em Implement. Se surgir decisão que afete tarefas
seguintes, registá-la antes de avançar.

Na retoma de sessão, seguir [o guia](../../AI-IMPLEMENTATION-GUIDE.md). Se
houver bloqueio real, registar causa, condição de desbloqueio e próxima ação;
não inventar comportamento para contornar obrigação do enunciado.
