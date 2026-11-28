---
unit: "005-video"
bolt: "012-video"
stage: model
status: approved
created: "2026-11-28T20:06:06Z"
updated: "2026-11-28T20:34:05Z"
scope_approved_at: "2026-11-28T20:34:05Z"
approved_at: "2026-11-28T20:12:16Z"
---
# IMP-020 — Model: encaminhar datagramas pela árvore ativa

✅ Model aprovado pelo utilizador em 2026-11-28T20:12:16Z; autorizado avançar
somente para Design. O âmbito atualizado e esta documentação foram aprovados
em 2026-11-28T20:34:05Z; Q-C-51 opção 1 foi decidida. A aprovação é
documental, não inicia nem autoriza Implement/Test. É necessária autorização
explícita separada para Implement. As ADR-002, ADR-006, ADR-016,
ADR-017, ADR-021, ADR-022 e ADR-024 foram confirmadas para este incremento;
aplicam-se como decisões existentes, sem criar nem substituir ADR. Este
documento modela o domínio aprovado; não aprova Implement, Test ou alteração
de código.

## 1. Contexto, fontes e fronteira

Fonte normativa: [ADD/IMP-020](../../../add.md#imp-020), com os requisitos
INT-001, INT-002, NFR-001/002, REQ-007/010/011/015/021 e a
[história 003](../../intents/001-ott-streaming/units/005-video/stories/003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa.md).
Detalhe consultado: [modelo de dados](../../../docs/06-DATA-MODEL.md),
[contrato UDP e interfaces](../../../docs/07-API-AND-INTERFACES.md),
[TASK-021](../../../docs/tasks/PHASE-05/TASK-021.md) e o
[brief da unidade](../../intents/001-ott-streaming/units/005-video/unit-brief.md).
As dependências 009-arvores e 010-video estão completas; a unidade concluiu
Inception.

O contexto deste IMP é o encaminhamento de datagramas OTT1 já formados, dentro
de uma árvore confirmada por stream. O relay valida a origem e a autorização
operacional, entrega localmente quando aplicável e replica os mesmos bytes para
os downstreams autorizados. Não descodifica JPEG, não remonta frames e não
altera cabeçalho, payload, sequência, epoch ou timestamp.

O âmbito autorizado para formalização documental passa a incluir o caminho de
dados UDP OTT1 e a composição mínima para V-021, mantendo controlo TCP e sem
alterar `Transport.java`:

- Produção:
  - `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java`
  - `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java` (novo)
  - `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java`
- Testes:
  - `Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamForwarderTest.java`
  - `Projeto/src/test/java/pt/uminho/esr/ott/transport/UdpTransportTest.java` (novo)
  - `Projeto/src/test/java/pt/uminho/esr/ott/app/OttApplicationTest.java`
  - `Projeto/src/test/java/pt/uminho/esr/ott/integration/VideoForwardingIntegrationTest.java` (novo)

As responsabilidades de cada caminho e os gates estão no ADD/IMP-020 e no
Design revisto. O utilizador aprovou esta ampliação como documentação; nenhuma
alteração Java/teste ou Implement está autorizada sem uma autorização
explícita separada. TASK-021 fornece detalhe legado, alinhado com este âmbito.

Na elaboração inicial da etapa Model (2026-11-28T20:06Z) foram consultados
documentos e artefactos de planeamento, sem ler/analisar código-fonte ou testes
e sem executar Java, Maven ou V-021. A inspeção posterior de APIs está
documentada separadamente em `adr-review.md`; nenhuma fonte/teste foi alterado
e nenhuma validação foi executada.

## 2. Linguagem ubíqua

| Termo | Significado |
|---|---|
| StreamKey | Identidade do fluxo por `streamId`; títulos não são chaves |
| Epoch da origem | `sessionId` do datagrama, correspondente ao `serverEpoch` corrente |
| Sessão de vizinho | Ligação corrente confirmada com identidade e endpoint associados |
| Snapshot de encaminhamento | Vista imutável do upstream autorizado e dos downstreams confirmados, válida para um fluxo |
| Datagram OTT1 | Um pacote UDP de aplicação com cabeçalho fixo e payload opaco |
| Destino | Um vizinho downstream confirmado; não representa cada consumidor final |
| Injeção local | Entrada explícita de datagramas pelo servidor de origem, sem simular uma origem UDP externa |
| Janela de deduplicação | Estado limitado, por stream/epoch, para rejeitar datagramas repetidos ou demasiado antigos |
| Fila egress | Reserva limitada de datagramas destinada a uma saída lógica |
| Entrega local | Disponibilização do datagrama ao consumidor local autorizado; não é envio UDP nem ACK remoto |
| Contador | Medida local acumulada; não prova receção remota ou entrega pela rede |

## 3. Entidades e objetos de valor

| Conceito | Identidade/conteúdo | Invariantes de domínio |
|---|---|---|
| Árvore de forwarding por stream | `StreamKey`, epoch corrente, snapshot de autorização e consumidores locais | Isolada de outras streams e épocas; estado de forwarding não é inferido de um candidato de rota |
| Snapshot ativo | Upstream confirmado, endpoint associado, epoch e conjunto de downstreams confirmados com validade | Imutável para os consumidores de dados; estado INACTIVE/UNAVAILABLE ou snapshot de seleção não autoriza tráfego |
| Sessão de vizinho | `nodeId`, `instanceId`, `connectionId` e endpoint confirmado | Endpoint recebido tem de corresponder à sessão do upstream; sessão substituída não herda autorização antiga |
| Datagram | `streamId`, `sessionId`, `frameSeq`, `fragmentIndex` e bytes originais | Fragmentos OTT1 permanecem opacos e inalterados; metadados têm de ser válidos antes de entrega ou replicação |
| Chave de deduplicação | `streamId`, `sessionId`/epoch, `frameSeq`, `fragmentIndex` | Não usa apenas epoch; repetição não provoca segunda entrega ou segunda replicação |
| Saída lógica | Vizinho downstream confirmado e a respetiva fila limitada | Uma saída por vizinho ativo, sem duplicação por consumidor final; saturação é localizada |
| Consumidor local | Interesse local autorizado para a `StreamKey` | Recebe apenas tráfego da stream/epoch autorizada; a entrega local não cria um ramo ou envio UDP |
| Contadores de forwarding | Descartes por razão, envios e entregas locais, com âmbito local por fluxo/direção | Distinguem os três resultados; são observabilidade, não ACK nem prova de entrega remota |

Os campos acima são conceitos do Model, não classes, assinaturas ou APIs Java
aprovadas. O formato OTT1 continua a ser o contrato existente: versão 1,
cabeçalho de 64 bytes, datagramas de aplicação até 1200 bytes e payload até
1136 bytes. O relay não faz reassemblagem nem validação de imagem.

## 4. Agregado e propriedade do estado

A árvore de forwarding por stream é o limite de consistência conceptual. O
owner serial existente (ADR-017) é autoridade para o estado de rota/árvore e
publica snapshots imutáveis para o caminho UDP. O encaminhador de dados consome
esse snapshot e mantém apenas estado volátil e limitado que lhe cabe, como
deduplicação, filas e contadores; não se torna proprietário concorrente de
rotas, subscrições ou sessões.

Autorização e deduplicação são isoladas por stream/epoch; contadores têm de
continuar atribuíveis ao fluxo. Filas egress são limitadas por saída conforme a
configuração existente e podem servir tráfego de mais de uma stream, mas a
saturação de uma saída não pode bloquear outras saídas, streams ou controlo.
Uma nova epoch da fonte invalida a autorização e o estado de deduplicação
associados à epoch retirada, sem afetar fluxos de outras origens. O estado é
volátil e reconstruído na execução; não há repositório, persistência ou cache
global introduzidos por este incremento.

## 5. Invariantes de admissão, entrega e replicação

1. **Admissão de entrada:** só aceitar para processamento um datagrama cuja
   origem UDP coincida com o endpoint do upstream confirmado e cuja
   `StreamKey` e epoch correspondam ao snapshot ativo corrente. Endpoint válido
   isoladamente, stream conhecida ou mensagem UDP não criam autorização.
2. **Injeção da origem:** a fonte local usa um percurso explícito equivalente
   de validação/encaminhamento. Não inventa endpoint UDP externo nem contorna
   validação de stream, epoch, formato e limites.
3. **Snapshot:** usar somente autorização ativa e downstreams confirmados,
   válidos e pertencentes à stream. Um snapshot de seleção/INACTIVE,
   UNAVAILABLE, downstream pendente, lease expirado ou sessão antiga não é
   elegível para encaminhamento.
4. **Deduplicação:** a identidade inclui sempre stream, epoch/sessão, frame e
   fragmento. Uma repetição não é entregue localmente de novo nem replicada de
   novo. O estado é limitado; a janela normativa de receção é de 512 frames,
   e frames fora dela não se tornam válidos por chegarem atrasados.
5. **Fan-out:** no estado estável, cada datagrama válido é enviado no máximo
   uma vez a cada vizinho downstream ativo. A lista de destinos não é expandida
   por cliente final, e não inclui o próprio nó nem o upstream.
6. **Opacidade:** encaminhar preserva os bytes do datagrama, incluindo
   cabeçalho e payload. Não alterar sequência, stream, epoch, `mediaTimeUs` ou
   fragmentos; não descodificar JPEG ou remontar frames.
7. **Entrega local:** separar entrega a consumidor local de replicação para
   vizinhos. Um registo de entrega local não é contado como envio UDP.
8. **Progresso:** saturação, erro ou remoção de uma saída não bloqueia o
   controlo ou outra saída. Uma fila partilhada pode descartar um datagrama de
   outra stream por decisão Q-C-51 opção 1; perda cruzada é aceite, não espera.
   Não usar filas ilimitadas.
9. **Observabilidade:** contadores diferenciam descarte, envio e entrega local.
   Contadores não afirmam ACK, receção remota, qualidade visual, nem
   transmissões overlay distintas medidas apenas por captura underlay.
10. **Recursos:** filas e deduplicação são limitadas e por âmbito apropriado;
    dados UDP não prolongam leases, ativam rotas ou disparam recuperação
    automática por falha exclusiva UDP.

Q-C-51 opção 1 fixa a aplicação do detalhe TASK-021: FIFO agregada por sessão
downstream, capacidade total `video.egress.capacity` (1..256), drop-oldest
global por ordem de admissão, qualquer `streamId`, atribuído à stream do item
removido. Não há multiplicação por stream, configuração/wire novo ou garantia
de isolamento de perda entre streams da mesma saída.

## 6. Eventos e serviços de domínio

Resultados conceptuais observáveis localmente:

- **DatagramAdmitido** — formato, sessão/upstream, stream e epoch aceites.
- **DatagramDescartado** — motivo local, por exemplo formato/origem não
  autorizada, epoch antiga, duplicado, fora da janela ou fila cheia.
- **DatagramEnviado** — tentativa/resultado local de egress, sem implicar
  entrega ao vizinho.
- **DatagramEntregueLocalmente** — disponibilizado ao consumidor local
  autorizado.
- **SnapshotSubstituído** — mudança de autorização publicada pelo owner; não
  corresponde a uma nova rota criada pelo encaminhador.

São resultados e dimensões de contadores, não um event bus, novos logs por
pacote ou mensagens wire. Serviços conceptuais: validar a admissão; deduplicar;
consultar um único snapshot para selecionar destinos; entregar localmente;
replicar bytes para saídas isoladas; atualizar contadores locais.

## 7. Repositórios e fronteira de infraestrutura

Não é necessário repositório persistente. O domínio depende conceptualmente de
um snapshot imutável do owner e de portas locais de entrada/entrega/egress; as
assinaturas e a sua compatibilidade serão matéria de Design e, se necessário,
conferência posterior, não decisões deste artefacto.

Não introduzir outro owner serial, executor de rotas, bus global, protocolo,
dependência runtime ou mecanismo de failover. Não alterar formato UDP, TCP,
catálogo, leases, política de routing, montagem de frames, GUI ou CLI.

## 8. Cobertura dos critérios e oráculos planeados

O Model representa os três critérios funcionais da história; nenhuma validação
foi executada nesta etapa.

| Critério/oráculo | Resultado de domínio esperado | Estado |
|---|---|---|
| Apenas snapshot ativo | Rejeitar upstream não confirmado, stream/epoch incompatível e snapshot inativo/obsoleto | Planeado; V-021 por executar |
| Replicação única por destino | Uma cópia por fragmento no tronco e uma por downstream ativo; deduplicar origem autorizada/duplicados | Planeado; V-021 por executar |
| Counters distintos | Descarte, envio e entrega local observáveis separadamente, sem inferir receção remota | Planeado; V-021 por executar |
| Saturação/progresso | FIFO C+1 mantém C, remove o item mais antigo global mesmo entre streams e admite o novo; outra saída e controlo progridem | Planeado; V-021 por executar |

O cenário V-021 fonte → relay → dois sinks usa UDP real na composição: para F
fragmentos exige F datagramas no tronco e F em cada sink, uma cópia por chave
e bytes inalterados; origem não autorizada/epoch velha geram zero entrega/envio.
A prova de saturação distingue drop global e progresso de outra saída/controlo
de entrega remota. Não se afirma resultado de teste, desempenho medido ou
integração.

## 9. Limites deste checkpoint

O Model original foi aprovado em 2026-11-28T20:12:16Z; documentação do âmbito
atualizado/Q-C-51 e Design revisto foram aprovados em 2026-11-28T20:34:05Z.
O bolt permanece `current_stage=adr`. Implement não foi iniciado e requer
autorização explícita separada; Test e V-021 também não começaram. Não houve
alteração de código/testes, build ou execução de validação.
