# Estratégia de testes e experiências futuras

> Arquitetura normativa: [add.md](../add.md). Requisitos consolidados: [specs.md](../specs.md). Este documento mantém detalhe técnico/proveniência e deve ser interpretado pela precedência do ADD; não é uma autoridade arquitetural concorrente.

Este documento define validações a executar durante a construção. **Não há testes da aplicação executados neste planeamento.** Cada V-XXX corresponde à validação principal de TASK-XXX; pode conter vários testes automatizados e verificações manuais. Não confundir existência de teste, execução, sucesso e evidência preservada.

## Camadas e momento

| Camada | Quando | Método |
|---|---|---|
| Validação documental | Planeamento e mudanças de contrato | Ligações, requisitos, DAG, schemas e offsets |
| Build e testes unitários | Desde PHASE-01 | JUnit Jupiter, fixtures independentes, relógio/scheduler falso, sem rede externa |
| Integração local | Desde PHASE-02 | TCP/UDP loopback em portos efémeros, timeouts limitados, teardown que verifica recursos |
| Protocolo e máquinas de estado | PHASE-03/04 | Mensagens repetidas/atrasadas, eventos em ordem variável e caminhos de custo conhecido |
| Streaming | PHASE-05 | Fixtures pequenas de formato confirmado, fragmentação, perda/reordenação e sink headless |
| Funcional GUI | PHASE-05 e CORE | Janela real com conteúdo identificável; registo manual, sem afirmar que headless prova renderização |
| End-to-end CORE | PHASE-06 | Três cenários, falhas, alteração de atraso, concorrência de clientes e captura |
| Aceitação e entrega | PHASE-07 | PDF até 12 páginas, nomes, extração limpa, build, ensaio e confirmação de upload |

Não deixar testes para o fim. Cada tarefa que altera comportamento inclui testes dos invariantes que introduz. Não exigir percentagem de cobertura arbitrária; verificar os requisitos e ramos de erro relevantes. Não escrever testes que apenas repetem o código, como calcular expected bytes com o próprio encoder.

## Casos críticos

- Configuração: propriedades ausentes/desconhecidas/duplicadas, UUID repetido, dois vídeos por origem, simetria do grafo, paths relativos, endpoints e limites.
- TCP: leitura de um byte, várias mensagens concatenadas, frame truncado, cliente lento, dois envios concorrentes e encerramento durante I/O.
- Descoberta: consultas sem estado ao bootstrap, repetição/concorrência, vizinhos offline, sem lease ou renovação e conexão curta após resposta.
- Vizinhança: ordens diferentes de arranque, duplicado, peer não permitido, ligação antiga morre depois da nova e reconexão direta mesmo com bootstrap parado.
- Rotas: primeiro anúncio mais caro que segundo, empate, TTL/path repetido, epoch nova/antiga, candidato expirado e custo com overflow.
- Procura: dois consumidores no mesmo ramo, repetição de ACTIVATE, ACK atrasado após stop, cancelamento antigo, saída do último e lease expirado.
- Adaptação: morte de relay, caminho alternativo inválido, partição, regresso, melhoria ruidosa junto do limiar e nova ativação falhada.
- UDP: fronteiras de tamanho, índices trocados, duplicados, origem/epoch inválida, perda, frame incompleto, saturação e reset da sessão.
- Vídeo: recurso real confirmado, ficheiro truncado, EOF, loop, pacing, quatro conteúdos distintos, cliente lento e JPEG corrompido.
- Segurança: todos os limites de [07](07-API-AND-INTERFACES.md), sem alocações orientadas por comprimento não validado; rejeitar peer fora do grafo e path recebido como media.

## Cenários e oráculos

S1 de quatro nós mede partilha: S→R→C1/C2. S2 de seis nós mede caminhos alternativos: S→R1/R2→R3→C1/C2. S3 valida duas origens, cinco clientes e quatro streams, reutilizando o XML existente. Uma distribuição possível nos dez PCs é duas origens, três relays e cinco clientes, conforme TASK-027; cinco relays eram apenas uma proposta inicial. Configurações detalhadas em TASK-025–027 e mapeamento a endereços reais criado nessas tarefas.

Para uma janela estável e sem perda configurada, agrupar datagramas por (streamId, sessionId, frameSeq, fragmentIndex) em cada ligação lógica. No segmento comum cada chave deve ocorrer uma vez na direção de dados, mesmo com dois ou cinco clientes a jusante. Comparar janela de sequências comuns aos pontos de captura; excluir warm-up, troca de rota e final de captura. Não somar a mesma transmissão observada em interfaces underlay distintas como redundância da overlay.

Para isolamento, parar um consumidor de A e confirmar que outro A e consumidores B/C/D continuam; parar origem S1 torna A/B indisponíveis e preserva C/D. Quatro nomes a apontar ao mesmo ficheiro não demonstram RF-013. Registar hash e inspeção visual; para dois conteúdos com diferenças mínimas, usar evidência de frames distintos, não só hash de container.

## Medições e metas técnicas

Parâmetros iniciais: 10 s warm-up, 60 s medição e três repetições por condição, salvo limitação documentada. Baseline deve ter capacidade por ligação superior à soma dos fluxos e overhead que a atravessam; calcular bitrate real dos ficheiros antes de impor banda no CORE. Perfis sugeridos: atraso adicional de 0/20/80 ms por link selecionado e perda de 0%/1%. Registar unidade aceite pela versão real do CORE e sentido aplicado. Não assumir que soma de RTT equivale ao atraso unidirecional de reprodução.

| Métrica | Recolha e critério |
|---|---|
| Cópias no tronco | Exatamente uma por chave em estado estável e perfil sem perda; critério funcional de RF-011 |
| FPS completos / mostrados | Frames reconstruídos / frames entregues à janela por intervalo; separar descarte de decode e GUI |
| Eficiência | Bytes de vídeo por ligação lógica e número de clientes; tronco não multiplica por N para a mesma stream |
| Tempo de ativação | Pedido local até primeiro frame completo; medido no mesmo cliente |
| Interrupção após falha | Último frame completo antes da falha até primeiro após recuperação; relacionar com evento de falha conhecido |
| Mudança de parent | Quantidade, motivo, custos e instante; ausência de oscilação em cenário estável |
| RTT | Sonda/pong no mesmo nó; EWMA e idade; não confundir com perda de datagramas |
| Recursos | Heap/RSS e CPU por nó, filas máximas, sockets/threads após stop |
| Overhead | Bytes de controlo e sondas separados dos bytes de vídeo |

Metas propostas, a calibrar: ativação local e em CORE sem congestão até 5 s; recuperação com alternativa até 10 s; FPS mostrado pelo menos 90% do configurado no baseline sem perda e com capacidade suficiente; nenhuma troca por custo após convergência em 60 s de condições fixas; oito montagens/stream e filas dentro dos máximos; última poda em até 7 s após desaparecimento do consumidor. Estas são metas de engenharia, não números do enunciado. Se falharem, investigar, ajustar com justificação ou declarar limitação; não transformar falha de um requisito obrigatório em simples tuning.

Perda de datagramas mede-se por chaves esperadas/observadas nos pontos adequados, descontando perda da própria captura. Frames incompletos e frames descartados por atraso são métricas diferentes. Não inferir latência unidirecional a partir de mediaTimeUs; só medir se houver referência comum verificada e erro de sincronização documentado.

## Evidências e execução

Manifesto por RUN-ID: data, commit/hash do JAR, versões Java/CORE, máquina/recursos, topologia, mapa de processos, configurações/hashes, vídeos/hashes, condições de atraso/banda/perda, comandos, seed, cronologia das falhas, dados brutos e resultados. Manter métricas com unidades e origem. Repetições produzem mediana e intervalo; p95 apenas com amostras suficientes e método explícito. Guardar limitações e falhas.

Comandos de teste são propostos em [11](11-SETUP-AND-ENVIRONMENT.md); os nomes concretos das classes de testes são estabelecidos pelas tarefas. Usar portos efémeros nos testes locais e não iniciar Docker para testes unitários. Sem GUI ou sem CORE, assinalar o teste que falta; não o marcar como aprovado.

## Esquema proposto das evidências

metrics.csv usa cabeçalho estável: run_id, sample_time_utc, elapsed_ms, node_id, stream_id, direction, neighbor_id, metric_name, metric_value, unit. direction é ingress, egress, local ou control; neighbor_id vazio apenas para métricas locais. Exemplos de metric_name: video_bytes, video_datagrams, frames_complete, frames_shown, frame_timeout_drop, rtt_ewma_us, queue_max_depth, route_switch_count. Contadores acumulados devem ser convertidos em deltas por intervalo na análise, conservando os valores brutos.

O manifesto liga os ficheiros de configuração e respetivos hashes, captures e logs. Eventos de rota incluem custo anterior/novo e motivo. Um resultado sem dados brutos suficientes para repetir a conclusão é limitação da experiência, não prova positiva.

## Catálogo de validações

A lista seguinte especifica oráculos de aceitação e está ligada a [13](13-REQUIREMENTS-TRACEABILITY.md). Cada estado acompanha apenas evidência efetivamente recolhida; validação parcial não equivale a satisfação.

### V-001 — Validar a base Java e configurar testes

V-001: inspeção do POM efetivo e build limpo com release 21; verificar engine escolhido. Zero testes nesta base não valida funcionalidades; repetir descoberta real em V-003.

Responsável: [TASK-001](tasks/PHASE-01/TASK-001.md). Requisitos: RP-006. Estado: EXECUTADA, com sucesso em 26-10-2026. [Evidência](../experiments/build-baseline.md): POM efetivo, build limpo e engine verificados; zero testes funcionais. Descoberta/execução de testes reais continua pendente para V-003.

### V-002 — Fixar contratos, fixtures e decisões pendentes

V-002: revisão independente dos comprimentos, offsets, exemplos de identidade e tabela de requisitos; evidência de acesso ou falha de recurso, sem execução de streaming.

Responsável: [TASK-002](tasks/PHASE-01/TASK-002.md). Requisitos: RNF-005. Estado: EXECUTADA com sucesso em 26-10-2026. [Evidência](../experiments/task-002-contract-review.md): 45 pares binário/hex, 17 tipos TCP, offsets/limites UDP, recurso docente obtido/hash/perfil confirmados e quatro conteúdos identificados. Não foi executado codec, JUnit ou streaming.

### V-003 — Carregar e validar configurações de nós, grafo e streams

V-003: fixtures válidas/invalidas com diretório temporário, paths fora do cwd, ID de um carácter e quatro streams; Maven reporta testes executados e falha perante um requisito de configuração violado.

Responsável: [TASK-003](tasks/PHASE-01/TASK-003.md). Requisitos: RF-001, RF-004, RF-012, RF-013, RP-001, RP-006. Estado: EXECUTADA com sucesso em 27-10-2026: 65 testes JUnit de configuração, build limpo e controlo negativo sem testes. [Evidência V-003](../experiments/task-003-configuration-validation.md). Não valida transporte/streaming.

### V-004 — Codificar e descodificar mensagens de controlo v1

V-004: golden bytes para HELLO/ANNOUNCE/ACTIVATE/ERROR e descoberta, round-trip dos 16 tipos ativos, leituras parciais, concatenação e rejeições sem alocação não limitada. Código 3 e layout antigo de REGISTER_OK com lease são rejeitados; resposta atual só contém vizinhos configurados, com instanceId zero. Ver [correção do bootstrap](../experiments/bootstrap-discovery-correction.md); a evidência original de 17 tipos abaixo é histórica.

Responsável: [TASK-004](tasks/PHASE-01/TASK-004.md). Requisitos: RNF-005, RP-006. Estado: EXECUTADA com sucesso em 27-10-2026; 66 testes do codec/integração, 131 no build limpo. [Evidência V-004](../experiments/task-004-codec-validation.md). Não inclui conexões TCP reais ou codec UDP.

### V-005 — Estabelecer transporte TCP full-duplex com recursos limitados

V-005: dois endpoints loopback com portas efémeras trocam mensagens simultâneas intactas; parar um gera evento único; reconexão e saturação não deixam threads/sockets abertos.

Responsável: [TASK-005](tasks/PHASE-02/TASK-005.md). Requisitos: RF-003, RNF-004, RP-006. Estado: EXECUTADO — 18 testes TCP e 149 no build completo. [V-005](../experiments/task-005-transport-validation.md).

### V-006 — Fornecer localização inicial dos vizinhos configurados

V-006: consultas repetidas/concorrentes recebem só os vizinhos configurados, incluindo offline, com instanceId zero e sem lease; duas instâncias do mesmo ID recebem a mesma lista; operações não permitidas são rejeitadas sem alterar a configuração; a conexão fecha após a resposta completa e não existe renovação ou estado vivo no bootstrap.

Complemento ADR-015: observar frame de resposta completo seguido de EOF; testar peer lento/erro de escrita e shutdown com confirmação pendente. Futures de escrita terminam em sucesso/erro dentro do prazo, sem bloquear callbacks; ACCEPTED ou fila vazia não contam como prova de escrita. Reexecutar a regressão de transporte afetada pela extensão em TASK-006.

Responsável: [TASK-006](tasks/PHASE-02/TASK-006.md). Requisitos: RF-002, RF-003, RF-004. Estado: EXECUTADO LOCALMENTE E APROVADO EM TEST.
[Relatório](../memory-bank/bolts/002-overlay/ddd-03-test-report.md): clean verify/JDK21/TCP real em 2026-11-04T12:18:10Z, 856 testes (740 configuração +66 codec +31 transporte +19 bootstrap), zero falhas/erros/skips. M01–M18 consolidados; manual Codex em 2026-11-04T12:22:53Z, 34 CHECK_PASS/MANUAL_PASS/saída 0. Relógio/escrita controláveis complementam TCP real. Test aprovado, registado em 2026-11-04T14:05:14Z, incluindo repetição pessoal por Luis em 2026-11-04T13:58:36Z–13:58:38Z, 34 CHECK_PASS/MANUAL_PASS/JAVA_EXIT=0 e mesmo hash do JAR, com log pessoal separado. Revisão final atribuída a Waheed confirmada pelo utilizador, registada em 2026-11-04T14:18:23Z, e versão revista 03345e9e1ab56ec04302676cca6fce32d168223d integrada em main. TASK-006 DONE/bolt complete em 2026-11-04T14:18:23Z; resultados Java preservados, sem nova execução no fecho.

### V-007 — Gerir handshake, unicidade e reconexão de vizinhos

V-007: três nós iniciados em ordens diferentes convergem para o grafo esperado sem duplicados; novo instanceId após reinício não é apagado por callback antigo; vizinho desconhecido é rejeitado; após descoberta, desligar bootstrap e comprovar reconexão direta sem novas consultas.

Responsável: [TASK-007](tasks/PHASE-02/TASK-007.md). Requisitos: RF-002, RF-003, RF-004, RNF-004, RP-006. Estado: EXECUTADO E APROVADO EM TEST; TASK-007 DONE.
[Prova incremental](../memory-bank/bolts/003-overlay/implementation-walkthrough.md):
47 testes de vizinhança, incluindo TCP real em seis ordens, desconhecido, reinício
e reconexão sem bootstrap; regressão `mvn -B -ntp test` com 903 testes/zero falhas.
Clean verify com 903 testes, manual humano Francisco/49 checks e Test aprovados;
revisão final Denji aprovada e integração local 8db7b78 comprovada.
[Fecho](../memory-bank/bolts/003-overlay/closure-walkthrough.md). A prova não substitui GUI/CORE/CLI.

### V-008 — Compor o processo overlay e encerrar de forma previsível

V-008: subprocessos locais iniciam por CLI, mostram vizinhos e terminam; configuração inválida não abre porto; interrupção e erro de um peer não deixam processo preso.

Responsável: [TASK-008](tasks/PHASE-02/TASK-008.md). Requisitos: RF-001, RF-002, RNF-003, RP-008. Estado: EXECUTADO, Test aprovado. [relatório de Test](../memory-bank/bolts/020-overlay/test-walkthrough.md): clean verify com 981 testes e zero falhas/erros/ignorados; manual de Luis e verificação complementar do agente separados.

### V-009 — Preparar evidência do primeiro marco intermédio

V-009: outro elemento consegue repetir a demonstração e identificar consulta inicial, handshake, saída e reconexão nos logs; os nós já descobertos reconectam com bootstrap parado, sem tráfego periódico para ele.

Responsável: [TASK-009](tasks/PHASE-02/TASK-009.md). Requisitos: RNF-005, RC-007. Ensaio técnico executado com sucesso e aceite em Test. Repetição independente dispensada em Q-C-15. [Registo de Test](../memory-bank/bolts/004-overlay/test-walkthrough.md).

### V-010 — Medir RTT e publicar falhas de vizinhança

V-010: relógio falso confirma EWMA, reset após nova instância, perda de três sondas e ausência de falso positivo por um timeout; EOF invalida imediatamente.

Responsável: [TASK-010](tasks/PHASE-03/TASK-010.md). Requisitos: RF-003, RF-008, RF-014, RP-006. Estado: NÃO EXECUTADO.

### V-011 — Modelar candidatos, custos e snapshots por stream

V-011: custos e desempate calculados com fixtures de resultados conhecidos; quatro streams não interferem; alternativa é preservada e snapshot não pode ser alterado por consumidor.

Responsável: [TASK-011](tasks/PHASE-03/TASK-011.md). Requisitos: RF-005, RF-006, RF-014, RP-006. Estado: NÃO EXECUTADO.

### V-012 — Difundir anúncios e construir catálogo e rotas

V-012: grafo em losango e grafo cíclico convergem para custo esperado; segunda chegada melhor é aceite; quatro streams aparecem; retirar uma origem não remove streams da outra; flooding estabiliza.

Responsável: [TASK-012](tasks/PHASE-03/TASK-012.md). Requisitos: RF-005, RF-006, RF-009, RF-012, RF-014, RP-001. Estado: NÃO EXECUTADO.

### V-013 — Diagnosticar percursos pela tabela de rotas

V-013: duas rotas alternativas produzem visited correto; NO_ROUTE e TTL são explícitos; não há ativação nem saída de vídeo após trace.

Responsável: [TASK-013](tasks/PHASE-03/TASK-013.md). Requisitos: RF-010, RP-004, RP-008. Estado: NÃO EXECUTADO.

### V-014 — Ativar árvores com ACK e procura agregada

V-014: dois clientes em tronco comum geram uma subscrição no tronco; ACK atrasado/cancelado não ativa; prefixo incorreto gera PATH_CHANGED; streams independentes mantêm estados separados.

Responsável: [TASK-014](tasks/PHASE-04/TASK-014.md). Requisitos: RF-005, RF-007, RF-011, RP-002, RP-006. Estado: EXECUTADO, Test aprovado; manual humano Francisco24 cumprido. [Relatório atual](../memory-bank/bolts/007-arvores/ddd-03-test-report.md), clean verify1328/0/0/0 e provas suplementares separadas; revisão final Waheed e integração37fa863 comprovadas; [fecho](../memory-bank/bolts/007-arvores/closure-walkthrough.md).

### V-015 — Podar ramos, renovar leases e remover procura abandonada

V-015: sair um de dois consumidores mantém tronco ativo; sair o último remove; relógio falso elimina lease órfão; cancelamento velho não remove ramo novo.

Responsável: [TASK-015](tasks/PHASE-04/TASK-015.md), DONE. Requisitos: RF-002, RF-005, RF-007, RF-009, RF-011, RNF-003, RP-002. Estado: V-015 consolidado e Test aprovado,clean verify1379/0/0/0,19 XML,manual humano Francisco30,revisão final Denji e integração4d18d1d cumpridos. [Fecho](../memory-bank/bolts/023-arvores/closure-walkthrough.md); código/JAR/logs/negativos preservados,sem vídeo/GUI/CORE alegados.

### V-016 — Recuperar árvores após falha de upstream

V-016: cortar upstream num losango leva a caminho alternativo sem ciclo; sem alternativa termina UNAVAILABLE; regresso permite recuperar; streams da outra origem continuam.

Responsável: [TASK-016](tasks/PHASE-04/TASK-016.md). Requisitos: RF-002, RF-006, RF-009, RNF-003. Estado: NÃO EXECUTADO.

### V-017 — Adaptar rota por RTT com histerese e troca confirmada

V-017: séries temporais predeterminadas não oscilam junto do limiar; melhoria sustentada troca; falha troca sem esperar permanência; troca falhada mantém parent antigo válido.

Responsável: [TASK-017](tasks/PHASE-04/TASK-017.md). Requisitos: RF-009, RF-014, RNF-001, RNF-003. Estado: EXECUTADA com sucesso em 2026-11-22T17:47:01Z — clean verify 1459/0/0/0, 21 XML, JAR `dc192971…ab920f`; S01–S18 (34 nos grupos + 6 compat = 40 RouteSwitchTest) PASS; validador independente PASS; revisão confirmada pelo utilizador. [Evidência](../memory-bank/bolts/024-arvores/ddd-03-test-report.md). TASK-017 DONE. Manual/Test e Waheed confirmados pelo utilizador; integração em main ce76726 comprovada. [Reconciliação e regressão atual](../experiments/construction/024-arvores/closure-reconciliation-01/README.md).

### V-018 — Preparar o segundo marco com árvores e adaptação

V-018: reprodução independente da ativação/poda/failover usando logs e snapshots; revisão do material contra os critérios de gestão de fluxos e controlo do PDF.

Responsável: [TASK-018](tasks/PHASE-04/TASK-018.md). Requisitos: RNF-005, RC-007. Estado: EXECUTADA com sucesso em 2026-11-22T17:12:18Z — run `20261122T164428Z-f6n15e` PASS 44/44 (C1 isolamento 14, C2 agregada 12, C3 failover 10, C4 RTT 8), mvn test 1459/0/0/0; validador-bolt independente PASS com reexecução `20261122T165306Z-2hy8eu` (44/44); DONE autorizado pelo utilizador. [Evidência](../memory-bank/bolts/009-arvores/test-walkthrough.md) · [Fecho](../memory-bank/bolts/009-arvores/closure-walkthrough.md).

Reconciliação de fecho: Waheed e integração em main 1ee8db6 confirmados; PHASE-04 DONE após coordenação confirmada pela equipa. [Registo](../experiments/construction/024-arvores/closure-reconciliation-01/README.md).

### V-019 — Definir codec UDP e fragmentação de frames

V-019: fixtures de bytes confirmam offsets 0–64; recombinação manual dos payloads recupera exatamente o frame; nenhum datagrama excede 1200 bytes; inputs inválidos são rejeitados.

Responsável: [TASK-019](tasks/PHASE-05/TASK-019.md). Requisitos: RF-010, RF-015, RNF-001, RP-003, RP-006. Estado: EXECUTADO E ACEITE — 78 casos U01–U08, clean verify JDK 21 `1537/0/0/0`, 22 XML, manual Francisco `24/24`, revisão Denji e integração local. [Fecho](../memory-bank/bolts/010-video/closure-walkthrough.md).

### V-020 — Ler fontes MJPEG e controlar ritmo de publicação

V-020: fixture confirmada com dois frames produz bytes esperados; ficheiro truncado falha de forma localizada; relógio falso confirma pacing/ausência de envio sem procura; quatro conteúdos são identificáveis.

Responsável: [TASK-020](tasks/PHASE-05/TASK-020.md). Requisitos: RF-012, RF-013, RF-015, RNF-001, RP-003. Estado: EXECUTADO E ACEITE — partes A/B/C concluídas; complemento humano do produtor C `6/6`, aprovação explícita Denji e fecho de `TASK-020`/`IMP-023-LOCAL-01`. [Registo final](tasks/PHASE-05/TASK-020.md).

### V-021 — Reencaminhar e replicar datagramas pela árvore ativa

V-021 obrigatório para IMP-020: usar composição de produção com UDP OTT1
loopback real entre origem, relay e dois sinks. Para F fragmentos, observar
exatamente F datagramas no tronco origem→relay e F em cada ramo relay→sink,
uma cópia por `(streamId, sessionId, frameSeq, fragmentIndex)` e bytes
inalterados. Origem não autorizada e epoch retirada/antiga produzem zero
entregas/envios. Com capacidade configurada C, saturar deterministicamente uma
FIFO egress por sessão downstream com C itens intercalados de pelo menos duas
streams e submeter mais um: a profundidade permanece C, exatamente o item
globalmente mais antigo é descartado independentemente de `streamId`, o novo
é admitido e a perda é atribuída à stream do item removido. Verificar que uma
saída congestionada não bloqueia outra saída e que controlo TCP responde
dentro do timeout configurado; streams na mesma fila podem perder pacotes por
drop-oldest cruzado, mas não ficam à espera do envio. Fecho encerra sockets e
workers dentro do orçamento de shutdown.

Responsável: [TASK-021](tasks/PHASE-05/TASK-021.md). Requisitos: RF-007, RF-010, RF-011, RF-015, RNF-001, RNF-002, RP-006. Testes: `StreamForwarderTest`, `UdpTransportTest`, `OttApplicationTest`, `VideoForwardingIntegrationTest` e `RouteTraceTest`. Estado: EXECUTADA e aceite pelo utilizador em 2026-11-28 — em JDK 21, a integração loopback mediu três datagramas no ingresso do relay e em cada sink, bytes/key iguais, duplicado rejeitado, origem não autorizada e epoch antiga sem fan-out; o C+1 mediu drop-oldest cross-stream, progresso de outra saída e resposta TCP dentro de 1 s; Q-C-52 mediu retries/cooldown e descarte de resultado DNS obsoleto. A seleção IMP-020 passou 66/66. A classe `RouteTraceTest` passou 41/41 após substituir a reserva conflitante das portas de dados por observação `strace 5.16` dos syscalls de envio UDP; os três cenários antes falhados passaram. A suíte completa passou 1612/1612, sem falhas, erros ou skips, em JDK 21.0.13.1/Maven 3.6.3; JaCoCo 0.8.12 mediu cobertura de linhas do bundle de 89,69%, superior ao gate >80%. O fecho original de V-021 não incluiu teste manual, revisão independente por Fillmore ou integração em `main`; foi explicitamente autorizado pelo utilizador. A integração e revisão posteriores da versão V-024 estão registadas na [TASK-024](tasks/PHASE-05/TASK-024.md), sem alterar retroativamente esses factos.

Os endpoints dos sinks/origens devem estar resolvidos antes do início do intervalo
contabilizado. Drops durante o warmup DNS são esperados fail-closed e não contam
como prova de origem não autorizada nem satisfazem qualquer contagem V-021.
Registar separadamente o período de warmup e começar a medição apenas depois de
os hosts das rotas visíveis estarem resolvidos.

### V-022 — Reconstituir frames com buffers e prazo limitados

V-022: permutações determinísticas recuperam frame; perda expira; duplicado não aumenta memória nem deadline; flood não supera oito montagens; epoch novo limpa buffers. O teste de JPEG corrompido pertence ao decoder/player em V-023.

Responsável: [TASK-022](tasks/PHASE-05/TASK-022.md). Requisitos: RF-015, RNF-001, RNF-003, RP-003, RP-006. Estado: EXECUTADO E ACEITE — V-022/F01–F20, 40/40; regressão JDK 21 `1652/0/0/0`; manual Luis `7/7`, revisão Waheed e integração local. [Fecho](../memory-bank/bolts/027-video/closure-walkthrough.md).

### V-023 — Apresentar catálogo e vídeo numa janela Swing

V-023: testar presenter e frame sink sem GUI; na bancada gráfica verificar vídeo, seleção e fecho manualmente, registando imagem/roteiro. Ausência de display é erro explicativo, não sucesso GUI.

Responsável: [TASK-023](tasks/PHASE-05/TASK-023.md). Requisitos: RF-015, RP-001, RP-003. Estado: EXECUTADO E ACEITE — testes do presenter e manual gráfico humano concluídos; revisão Fillmore e integração local. [Fecho](../memory-bank/bolts/013-video/closure-walkthrough.md).

### V-024 — Integrar duas origens e quatro streams ponta a ponta

V-024: duas origens anunciam e fornecem quatro vídeos; sinks confirmam stream/session/conteúdo; partilha e isolamento são medidos; GUI reproduz pelo menos uma amostra de cada UUID com evidência.

Responsável: [TASK-024](tasks/PHASE-05/TASK-024.md). Requisitos: RF-007, RF-012, RF-013, RF-015, RP-001, RP-008. Estado: EXECUTADO E ACEITE — I23/G-GUI `9/9`, complemento humano do produtor `6/6`, clean verify JDK 21 `1721/0/0/0` (33 XML), 79 hashes fonte/POM, revisão Waheed e integração local. [Fecho e evidência](tasks/PHASE-05/TASK-024.md).

### V-025 — Preparar CORE e comprovar replicação no cenário de quatro nós

V-025: no estado estável comparar chaves (stream,session,seq,index) por ligação lógica; S→R tem uma cópia, R→C1 e R→C2 uma cada; depois do último stop não há datagramas de vídeo após o prazo de poda.

Responsável: [TASK-025](tasks/PHASE-06/TASK-025.md). Requisitos: RF-011, RNF-004, RC-001, RP-005, RP-008. Estado: NÃO EXECUTADO.

### V-026 — Demonstrar alternativas e adaptação no cenário de seis nós

V-026: três repetições por condição; medir fim do vídeo antes e primeiro frame após falha; snapshots e logs mostram parent alterado; jitter pequeno não gera oscilações; um consumidor sair não interrompe o outro.

Responsável: [TASK-026](tasks/PHASE-06/TASK-026.md). Requisitos: RF-006, RF-009, RF-014, RNF-003, RC-001, RP-005. Estado: NÃO EXECUTADO.

V-026-A inclui o subensaio técnico [V-035/D22 no CORE](../experiments/scenario-2/failures/d22.md) com IMP-036 integrado. Três repetições independentes comprovam aprendizagem após a primeira morte e antes da segunda, reparação em isolamento e retoma do vídeo. A evidência deste subensaio fica separada de A1–A6 e da apresentação.

### V-027 — Validar cenário complexo com duas origens e cinco clientes

V-027: quatro conteúdos identificáveis são recebidos de duas origens; cinco clientes funcionam dentro da capacidade configurada; falhas de uma origem não corrompem a outra; partilha no tronco tem evidência.

Responsável: [TASK-027](tasks/PHASE-06/TASK-027.md). Requisitos: RF-007, RF-012, RF-013, RNF-002, RC-001, RP-005. Estado: NÃO EXECUTADO.

### V-028 — Recolher métricas e avaliar resultados e limites

V-028: auditoria cruzada entre capturas, contadores e eventos de rota; tabela reproduzível de condições/resultados; análise distingue perda de datagrama, frame incompleto e frame não mostrado.

Responsável: [TASK-028](tasks/PHASE-06/TASK-028.md). Requisitos: RF-008, RF-011, RNF-001, RNF-002, RNF-005, RC-001, RP-008. Estado: EXECUTADA E APROVADA (IMP-029/031-core, 2026-12-09): 6/6 oráculos PASS, 8/8 testes offline PASS, 55072 linhas consolidadas. [Evidência](../memory-bank/bolts/031-core/test-walkthrough.md).

### V-029 — Escrever artigo com protocolos e avaliação crítica

V-029: revisão por checklist do enunciado; correspondência de figuras/tabelas com dados; contagem de páginas do PDF até 12; protocolo no artigo corresponde aos bytes e comportamento implementados.

Responsável: [TASK-029](tasks/PHASE-07/TASK-029.md). Requisitos: RNF-005, RC-002, RC-003, RP-007. Estado: NÃO EXECUTADO.

### V-030 — Empacotar código e verificar reprodução da entrega

V-030: arquivo abre sem paths absolutos/escape; extração limpa passa instruções e testes; PDF abre e continua até 12 páginas; nomes e hashes correspondem ao manifesto.

Responsável: [TASK-030](tasks/PHASE-07/TASK-030.md). Requisitos: RC-003, RC-004, RC-005, RP-008. Estado: NÃO EXECUTADO.

### V-031 — Preparar defesa e checklist de submissão humana

V-031: ensaio cronometrado reproduz tópicos de avaliação; revisão dos dois nomes e grupo; confirmação humana documenta upload correto sem exposição de credenciais.

Responsável: [TASK-031](tasks/PHASE-07/TASK-031.md). Requisitos: RNF-005, RC-005, RC-006, RC-007. Estado: NÃO EXECUTADO.


### V-032 — Parametrização operacional

Defaults preservam perfis atuais; overrides válidos chegam ao consumidor.
Chaves desconhecidas/inaplicáveis/duplicadas, NaN/infinito, tipos, intervalos,
overflow e relações inválidas produzem erro agregado antes de sockets.
Responsável: [TASK-032](tasks/PHASE-02/TASK-032.md). Estado: EXECUTADO E APROVADO EM TEST.
[Prova atual D01–D17](../memory-bank/bolts/019-overlay/ddd-03-test-report.md): clean
verify/JDK21 com 824 testes aprovados (740 configuração +66 codec +18 TCP real),
zero falhas/erros/skips; manual do agente com 25 checks e repetição pessoal por
Luis em 2026-11-04T10:15:14Z, 25 CHECK_PASS/MANUAL_PASS e saída Java 0 confirmada.
Test aprovado; revisão final confirmada por Luis, distinto do agente autor, e
versão revista integrada em main. G-REVIEW-032 cumprido; tarefa/bolt fechados em
2026-11-04T10:33:12Z. Resultados acima são da execução preservada, sem nova execução Java.

### V-ADD — Coerência do documento mestre e dos incrementos

Verificar 13 secções, aliases/critérios, ADR com drivers/alternativas/consequências,
matriz REQ/NFR/CON/INT→ADR→componente→IMP→teste, referências e DAG/etapas.
Não é teste da aplicação ou aprovação humana. Comando: python3 scripts/validate-planning.py.

### Provas parciais e limitação UDP

V-020-A/B/C, V-025-A/B, V-026-A/B e V-031-A/B delimitam as partes dos pais no ADD.
O V pai só fecha quando todas as partes e critérios originais estão satisfeitos.
3B: V-026-A separa TCP/processo de UDP-only; controlo saudável não garante recuperação
de vídeo. O resultado negativo fica na avaliação. 4A mantém Maven/JUnit e oráculos
críticos, sem CI/linter/percentagem global obrigatórios.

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

### V-033 — EXTRA-01 A, aprender candidatos

V-033: dois nós vizinhos trocam listas limitadas dos seus vizinhos diretos; C aprende R1 através de R2 ou R3 antes das falhas. Relógio falso comprova retenção após morte do anunciante, TTL local, expiração, informação antiga e caps. A extensão é negociada ou isolada e preserva fixtures, códigos e comportamento v1.

Estado: NÃO EXECUTADO. [Model](../memory-bank/bolts/034-overlay-extra/ddd-01-domain-model.md).

### V-034 — EXTRA-01 B, reparar ligações

V-034: após aprendizagem real, matar sequencialmente os relays nos grafos S–R1–C / S–R2–C e S–R1–R2–C / S–R1–R3–C forma respetivamente S–C e R1–C, com mesmos sobreviventes e bootstrap parado. Testar sessão única, reparação unilateral, callbacks antigos, candidato indisponível, cache vazia ou expirada e shutdown limitado.

Estado: NÃO EXECUTADO. [Bolt](../memory-bank/bolts/035-overlay-extra/bolt.md).
[Model/M01–M18 propostos](../memory-bank/bolts/035-overlay-extra/ddd-01-domain-model.md).
Q-C-20: zero ACTIVE inicia reparação; perder um vizinho mantendo alternativa
não cria aresta nova. Repetição com processos mortos abruptamente é distinta
de close/EOF em nós embutidos. Obrigatório TCP v2/descoberta, gate próprio pendente.
A prova de vídeo por S–C ou S–R1–C segue a integração com routing/streaming.

### V-033 — Design e evidência ainda pendente

[Mapa D01–D12](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md#10-mapa-d01d12--v-033)
define clock/transporte/escrita controlados e isolamento TCP real, sem alterar
os testes base. Prevê aprendizagem recíproca, TTL local, caps, conflitos,
callbacks antigos, EOF após flush e shutdown físico. O manual deste incremento
observa aprendizagem/expiração com bootstrap parado; não cria arestas nem
alega vídeo. V-033/regressão nova/manual NÃO EXECUTADOS nesta etapa documental.

### V-033 — transporte revisto, provas novas pendentes

O [mapa D01–D12 revisto](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md#8-oráculos-d01d12--v-033-revistos)
passa a exigir handshake v2 do contrato único, inputs negativos, fila comum, backpressure,
tickets reais e preservação literal do v1. Resultados OTD1 são históricos,
incluindo as falhas; não provam o novo contrato. Não foram executados testes
Java nesta revisão. Manual no TCP de controlo será preparado depois de aprovação.

### V-033 — margem e rejeição de conteúdo (proposta)

D07a–D07e no [Design](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md#8-oráculos-d01d12--v-033-revistos)
exigem anúncio completo inválido seguido de frame v1 válida na mesma ligação,
cache/watermark/TTL intactos, identidade errada e truncamento terminais, e rejeição
antiga sem efeito na sessão nova. D08a–D08f exigem Q=1 só genérico/bootstrap, Q=2/3/256 com
margem, quota atómica, transição do writer, FIFO e tickets até decisão real.
Todos por executar após aprovação; não mudar testes/fixtures v1 nesta revisão.

### V-033 — extra requerido e configuração antes de I/O

> Histórico: as exceções opcionais/base e eventual falha global foram
> substituídas pelas clarificações posteriores de obrigatoriedade e isolamento.

D01a–d exigem Q=1 nas APIs/perfis base, Q=1 recusado com flag ativo, Q=2/256
válidos e preflight do projeto com todos os overlay true; zero recursos abertos
em configuração inválida e erros agregados. D02a–d/D11 cobrem required=1, seleção
sem bit/v1 incompatível, falhas explícitas e ausência de HELLO v1 de fallback.
Timeout/EOF ambíguo não prova legado; retries ficam v2 com backoff. Eventos
antigos/anónimos não podem falhar a sessão/nó novo. Os subcasos Q=1 degradado
anteriores foram retirados, não executados. D07 de conteúdo e margem D08 mantêm-se.
[Design atual](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md).

### V-033 — migração explícita do contrato opcional

A nova decisão não preserva nós overlay base/disabled, nem mesmo em testes ou
APIs embutidas. [Plano de migração](../memory-bank/bolts/034-overlay-extra/test-contract-migration.md)
identifica métodos/famílias: conservar v1/UDP/fixtures/transporte genérico;
esperar erro Q=1/false no overlay e migrar peers positivos HELLO v1 para v2.
Não excluir os casos, relaxar identidade/FIFO/flush/shutdown ou alterar os bytes
v1 para obter verde. D01/D02/D08/D11 do Design removem a opcionalidade; testes
só serão escritos/executados depois da aprovação. Contagens antigas são históricas.

### V-033 — cenário único e isolamento de inputs negativos

Registo de 2026-11-11T17:22:59Z. Apenas um programa/versão de JAR em todos os nós; descoberta
obrigatória. Matriz de versões antigas/optional não faz parte da operação.
Substituir a expressão anterior novo/legado por negativos de versão, identidade,
endpoint e capacidade, mantendo formatos v1 usados e o plano de migração.
D02b–d verificam rejeição local, estado limitado/retry/backoff existentes e
distinção de ausência temporária. D11a mantém A ACTIVE enquanto B é rejeitado:
zero Up(B)/Down(A), sem FAILED/failure()/FATAL, neighbors/help e aprendizagem
QUERY/SNAPSHOT úteis; TCP/CLI reais e relógio controlado. Depois B pode entrar
apenas pelo mesmo contrato válido. Tudo pendente de implementação/execução.
[Design](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md#8-oráculos-d01d12--v-033-revistos).

### V-033 — migração de todo o controlo para v2

Registo de 2026-11-11T17:47:08Z. Decisão explícita: TCP exclusivamente v2 em bootstrap,
handshake, mensagens normais e descoberta; um contrato/codec, 18 tipos explícitos,
código 3 rejeitado, sem runtime v1/fallback. Arquivo v1 e fixtures v2 independentes
preparados; migração dos testes justificada com garantias preservadas. Bootstrap
continua só inicial, UDP OTT1 inalterado, descoberta obrigatória e isolamento por
peer/CLI saudável mantidos; cache/TTL/proveniência/shutdown conservados.
IMP-034 aprende, IMP-035 repara depois. Design/ADR-034/âmbito para aprovação;
Implement suspenso, sem execução Java, commits, push ou outro IMP.

## IMP-035 — Design de V-034 proposto

Registo de 2026-11-11T22:41:27Z. [D01–D24](../memory-bank/bolts/035-overlay-extra/ddd-02-technical-design.md)
mapeiam M01–M18: permissões anteriores às falhas, intenção unilateral/promoção/
retorno, concorrência, limites, cache/TTL/D07e, FIFO/terminated, CLI e SIGKILL.
Proposta de24 fixtures novas/sete migradas, total alvo90; nenhuma criada ou
executada nesta etapa. V-ADD atual continua a validar as66 integradas.
V-034/Maven/manual não executados; Model aprovado não satisfaz G-EXTRA-ADR/
âmbito/contratos da futuraADR-035. Parar em Design para revisão.

## IMP-035 — revisão simplificada dos oráculos de V-034

Registo de 2026-11-11T23:17:55Z. A primeira proposta D01–D24/permissões/retorno não foi
aprovada. [Design revisto/D01–D20](../memory-bank/bolts/035-overlay-extra/ddd-02-technical-design.md)
prova reparação direta20/6 em ambos os sentidos de IDs, eleição de saídas
concorrentes antes deACTIVE, preservação deACTIVE e callbacks do perdedor.
Quatro fixtures de máscara migradas/12 novas, alvo78; snapshots e16UDP intactos.
Admissão cooperativa não comprova aprendizagem remotamente; testar essa política
sem alegar autenticação. Oráculos/V-034/Java pendentes; V-ADD atual valida66.

## IMP-035 — handoff da revisão ADR

Registo de 2026-11-11T23:28:20Z. Design/D01–D20/M01–M18 e âmbito21 aprovados;
[revisão ADR](../memory-bank/bolts/035-overlay-extra/adr-review.md) exige correlacionar
ERROR5/20, preservar barreira de dials/UNCLASSIFIED, PairSlot/ACTIVE e timers/
reservas. Alvo78 fixtures (quatro máscaras migradas,12 novas); atuais66 intactas.
Formalizar ADR-035 Proposta não executa Java/V-034/regressão/manual. Manual
humano com mortes reais, revisão final e integração continuam exigidos.

## IMP-035 — fronteira das provas de Implement

Os [D01–D20](../memory-bank/bolts/035-overlay-extra/implementation-walkthrough.md)
são mapeados para testes incrementais e pendências explícitas. Fecho de nós
embutidos com TCP real não substitui SIGKILL de processos sobreviventes reais.
V-034 completo/regressão/manual humano pertencem a Test, ainda não iniciado.
