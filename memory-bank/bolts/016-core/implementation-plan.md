---
stage: plan
bolt: "016-core"
implementation: "IMP-028"
status: approved
created: "2026-12-09T13:28:07Z"
approved: "2026-12-09T13:32:29Z"
---
# IMP-028 — Plan de V-027 no cenário complexo

## Objetivo e âmbito

Demonstrar no CORE duas origens em PCs distintos, dois conteúdos identificáveis
por origem, cinco clientes simultâneos, partilha de tráfego num tronco e
recuperação por um ramo alternativo. Medir separadamente o efeito de perder
uma origem. Usar o cenário 3 existente, inspirado na Figura 1 do enunciado.
A escala ensaiada fica limitada a cinco clientes e ao perfil de vídeo registado.
[IMP-028](../../../add.md#imp-028) · [TASK-027](../../../docs/tasks/PHASE-06/TASK-027.md) · [V-027](../../../docs/09-TESTING-STRATEGY.md#v-027--validar-cenário-complexo-com-duas-origens-e-cinco-clientes)

O âmbito técnico de Implement proposto é `experiments/scenario-3/`: perfis
`.properties` por nó e origem, manifesto de execução, auxiliar de ensaio e
oráculos com controlos offline, roteiro humano e resultados por sessão.
Reutilizar os coletores e leitores de PCAP dos cenários 1 e 2 onde os seus
contratos se aplicam. Manter `cenario3.xml` tal como está no Git. Qualquer
necessidade de adaptar o XML, a imagem ou o código Java deve ser apresentada
com a evidência do impedimento antes de editar. [ADR-008](../../../add.md#adr-008) · [ADR-011](../../../add.md#adr-011) · [ADR-024](../../../add.md#adr-024)

## Dependências e artefactos

- `028-video` e `030-core` estão completos. O fecho de 030-core regista a
  confirmação de Luis e a documentação integrada. A TASK-026 continua em
  curso para arquivar a evidência de V-026-B. Os resultados de V-026-B
  ficam fora da prova de V-027.
  [028-video](../028-video/bolt.md) · [Fecho de 030-core](../030-core/closure-walkthrough.md)
- Usar como candidato o JAR normal aprovado nos cenários 1 e 2, SHA-256
  `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`.
  O ficheiro local e as 254 entradas do manifesto de build conferiram por
  SHA-256. Antes do ensaio no CORE, conferir a cópia no volume.
  [JAR e regressão JDK21 arquivada](../../../experiments/construction/029-core/cache-refresh-correction-01/artifact.json)
- Os quatro binários completos locais conferiram com os SHA-256 do manifesto
  de V-024. Preservar os UUID, títulos, origens e 10 FPS de configuração.
  Usar loop para o conteúdo A, que contém 500 frames e precisa de atravessar
  uma janela de 60 s. Conservar nas quatro streams sequência e época nos
  relatórios e registar o modo loop de cada perfil.
  [Manifesto dos quatro conteúdos](../../../experiments/construction/028-video/test-03/fixed-artifact.json)

## Perfil proposto

O XML tem dez PCs com `DefaultRoute`, dez routers com OSPFv2 e cinco switches.
O mapeamento usa os dez PCs e onze JVMs, incluindo BOOT no PC de S1 com
porto próprio. Os endereços abaixo vêm de `eth0` no XML. Os portos são
propostos para o perfil de ensaio. SHA-256 do XML conferido localmente:
`26b1b5c57671ea332b2884ec12f8abeeaf5f50432c2669eb5f99f06cad7fbd15`.
O controlo estático conferiu os 21 endpoints, as 14 arestas e o máximo
de seis vizinhos por nó no grafo proposto.
[XML do cenário 3](../../../CORE/topologies/cenario3.xml)

| Processo | PC CORE (ID) | IPv4 | TCP / UDP | Conteúdos |
| --- | --- | --- | --- | --- |
| BOOT | Servidor (1) | `10.0.0.21` | `5002` / — | — |
| S1 | Servidor (1) | `10.0.0.21` | `5100` / `5101` | A e B |
| S2 | Cliente4 (9) | `10.0.2.20` | `5200` / `5201` | C e D |
| R1 | Cliente2 (8) | `10.0.1.20` | `5300` / `5301` | Tronco comum |
| R2 | Cliente6 (5) | `10.0.3.20` | `5400` / `5401` | Ramo alternativo |
| R3 | Cliente8 (3) | `10.0.4.20` | `5500` / `5501` | Ramo alternativo |
| C1 | Cliente1 (2) | `10.0.0.20` | `5600` / `5601` | Cliente |
| C2 | Cliente3 (7) | `10.0.1.21` | `5700` / `5701` | Cliente |
| C3 | Cliente5 (10) | `10.0.2.21` | `5800` / `5801` | Cliente |
| C4 | Cliente7 (6) | `10.0.3.21` | `5900` / `5901` | Cliente |
| C5 | Cliente9 (4) | `10.0.4.21` | `6000` / `6001` | Cliente |

Arestas overlay simétricas: `S1–R1`, `S2–R1`, `R1–R2`, `R1–R3` e
cada `C1…C5` ligado a R2 e R3. Assim, S1→R1 é o tronco observável para A e B
e cada cliente tem duas alternativas de ramo para a mesma origem. R1
é um ponto único neste perfil. A falha planeada de relay afeta R2 ou R3,
selecionado pela prova de tráfego e sessão de C1. A conectividade IP,
a diversidade de interfaces físicas e os caminhos TCP efetivos serão
observados em sessão real.

## Preflight e execução

1. Verificar os perfis com o loader real e confirmar o grafo simétrico,
   o número de vizinhos, os limites efetivos de streams/filas e os endpoints.
   Preservar as capacidades e os timeouts da aplicação. Preparar controlos
   dos oráculos para duplicado no tronco, cliente sem apresentação, troca de
   época ou origem indevida e evidência ausente.
2. Numa sessão CORE própria, confirmar JDK21 gráfico, X11, volume, espaço
   para PCAP, IP, listeners, MTU e rotas nos dois sentidos para as arestas
   overlay. Registar o percurso OSPF observado e os IDs da sessão CORE e
   dos processos. Conferir os quatro hashes no volume e as opções reais.
3. Após prontidão, confirmar o catálogo com UUID e origem em cada cliente.
   Registar a resposta de cada Play. `requested=false` termina a tentativa
   daquele passo com o contexto, separada de uma ativação aceite que perde
   elegibilidade ou esgota o prazo à espera de autoridade. A admissão exige
   seleção correta, autorização válida e avanço de `presented` numa JVM
   gráfica. No manual, o operador confirma o vídeo em movimento e reconhece
   cada conteúdo. [Manual anterior com TCP/UDP reais](../../../experiments/construction/028-video/test-manual-runs/20261202T222318Z-c1901cef/report.json)

Propõem-se três repetições por condição em sessões novas. Usar 20 s por
prontidão ou admissão, 10 s de estabilização e janelas estáveis de 60 s.
Observar a transição por até 30 s nos casos de falha e a continuidade da
origem sobrevivente por 60 s depois do corte. Orçamento global de 600 s
por repetição, com reserva para cleanup. Estes valores pertencem ao ensaio.

## Casos de V-027

| Caso | Ação e oráculo |
| --- | --- |
| C3.1 — Cinco clientes e quatro conteúdos | Admitir C1/C2 em A, C3 em B, C4 em C e C5 em D. Exigir uma janela comum com autoridade válida, frames completos nos cinco ramos e avanço de `presented` nos cinco clientes. Cruzar UUID, origem observada, época e consumidor. Registar o perfil, CPU, filas, descartes e intervalos de apresentação para caracterizar a carga ensaiada. |
| C3.2 — Partilha no tronco | Medir A em C1 e depois nos cinco clientes, mantendo a procura de C1 e a época da origem. Exigir uma cópia por chave de fragmento na captura de S1→R1 e evidência de replicação nos ramos e de apresentação nos cinco clientes na janela comum. Registar cobertura e lacunas de captura, bytes e datagramas por enlace. A comparação usa as chaves observadas e as janelas estáveis, pois o vídeo tem tamanho de frame variável. |
| C3.3 — Morte de um relay de ramo | Com C3.1 estável, identificar um único parent efetivo de C1 por `neighbors`, autoridade e UDP concordantes. Terminar apenas a JVM desse relay, com PID e instância verificados, preservando a underlay e o relay alternativo. Correlacionar o Down do parent antigo, o novo caminho confirmado e frames completos recebidos da alternativa com novo avanço de `presented`, na mesma stream, origem e intenção, sem novo Play. Registar o efeito em cada um dos outros clientes. |
| C3.4 — Perda de S1 | Em sessão independente com C3.1 estável, terminar só a JVM S1, mantendo BOOT, S2 e os relays. Observar perda de autoridade e indisponibilidade de A/B, incluindo eventual escoamento da fila. Exigir novos frames completos de S2 e apresentação de C/D ao longo da janela, com a mesma origem, época e intenção. Registar as perdas e a maior interrupção dos sobreviventes. A ou B ficam indisponíveis enquanto S1 estiver ausente. |

## Evidência e aceitação

- Carimbar os eventos com relógio monotónico e UTC do coletor e relacionar
  as capturas pelas chaves `(UUID, época, sequência, fragmento)`, direção,
  IP e portos observados. Usar `neighbors`, `routes`, `catalog`, `trace`
  e `video` para contexto. `routes` descreve seleção de catálogo. A prova
  de encaminhamento usa a confirmação e o tráfego observado. O primeiro
  avanço de `presented` dá uma janela de apresentação. A prova de frames
  novos emitidos após a falha usa a cronologia do PCAP.
- Fixar antes de medir as interfaces e filtros por direção, a resolução
  das amostras e a associação ao parent. Usar no máximo uma consulta de cada
  tipo por segundo e por JVM. Preservar falhas, inconclusivos, contadores
  de descarte da captura, comandos e hashes. Relatar separadamente perda
  de datagrama, frame incompleto e frame não apresentado.
- Em cada sessão, registar Stops e fecho das JVMs sobreviventes, PIDs,
  portos e códigos de saída, terminar as capturas e comprovar a remoção
  da sessão própria. No manual, confirmar pessoalmente a topologia, as
  duas origens, os quatro vídeos, a partilha, a alternativa, o isolamento
  e o fecho. A apresentação mantém o funcionamento normal da aplicação.
- V-027 e G-CORE exigem resultados da sessão real. O fecho exige Test
  aprovado, critérios verificados, parecer de Fillmore e integração da
  versão revista. Manter a referência às evidências de regressão JDK21 e
  validar os auxiliares e perfis nas etapas correspondentes.

- [ ] Mínimo de dois servidores com dois vídeos cada demonstrado no CORE.
- [ ] Cinco clientes e rotas alternativas têm evidência.
- [ ] Falhas e isolamento são descritos com limites.
- [ ] Validação V-027 executada e evidência ligada no progresso.

Luis aprovou os quatro casos e as três repetições por condição e autorizou
Implement. Em C3.2 é preciso conservar as lacunas e os duplicados fora
da interseção dos PCAPs. Em C3.4, a apresentação de C e D tem de ser
observada após a paragem de S1. Durante Test, Luis reduziu a série a uma
repetição por condição, mantendo os restantes parâmetros.
[Registo de Test](test-walkthrough.md)
