---
stage: implement
bolt: "016-core"
implementation: "IMP-028"
status: approved
created: "2026-12-09T13:45:20Z"
approved: "2026-12-09T13:49:19Z"
---
# IMP-028 — Implement para revisão

Os perfis e o auxiliar de V-027 estão preparados para o cenário 3.
O `ConfigurationLoader` do JAR aprovado aceitou os onze perfis em
JDK21. A implementação está em revisão. As doze repetições em sessão
CORE real pertencem a Test.
[Perfis e manifesto](../../../experiments/scenario-3/config/manifest.json) · [Guião técnico e humano](../../../experiments/scenario-3/README.md)

## Entrega

- [x] `experiments/scenario-3/config/` fixa os onze processos, o grafo,
  os endpoints, as duas origens, os quatro conteúdos a 10 FPS e os artefactos.
  O XML existente e as capacidades da aplicação foram preservados.
- [x] `run-core.py` e `collect.py` preparam uma sessão própria, verificam
  IP e Swing, controlam as JVMs identificadas e recolhem as quatro
  condições. Cada caso usa janelas e prazos fixos. Separaram-se as
  recusas de Play, a inelegibilidade e as ativações sem apresentação
  no prazo. O fecho externo verifica a remoção da sessão própria.
- [x] `oracles.py` compara os PCAPs por tuplo exato e chave OTT1, cruza
  os frames completos com a origem e o ramo e regista a apresentação na
  mesma intenção. A análise conserva as diferenças, duplicados,
  contadores, janelas e hashes.
- [x] `test_oracles.py` cobre dados ausentes num dos lados ou em ambos,
  duplicados que uma interseção esconderia, fronteiras com prova no PCAP,
  corrupção, receção sem apresentação, congelação tardia, época alterada,
  recusa de Play e fecho sem prova física.

Em C3.2, ambas as janelas têm a união das chaves do tronco e dos ramos
avaliada nos dois sentidos. Os registos incluem as lacunas que atravessam
uma fronteira de tempo demonstrada, os duplicados, os buracos internos e
o ponto intermédio R1→relay de cada ramo. Uma sequência ausente em todos
os PCAPs é reportada como não observada, sem atribuir causa ou contá-la
como frame entregue.

Em C3.4, a referência é o fecho físico de S1. O relatório exige, em cada
terço da janela de 60 s, frames novos de S2 e avanço de `presented`
nos clientes C4 (conteúdo C) e C5 (conteúdo D), mantendo a época e a
intenção respetivas.
Verifica também a perda de autoridade de A/B e o escoamento dos seus
contadores. O intervalo medido liga receção nova a progresso da
apresentação com a resolução das amostras.

## Verificações e evidência

- **22/22 controlos próprios** e **52/52 + 20/20** controlos dos coletores
  e oráculos reutilizados.
  [V-027](../../../experiments/scenario-3/implement-01/oracle-controls.log) · [V-025](../../../experiments/scenario-3/implement-01/shared-v025-controls.log) · [V-026](../../../experiments/scenario-3/implement-01/shared-v026-controls.log)
- **11 perfis e 4 ofertas** aceites pelo loader em JDK 21.0.13.1. A
  preparação das cópias com hashes e imports foi exercitada num diretório
  temporário.
  [Loader](../../../experiments/scenario-3/implement-01/profile-check-jdk21.log) · [Preparação offline](../../../experiments/scenario-3/implement-01/staging-final.log)
- As duas primeiras falhas offline ficam preservadas. A primeira vinha
  da ordem das sequências no vetor de fronteira. A segunda mostrou que
  o parser podia atravessar uma quebra de linha entre campos do catálogo.
  O vetor passou a deslocar o último frame para a fronteira, e o parser
  passou a delimitar os campos por whitespace. As condições dos oráculos
  foram preservadas.
  [Negativo de fronteira](../../../experiments/scenario-3/implement-01/first-controls.log) · [Negativo do catálogo](../../../experiments/scenario-3/implement-01/catalog-control-negative.log)
- A verificação final também detetou um erro de indentação no auxiliar
  ao importar o coletor. A indentação foi corrigida antes de repetir as
  verificações.
  [Negativo de importação](../../../experiments/scenario-3/implement-01/import-control-negative.log)

O JAR normal tem SHA-256
`e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`.
A regressão JDK21 arquivada de 1 740 testes sem falhas, erros ou omissões
corresponde ao manifesto de 254 inputs conferido no Plan. Esta etapa
usou o mesmo JAR e validou o novo âmbito offline. V-027, G-CORE e o manual
humano aguardam execução. O fecho exige Test aprovado, parecer final
de Fillmore e integração. A TASK-026 continua em curso para arquivar a
evidência detalhada de V-026-B.
[Regressão arquivada do JAR](../../../experiments/construction/029-core/cache-refresh-correction-01/artifact.json) · [V-ADD](../../../experiments/scenario-3/implement-01/v-add.log)
