# V-027 no CORE — duas origens, quatro conteúdos e cinco clientes

O cenário usa o `cenario3.xml` existente e os onze perfis em `config/`.
S1 serve A/B e S2 serve C/D a 10 FPS, com loop. R1 recebe o tráfego das
duas origens. R2 e R3 dão duas alternativas de ramo aos cinco clientes.
BOOT e S1 usam portos distintos no mesmo PC. Os hashes dos quatro binários,
do JAR, do XML e dos perfis estão no manifesto.
[Plan](../../memory-bank/bolts/016-core/implementation-plan.md) · [Manifesto](config/manifest.json)

## Controlos offline

Na raiz do repositório, com Python 3 e o JDK 21 já usado nos ensaios anteriores:

```bash
python3 -B experiments/scenario-3/run-core.py --check-config
python3 -B experiments/scenario-3/test_oracles.py
```

O primeiro comando usa `ConfigurationLoader.loadDeployment` do JAR fixado e
confere os hashes e o mapeamento do XML. O segundo usa PCAP controlado e
vetores de evidência. A execução técnica usa o Docker CORE já preparado,
X11/`xauth`, o JDK 21 e o volume `CORE/volume`. A primeira execução real
também verifica namespace PID/tempo, rotas IPv4 nos dois sentidos,
listeners, MTU e uma janela Swing em cada PC cliente. Preparação e
análise podem correr offline. A prova de V-027 depende da sessão real.

## Série técnica em Test

Cada comando cria um diretório novo e corre um caso. Após a redução
aprovada durante Test, a série pede uma repetição por condição.
Guardar o resultado de cada tentativa:

```bash
for case_id in C3.1 C3.2 C3.3 C3.4; do
    python3 -B experiments/scenario-3/run-core.py --kind technical --case "$case_id" || break
done
```

Cada execução anuncia `EVIDENCIA=` com o diretório da sessão, sob
`CORE/volume/ott/`. Preservar os diretórios negativos e inconclusivos.
Se um caso falhar, confirmar o fecho em `close-observed.json` antes de
executar o caso seguinte individualmente.
Conferir `run/report.json`, `run/timeline.json`, `run/captures/`,
`run/logs/`, `ip-paths.json`, `close-observed.json` e
`evidence.sha256`. Um PASS técnico requer também a prova externa de
remoção da sessão. O manifesto aponta para os media existentes e o
volume recebe uma cópia local de execução.

`run/log-receipts.jsonl` conserva os carimbos UTC e monotónico de
receção, o nó e a linha original dos logs de aplicação. Usar UTC para
cruzar com os PCAPs e o monotónico para a ordenação de receção. A ordem
de leitura entre nós pode divergir da ordem interna do protocolo.
[Registo diagnóstico](test-receipts-01/report.md)

## Guião humano

Após consolidação técnica, repetir com os quatro comandos abaixo.
A opção `human` abre o canvas CORE e usa cinco janelas Swing reais.
O auxiliar pede uma descrição antes da medição e, nos casos de falha,
depois da transição. Descrever o que é visível em cada janela. Uma
resposta `FAIL`, ausência de observação ou interrupção fica registada.

```bash
python3 -B experiments/scenario-3/run-core.py --kind human --operator Luis --case C3.1
python3 -B experiments/scenario-3/run-core.py --kind human --operator Luis --case C3.2
python3 -B experiments/scenario-3/run-core.py --kind human --operator Luis --case C3.3
python3 -B experiments/scenario-3/run-core.py --kind human --operator Luis --case C3.4
```

| Caso | Observação do operador | Conferência no relatório |
| --- | --- | --- |
| C3.1 | C1/C2 reproduzem A, C3 reproduz B, C4 reproduz C e C5 reproduz D. Confirmar no canvas as duas origens em PCs distintos. | Catálogo, UUID/origem, cinco autoridades válidas, frames completos, avanço de `presented` e carga observada. |
| C3.2 | A começa em C1. Os outros quatro clientes entram na mesma stream. | Uma cópia por chave no tronco nas duas janelas, percursos pelos relays e cinco clientes em progresso na segunda. Confirmar nas diferenças por ligação quaisquer chaves ausentes ou duplicadas e os respetivos PCAPs. |
| C3.3 | O auxiliar termina só o relay efetivo de C1. Confirmar a retoma pela alternativa sem carregar em Play. | PID/instância, Session antiga, NeighborDown, frames pela alternativa e avanço na mesma intenção. |
| C3.4 | O auxiliar termina só S1. Confirmar A/B indisponíveis e identificar C e D ainda em movimento. | C4/C5 têm frames novos de S2 e incrementos de apresentação em cada terço da janela de 60 s após o fecho físico de S1. Observar os contadores de A/B após o escoamento. |

No fim de cada execução, confirmar o fecho das cinco janelas e das
JVMs sobreviventes. Depois de o comando sair, verificar em
`close-observed.json` a remoção da sessão e a ausência de processos
residuais. A prova de limpeza interna regista o Stop, o fim dos
processos e leitores, os portos libertados e as capturas terminadas.
O fecho de Test exige a aprovação do operador sobre a evidência.

## Leitura dos oráculos

- C3.2 guarda as diferenças da união das chaves dos PCAPs e os duplicados
  por ligação. Cada chave contém UUID, época, sequência e índice. As
  diferenças de fronteira ficam no relatório e só são identificadas
  como tal se o datagrama correspondente foi observado no segundo
  adjacente, com conteúdo e ordem compatíveis. O tronco e os ramos
  registam também buracos internos, incluindo sequências ausentes em
  todas as capturas. Uma diferença entre capturas identifica a
  fronteira observada, sem atribuir causa ao produtor, à rede ou ao
  forwarder. Os bytes reportados são de payload UDP.
- C3.4 começa a contar após a JVM S1 terminar com código 137. Para C
  e D, exige frames completos captados em S2→R1, R1→relay e no cliente,
  iguais por chave e conteúdo. O incremento de `presented` é medido
  entre duas amostras válidas tomadas depois da chegada de um frame
  novo da respetiva origem no mesmo terço. Isso atesta progresso da
  apresentação e receção de frames novos. A associação de um frame
  específico a cada incremento de `presented` está fora da resolução
  deste contador.
- A resposta ao Play é registada antes de observar apresentação.
  Uma recusa termina o passo. A falta de elegibilidade e o prazo de
  ativação são registados separadamente. As consultas respeitam a
  cadência por tipo e processo.
- A captura é de ingresso por tuplo exato. Drops da ferramenta de
  captura e ausência de prova de fecho impedem um PASS técnico.
  Os snapshots de catálogo e rotas ajudam a interpretar o percurso
  que os PCAPs demonstram. O manual verifica o conteúdo visual.
