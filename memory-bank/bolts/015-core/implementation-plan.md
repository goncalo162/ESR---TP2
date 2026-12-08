---
stage: plan
bolt: "015-core"
implementation: "IMP-026"
status: approved
created: "2026-12-08T00:37:14Z"
---
# IMP-026 — Plan de V-026-A / TASK-026 parte A

## Objetivo e âmbito

Validar no cenário de seis nós a recuperação de vídeo após morte de uma JVM relay e quebra TCP, a indisponibilidade em partição e a limitação de uma falha apenas UDP. Distinguir a reconvergência IP da recuperação aplicacional. As falhas planeadas pertencem aos ensaios técnicos. A apresentação mantém o arranque normal no CORE e os terminais mostram os eventos que ocorrerem. A adaptação de rota por alteração sustentada de RTT, o ruído junto do limiar e as medições de V-026-B pertencem ao 030-core. [IMP-026 e IMP-027](../../../add.md#imp-026) · [TASK-026](../../../docs/tasks/PHASE-06/TASK-026.md) · [ADR-025](../../../add.md#adr-025)

A base observada é `bb4bf3a4` em `Denji`, presente nas referências locais de `origin/main` e `origin/Denji`. Fecharam 028-video, 029-core e TASK-025. A correção da cache UDP e o JAR normal aprovado em V-025-B são a base proposta para V-026-A. Os negativos históricos de 601 e W2/W3 continuam sem causa confirmada. [Fecho do cenário 1](../029-core/closure-walkthrough.md) · [Contrato de execução](../../standards/execution-contract.md)

## Entregáveis propostos para Implement

- `experiments/scenario-2/config/` com os perfis BOOT, S, R1, R2, R3, C1 e C2, o grafo simétrico, as streams aprovadas e o manifesto de configuração.
- `experiments/scenario-2/failures/` com protocolo de recolha, auxiliar de ensaio e controlos offline dos oráculos, roteiro manual, resultados e hashes em diretórios novos por ensaio. Reutilizar os oráculos do cenário 1 quando correspondem ao fenómeno, incluindo a associação de PCAP às ligações, a contagem de chaves e o cleanup dos processos próprios.
- Documentos de acompanhamento de `015-core` e evidência em `experiments/construction/015-core/`. A produção Java, os testes Java, o POM, os XML, a imagem e a configuração global do Docker ficam fora dos caminhos de implementação. Qualquer necessidade fora dos caminhos do ADD será apresentada antes de editar.

## Mapeamento de configuração proposto

Reutilizar `cenario2.xml` com um servidor, três relays e dois clientes. Há seis namespaces CORE e sete JVMs, pois BOOT e S partilham o Servidor. As arestas overlay propostas são `S–R1`, `R1–R2`, `R1–R3`, `R2–C1`, `R2–C2`, `R3–C1` e `R3–C2`. R1 é o ponto comum. O router IP continua a funcionar quando a JVM relay do seu namespace termina. O preflight em sessão real terá de provar os caminhos nos dois sentidos. [Topologia existente](../../../CORE/topologies/cenario2.xml) · [ADR-011](../../../add.md#adr-011)

| Processo | Namespace CORE | Endereço publicitado | TCP / UDP propostos |
| --- | --- | --- | --- |
| BOOT | Servidor, 1 | `10.0.0.20` | `5002` / sem UDP |
| S | Servidor, 1 | `10.0.0.20` | `5100` / `5101` |
| R1 | Router1, 2 | `10.0.0.1` | `5300` / `5301` |
| R2 | Router2, 5 | `10.0.4.1` | `5200` / `5201` |
| R3 | Router3, 6 | `10.0.5.1` | `5600` / `5601` |
| C1 | Cliente1, 4 | `10.0.4.20` | `5400` / `5401` |
| C2 | Cliente2, 3 | `10.0.5.20` | `5500` / `5501` |

Os endereços de R2 e R3 pertencem às interfaces de acesso aos clientes e mantêm-se quando se corta o respetivo enlace a Router1. Na underlay, Router2 e Router3 também estão ligados entre si. O ensaio de enlace deve provar por `ip route get` que a alteração é efetiva e identificar se o tráfego passa a usar essa ligação. A disponibilidade estática dos endereços no XML não prova convergência OSPF nem que a sessão TCP sobrevive.

## Ambiente e prova de arranque

O contentor CORE existente foi observado parado. O volume anterior, incluindo o JDK gráfico, foi removido por pedido de Luis. Antes da execução, preparar uma pasta nova no volume e verificar a compatibilidade das bibliotecas X11 e do JDK 21 gráfico com a imagem real. Usar material existente por hash quando disponível. Qualquer instalação, mudança de imagem ou obtenção de um runtime novo será apresentada com a necessidade concreta. V-026-A exige CORE real e a confirmação manual aplicável com janela gráfica. A verificação local de configuração é só preflight.

Fixar o JAR `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`, o XML `50bac29ed971afbf823cfc82ca7ed484f20ee73704705b7d8f7ed808856feaf8` e os binários completos A/B com os hashes aprovados. Medir a stream A a 10 FPS, com loop, no mesmo UUID já usado no cenário 1. B fica no perfil de S. Conferir namespace PID/rede/tempo, listeners, IP de origem efetivo, interfaces, filtros de cada captura, MTU, opções de enlace, relógio e PIDs. A admissão exige os dois percursos overlay válidos e frames apresentados. Identificar o parent efetivo de C1 antes de escolher o ramo a afetar. [Artefacto fixado](../../../experiments/construction/029-core/cache-refresh-correction-01/artifact.json) · [Manifesto dos media e perfis herdados](../../../experiments/scenario-1/config/manifest.json) · [Verificação estática do Plan](../../../experiments/construction/015-core/plan-01/preflight-static.json)

## V-026-A — condições e oráculos propostos

Executar três repetições independentes de cada condição, com sessão, instâncias e capturas novas. O baseline em cada repetição usa warm-up de 10 s e medição de 60 s após admissão. Guardar a janela e as condições antes de aplicar a falha. A janela proposta de 30 s após uma falha limita a observação de convergência ou indisponibilidade. Reportar também a meta inicial de recuperação TCP de 10 s do ADD e o valor observado. UDP-only tem uma janela fixa de 60 s com o bloqueio ativo. Após a reposição da condição, observar o resultado numa janela limitada de 30 s. Propõem-se ainda 20 s de prontidão por JVM e de admissão por cliente e 600 s de prazo global por repetição, incluindo cleanup. Guardar negativos e tentativas incompletas com o ponto onde pararam. [V-026](../../../docs/09-TESTING-STRATEGY.md#v-026--demonstrar-alternativas-e-adaptação-no-cenário-de-seis-nós)

| Condição | Evento e oráculo |
| --- | --- |
| A1 — morte e regresso do relay | Terminar apenas a JVM do parent efetivo de C1, por PID e identidade de arranque verificados. Provar que o caminho IP e a JVM alternativa continuam disponíveis. Observar o Down da sessão antiga, a confirmação pelo outro ramo e a retoma de C1 sem novo Play, com a mesma stream, origem, época e consumidor. Registar o efeito em C2 conforme o seu parent inicial. Após a recuperação, reiniciar o relay e provar a nova sessão, observando o comportamento do caminho confirmado. |
| A2 — quebra TCP da aresta ativa | Interromper a sessão TCP C1↔parent e manter a tentativa de reconexão dessa aresta interrompida durante a janela, incluindo as duas direções de estabelecimento. Confirmar o evento no namespace e na ligação próprios, preservar os outros peers e o UDP da experiência. Exigir rota alternativa e retoma com a mesma identidade do pedido. Após reposição, verificar o restabelecimento da ligação sem exigir retorno ao parent anterior. |
| A3 — partição de C1 | Isolar C1 de todos os endpoints OTT da experiência, incluindo BOOT, para impedir a formação de caminho por candidatos em cache. Verificar que C2 e S continuam saudáveis. Observar a perda da autorização, `VIDEO phase=UNAVAILABLE` e ausência de avanço de apresentação após escoar a fila. Repor o acesso e registar o resultado e o tempo, acompanhando a intenção original. |
| A4 — só vídeo UDP | Bloquear exclusivamente os datagramas de vídeo do parent confirmado para o porto de dados de C1. Correlacionar o contador da regra com as capturas e os frames de C1. Manter observáveis as sondas TCP, o mesmo `connectionId` e as métricas frescas, além de C2 continuar a apresentar. Medir perda, apresentação e parent durante os 60 s. A ausência de recuperação automática é a limitação aprovada pela ADR-025. A reposição da passagem UDP é registada separadamente. |
| A5 — enlace físico e recuperação IP | Suspender na sessão própria o enlace Router1–Router2 ou Router1–Router3 correspondente ao ramo observado. Confirmar a mudança nas rotas IP nos dois sentidos e a continuidade ou mudança das sessões e da árvore overlay. Classificar retomada com mesma sessão como evidência de underlay quando a cronologia o comprovar. Se também houver um Down e nova confirmação, guardar as duas transições e os intervalos, ou declarar a atribuição inconclusiva. Repor o enlace e verificar a reconvergência. |
| A6 — controlo de Stop parcial | Com a mesma stream estabelecida em dois clientes, parar C1 e verificar que C2 continua a apresentar. Registar relatório separado dos ensaios de falha. |

Em A2/A3/A4, usar a ferramenta de filtragem já disponível no namespace, com regras específicas dos endpoints, direção, protocolo e sessão em teste. Conferir a ligação TCP vigente e os listeners reais, incluindo a porta efémera quando aplicável. Registar contadores/regra, preservar portas de controlo no UDP-only e remover apenas as regras criadas pela execução. Se o mecanismo disponível não der a separação ou a prova exigida, preservar o diagnóstico e apresentar qualquer alteração de âmbito. Em A5, controlar apenas o enlace da sessão própria. Evitar empilhar uma reinicialização de aplicação com uma falha física.

## Cronologia, evidência e aceitação

- Correlacionar UTC e monotónico para os PCAPs e o coletor. Marcar o último frame completo observado no PCAP antes da falha, o instante ou intervalo de aplicação efetiva, a perda da Session, a confirmação do novo caminho, o primeiro frame completo após a falha e o primeiro avanço de `presented` com autoridade válida. Amostrar os snapshots alvo com cadência máxima de uma consulta do mesmo tipo por segundo durante a transição. Reportar a interrupção de receção medida nos PCAPs e a interrupção de apresentação com a precisão das amostras.
- Usar `neighbors` para `Session` e identidade da ligação, `routes` e `trace` para a seleção/caminho de diagnóstico e `metrics` para RTT, custo e idade da amostra. Confirmar encaminhamento efetivo por `video` (`authorityValid`, `phase`, stream, época, consumidor, revisão e frames), capturas OTT1 e saída do relay. A contagem por chave `(stream, época, sequência, fragmento)` distingue perda de datagrama, frame incompleto e frame não apresentado. A seleção em `routes` é um snapshot e requer essa confirmação independente.
- Guardar manifesto, parâmetros, janelas, eventos, logs, capturas, contadores, análise, falhas e hashes. Antes de aprovar Test, executar a regressão em JDK21, V-026-A em CORE real e o manual humano aplicável. Verificar os processos, códigos de saída, portas, regras e enlace original. Remover apenas a sessão do ensaio com prova externa. O fecho de IMP-026 exige G-CORE, revisão de Waheed e integração. TASK-026 só fecha após também V-026-B/IMP-027.

- [ ] Morte de processo e quebra TCP recuperam por alternativa até à mesma origem, quando existe; partição fica UNAVAILABLE.
- [ ] Bloqueio apenas UDP com sondas TCP saudáveis é registado como limitação, sem exigir recuperação ou troca de parent.
- [ ] Ensaios têm deadline e cronologia; recuperação IP é distinguida da recuperação aplicacional.

## Extensão aprovada — V-035/D22 no CORE

Luis aprovou a extensão técnica de V-035 descrita no bolt, com perfil isolado `S–R2–C1 / S–R3–C1`, R1 apenas no trânsito IP e C2 fora desse perfil. A extensão acrescenta a dependência formal da versão integrada de IMP-036 e perfis/evidências próprios nos dois diretórios do cenário 2. A composição normal da aplicação já encaminha os eventos de vizinhança para o log. Se `DiscoveryAccepted` ou `RepairStarted` não derem a prova completa, parar a variante e apresentar qualquer instrumentação necessária.

Com bootstrap parado, matar o primeiro relay e só permitir a segunda morte após comprovar, em S e C1, os candidatos novos correlacionados com a perda, a consulta e a sessão sobrevivente. A janela para essa barreira é de 12 s. A segunda morte ocorre dentro do TTL original de 60 s e a variante verifica reparação direta e retoma do vídeo sem novo Play, com a mesma intenção, numa janela de 30 s. Guardar o instante e a precisão de cada observação e conservar as três repetições em Test. A extensão é separada da apresentação e dos casos A1–A6.
[Subensaio aprovado](bolt.md#subensaio-v-035d22-no-core) · [V-035 aprovado](../036-overlay/ddd-03-test-report.md)

O Plan e Implement de A1–A6 estão aprovados. Implement da extensão aguarda revisão antes de Test. V-026-A consolidado, o manual e G-CORE aguardam execução em sessão real.
