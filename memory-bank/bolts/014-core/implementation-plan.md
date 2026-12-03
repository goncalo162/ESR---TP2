---
stage: plan
bolt: 014-core
created: "2026-12-03T16:40:43Z"
status: accepted
accepted: "2026-12-03T16:51:44Z"
---
# Plan do 014-core — preparar o CORE e a apresentação

O IMP-024 prepara o cenário 1 numa sessão CORE real. A apresentação acompanha o
arranque normal da aplicação, com o mapa visível, terminais dos relays abertos e
a janela de vídeo do cliente à vista. O cenário 1 continua a ser o preflight de
V-025-A. A prova de partilha pertence ao 029-core.
[Âmbito IMP-024](../../../add.md#imp-024) · [TASK-025](../../../docs/tasks/PHASE-06/TASK-025.md)

## Entregáveis e dependências

1. `experiments/scenario-1/environment.md` com preflight, mapa físico e lógico,
   arranque, disposição das janelas, filtro de apresentação e fecho.
2. `experiments/scenario-1/config/` com perfis de BOOT, S, R, C1 e C2 e manifestos
   dos IPs e portos confirmados em sessão real. O launcher CORE e o XML oficial
   são reutilizados. [Cenário 1](../../../CORE/topologies/cenario1.xml)
3. Fixar JDK21, o JAR da aplicação normal, media, perfis, XML e identidade da
   sessão. Usar uma versão de `main` com a composição validada. O JAR de Test do
   IMP-036 é a referência inicial
   pelo SHA-256 `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`.
   [IMP-023 concluído](../028-video/bolt.md) · [JAR e fontes de referência](../../../experiments/construction/036-overlay/test-01/fixed-artifact.json)

## Mapa e preflight

| Equipamento no XML | Processo | Interface e IP do XML |
| --- | --- | --- |
| Servidor, 1 | S e BOOT em JVMs distintas | `eth0` / `10.0.0.20` |
| Router1, 2 | R, mantendo encaminhamento IP | `eth0` / `10.0.0.1`, `eth1` / `10.0.1.1`, `eth2` / `10.0.2.1` |
| Cliente1, 4 | C1 | `eth0` / `10.0.2.20` |
| Cliente2, 3 | C2 | `eth0` / `10.0.1.20` |

Arestas de overlay S–R, R–C1, R–C2. Confirmar endereços reais no namespace de
cada equipamento, `ip route get` na ida e na volta, MTU, reachability TCP/UDP e
portos livres. S e BOOT partilham IP e usam portos TCP diferentes. Fixar um IP
anunciado alcançável por processo e confirmar que o endpoint UDP anunciado
pertence ao namespace e porta do próprio processo. Os endereços estáticos do XML
são a hipótese de trabalho, a confrontar com a sessão em execução.

Verificar acesso a `/volume`, SHA do JAR, Java 21 no namespace, media e GUI CORE.
Abrir CLIENT em modo gráfico e confirmar visualmente que o display pertence à
sessão preparada. Uma representação textual não satisfaz G-GUI. O terminal do
router pode ser aberto a partir do nó na topologia em execução. [Tutorial oficial do CORE](https://coreemu.github.io/core/tutorials/tutorial1.html#running-software)

## Modo de apresentação

1. Deixar o canvas CORE visível à esquerda. Legendar a topologia IP e apontar
   as ligações overlay no arranque. Colocar à direita o terminal do relay R e o
   terminal de observação de C1. Em cenário 2, abrir os terminais de R2 e R3 e
   deixar a janela gráfica de C1 visível. Manter nomes curtos e fonte legível.
2. Arrancar o JAR normal pelos terminais dos nós, com os perfis CORE. Iniciar BOOT,
   S, relays e clientes pela ordem normal. Confirmar `READY`, vizinhos `ACTIVE`,
   catálogo e reprodução na janela do cliente.
3. Usar um filtro local de saída para a vista de apresentação. Mostrar arranque,
   vizinhança, respostas aos comandos e erros relevantes, incluindo fatais.
   Omitir sondas periódicas e mensagens repetidas. Preservar stdin interativo,
   código de saída da JVM e capacidade de fechar com `quit`.
4. Apresentar a rede em operação normal. O roteiro exclui injeção de atraso,
   morte de relays e tentativas deliberadas de provocar trocas de rota.
   Se houver alterações durante o funcionamento, consultar as linhas existentes
   de vizinhança, recuperação ou `ROUTE_SWITCH` para explicar o que se observou.
   Guardar, quando relevante, o instante, o excerto original e o estado observado.
   Dispensa-se gravar toda a consola da apresentação. Os ensaios, capturas e
   métricas previstos nos bolts CORE mantêm os seus planos técnicos próprios.
5. Fechar aplicação antes de fechar terminais e sessão. Confirmar processos e
   listeners terminados. Guardar a causa explícita quando faltar display, volume,
   media, alcançabilidade ou arranque. O preflight planeado não declara partilha,
   adaptação ou reparação CORE demonstradas.

## Critérios de aceitação de Plan

- [x] Âmbito, papéis, interfaces e dependências revistos.
- [x] Entregáveis e oráculos de preflight, apresentação, arranque e fecho definidos.
- [x] Aprovação humana do Plan antes de Implement.
- [ ] V-025-A em sessão CORE e G-CORE/G-GUI verificados na etapa própria.

O CORE não tinha sessão do projeto em execução na inspeção de entrada. Os
ensaios técnicos e a verificação de vídeo continuam pendentes da execução prevista.
O âmbito de IMP-024 permanece a preparação do cenário 1. A extensão CORE de
V-035 proposta para 015-core e V-026-B de 030-core são ensaios técnicos separados
da apresentação. [Proposta técnica de 015-core](../015-core/bolt.md#proposta-de-ensaio-adicional-v-035-no-core)
· [Roteiro da apresentação no 032-entrega](../032-entrega/bolt.md#esboço-de-roteiro-cronometrado)
