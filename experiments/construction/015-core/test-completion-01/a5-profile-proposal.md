# A5 — proposta com um único relay de vídeo em C1

**Estado. Perfil e seleção nos auxiliares aprovados por Luis.** O cenário 2 mantém a topologia IP, os endereços, os serviços OSPF e o JAR aprovado. O perfil altera apenas a configuração overlay de A5. C1 recebe A exclusivamente de R2. R3 continua a encaminhar IP e mantém o ramo de aplicação para C2.

## Perfil proposto

- Usar `CORE/topologies/cenario2.xml`, SHA-256 `50bac29ed971afbf823cfc82ca7ed484f20ee73704705b7d8f7ed808856feaf8`, e o JAR normal SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`.
- Criar um manifesto isolado em `experiments/scenario-2/config/a5-single-parent/`. Na cópia de `topology.properties`, remover a aresta R3–C1 dos dois lados, com `node.R3.neighbors=R1,C2` e `node.C1.neighbors=R2`. As outras propriedades, streams e meios são referenciados pelo manifesto original.
- O plano overlay mantém `S–R1–R2–C1`, `R1–R3–C2` e `R2–C2`. A adjacência física R2–R3 mantém o percurso alternativo `R1–R3–R2` no underlay. O cliente C1 liga diretamente a R2 pelo enlace físico original.
- Adaptar `prepare-core.py` e `collect.py` para selecionar explicitamente o manifesto em A5. O coletor atual exige R2 e R3 elegíveis em C1 antes do Play e antes do corte. Nesse perfil, a precondição de C1 exige apenas a sessão e a rota de R2. C2 conserva as duas alternativas. A inspeção do PCAP conserva os tuplos de R2 **e** R3 para detectar qualquer frame inesperado de R3. A classificação e as asserções de `oracles.py` mantêm-se.

## Percursos IP a conferir

| Consulta com origem explícita | Antes do corte | Após reconvergência esperada |
| --- | --- | --- |
| R1 (`10.0.0.1`) → R2 (`10.0.4.1`) | R1 `eth1` via `10.0.2.1` | R1 `eth2` via `10.0.3.2` (R3) |
| R2 (`10.0.4.1`) → R1 (`10.0.0.1`) | R2 `eth1` via `10.0.2.2` | R2 `eth0` via `10.0.1.1` (R3) |

O caminho direto e esse desvio já apareceram no A5-r02 com o mesmo XML. A5-r02 observou também entrega por dois relays em C1 e reteve `FAIL`. A nova configuração só restringe a entrega overlay observada em C1. [Topologia IP](../../../../CORE/topologies/cenario2.xml) · [Cronologia histórica](../test-a2-01/a5-existing-timeline.json)

## Prova na sessão real

1. Abrir uma sessão própria e comprovar os percursos, os listeners e as sessões originais. Fixar as duas identidades de aplicação R1↔R2 por observador, o tuplo TCP físico dessa ligação e a sessão e o tuplo de C1↔R2. Registar `PLAYING`, autoridade, stream, época, consumidor e `presented` em C1. Depois dos 10 s de estabilização e 60 s de baseline, exigir somente R2 na janela original de 3 s de frames completos em C1, com o seu `connectionId` ativo. Um frame completo de R3 impede o corte.
2. Desativar exclusivamente R1/`eth1` e R2/`eth1`, como no A5 atual. Registar os intervalos das consultas IP por direção, a mudança dos dois próximos saltos e o instante de cada leitura de overlay. Mostrar que a sessão de C1↔R2 mantém o `connectionId` e que o tuplo TCP continua estabelecido. Observar também R1↔R2, cuja ligação atravessa o percurso afetado, para verificar se preservou as sessões e o mesmo tuplo TCP pelo novo caminho. Guardar os eventos `NeighborDown` caso ocorram.
3. Na janela original de 30 s, cruzar o PCAP com a última sequência completa vista antes do corte. Guardar o primeiro frame posterior à confirmação das rotas IP que venha do tuplo UDP de R2 e tenha uma sequência nova na mesma época. Conferir avanço de `presented` com a mesma stream, época e consumidor. Manter a primeira amostra de avanço usada pelo oráculo, inclusive se houver avanço antes de comprovar a rota revista. A ausência de prova temporal conserva o resultado do oráculo.
4. Repor as interfaces e observar 30 s. Guardar as rotas nos dois sentidos, estado das sessões, entrega de R2, restauro e fecho. A cadência, a prontidão e o prazo global continuam iguais. [Oráculo atual](../../../scenario-2/failures/oracles.py) · [Plano vigente](../../../../memory-bank/bolts/015-core/implementation-plan.md)

## Aprovação e limites

Luis aprovou o novo manifesto e a seleção específica nos auxiliares de cenário 2 para executar três repetições em Test. O oráculo atual conserva o teste de ordem entre a primeira observação da rota IP revista e o primeiro avanço de `presented`, a identidade da sessão e o conjunto de relays efetivos. A configuração preserva `Projeto/`, o XML, as outras condições, as janelas e os negativos anteriores. [Manifesto do perfil](../../../scenario-2/config/a5-single-parent/manifest.json)
