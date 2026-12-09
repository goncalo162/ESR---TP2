# Demonstração manual do OTT no cenário complexo do CORE

Usa o cenário 3 existente. No canvas, o operador abre o XML, inicia a
sessão, abre cada terminal e arranca cada JVM. Nas janelas Swing, o
operador seleciona os conteúdos e carrega em **Play**. A demonstração
acompanha o funcionamento normal da aplicação.

## 1. Terminal do host — Preparar o JAR e o volume

Usa um terminal Bash na raiz do repositório, com Docker e uma sessão
gráfica Linux com X11 ou Xwayland. Os comandos assumem o JDK 21 completo
em `/usr/lib/jvm/java-21-openjdk-amd64` e o contentor `core` do projeto.
A compilação produz o JAR com o modo de apresentação.

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
java -version
test -r "$JAVA_HOME/lib/libawt_xawt.so"
mvn -B -ntp -f Projeto/pom.xml -DskipTests package
archive="$PWD/Projeto/target/ott-streaming-1.0-SNAPSHOT.jar"
jar tf "$archive" | grep -Fx pt/uminho/esr/ott/app/OttApplication.class
java -cp "$archive" pt.uminho.esr.ott.app.OttApplication --help
```

Confirma a versão 21, a linha da classe principal e a opção
`--log-format raw|presentation` no help. Prepara uma pasta nova. Se já
existir uma pasta de uma demonstração anterior, guarda-a com outro nome
antes de repetir a preparação.

```bash
mkdir -p CORE/volume/ott
demo="$PWD/CORE/volume/ott/demo-cenario3"
mkdir "$demo"
mkdir "$demo/media" "$demo/x11"
cp -r experiments/scenario-3/config "$demo/config"
cp CORE/topologies/cenario3.xml "$demo/cenario3.xml"
cp experiments/construction/025-video/test-02/media/{a,b,c,d}.Mjpeg "$demo/media/"
cp -a "$JAVA_HOME" "$demo/java21"
cp -L /usr/lib/x86_64-linux-gnu/libXtst.so.6 "$demo/x11/libXtst.so.6"
cp "$archive" "$demo/ott-streaming.jar"
jar_hash=$(sha256sum "$archive" | cut -d ' ' -f1)
printf '%s  ott-streaming.jar\n' "$jar_hash" > "$demo/jar.sha256"
cd "$demo"
sha256sum -c jar.sha256
sha256sum -c <<'HASHES'
26b1b5c57671ea332b2884ec12f8abeeaf5f50432c2669eb5f99f06cad7fbd15  cenario3.xml
ca461cb1edce18efb355794ffb7d52f73dc7ce4c03422224894eb0fc550b0cca  media/a.Mjpeg
ceb6497674bde7210bff2162b07e4305a74b33ed2b5a381b3e973d30fc837c5f  media/b.Mjpeg
d2a050894ced76969b2bafae669532141dccf770fa2352e9ac4d0a4374bed3ab  media/c.Mjpeg
c47ef9b41f05904e1bb6657424e2d88fe504e0925c0dffbdee85c58bf8c8e4cc  media/d.Mjpeg
HASHES
cd -
```

Todos os resultados devem dar `OK`. Se faltar um vídeo, repõe o
binário completo que corresponde ao hash. Os perfis usam os nomes
relativos a `config/` e os vídeos em `../media`.
[Manifesto de V-027](../experiments/scenario-3/config/manifest.json)

## 2. Terminal do host — Abrir o CORE

Confirma que `DISPLAY` tem valor. Se o contentor já estiver a correr,
omite `docker start core`. Executa estes comandos no host para abrir
só a interface normal do CORE com uma cópia temporária da autorização
X11. O terminal fica ocupado enquanto o canvas estiver aberto.

```bash
printf 'DISPLAY=%s\n' "$DISPLAY"
docker start core
auth=$(mktemp)
xauth nlist "$DISPLAY" | sed 's/^..../ffff/' | xauth -f "$auth" nmerge -
xauth -f "$auth" info
docker cp "$auth" core:/tmp/ott-demo-cenario3.Xauthority
docker exec -it -e DISPLAY="$DISPLAY" -e XAUTHORITY=/tmp/ott-demo-cenario3.Xauthority core core-gui
```

O `xauth info` deve indicar pelo menos uma entrada. Se aparecer um erro
de autorização, repete este passo no terminal da tua própria sessão
gráfica. Se ainda não existir o contentor, cria-o no terminal do host
com `docker compose -f CORE/docker-compose.yml up -d --build core`
e continua a partir de `auth=$(mktemp)`. [CORE no repositório](../CORE/README.md)

## 3. Canvas — Abrir o XML e preparar os terminais

1. No CORE, escolhe **File → Open…** e abre
   `/volume/ott/demo-cenario3/cenario3.xml`.
2. Confirma que vês os **10 PCs, 10 routers e 5 switches**. Clica no
   botão verde **Start** para iniciar a sessão.
3. Na sessão em execução, faz duplo clique no PC da coluna **Nó no
   canvas** para abrir o seu terminal. Abre dois terminais no **Servidor**,
   um para BOOT e outro para S1. Os relays Java correm nos PCs
   **Cliente2**, **Cliente6** e **Cliente8**. Os routers do canvas
   asseguram o trânsito IP. [Utilização do canvas e dos terminais CORE](https://coreemu.github.io/core/gui.html)

| Processo | Nó no canvas (ID) | IPv4 `eth0` | TCP / UDP | Vizinhos overlay esperados |
| --- | --- | --- | --- | --- |
| BOOT | Servidor (1), primeiro terminal | `10.0.0.21` | 5002 / — | — |
| S1 | Servidor (1), segundo terminal | `10.0.0.21` | 5100 / 5101 | R1 |
| S2 | Cliente4 (9) | `10.0.2.20` | 5200 / 5201 | R1 |
| R1 | Cliente2 (8) | `10.0.1.20` | 5300 / 5301 | S1, S2, R2, R3 |
| R2 | Cliente6 (5) | `10.0.3.20` | 5400 / 5401 | R1, C1, C2, C3, C4, C5 |
| R3 | Cliente8 (3) | `10.0.4.20` | 5500 / 5501 | R1, C1, C2, C3, C4, C5 |
| C1 | Cliente1 (2) | `10.0.0.20` | 5600 / 5601 | R2, R3 |
| C2 | Cliente3 (7) | `10.0.1.21` | 5700 / 5701 | R2, R3 |
| C3 | Cliente5 (10) | `10.0.2.21` | 5800 / 5801 | R2, R3 |
| C4 | Cliente7 (6) | `10.0.3.21` | 5900 / 5901 | R2, R3 |
| C5 | Cliente9 (4) | `10.0.4.21` | 6000 / 6001 | R2, R3 |

Em cada terminal CORE, prepara o mesmo ambiente. Confere o endereço da
tabela antes de usar um perfil. Nos clientes, confirma o `DISPLAY`, o
JDK21 e as dependências do backend AWT. Em `ldd`, procura eventuais
linhas `not found`. A verificação gráfica termina quando surgir
`GUI_READY` e aparecer a janela real.

```bash
cd /volume/ott/demo-cenario3
export XAUTHORITY=/tmp/ott-demo-cenario3.Xauthority
export LD_LIBRARY_PATH="$PWD/x11:$PWD/java21/lib/server"
ip -br -4 addr show eth0
./java21/bin/java -version
printf 'DISPLAY=%s\n' "$DISPLAY"
ldd ./java21/lib/libawt_xawt.so
sha256sum -c jar.sha256
ss -H -ltn
ss -H -lun
```

Se o `DISPLAY` de um terminal de nó estiver vazio, exporta o valor
mostrado no host. Por exemplo, para `:0`, escreve `export DISPLAY=:0`
antes de arrancar o cliente.

Nos PCs fora da rede `10.0.0.0/24`, usa `ip route get 10.0.0.21` para
confirmar o caminho para BOOT. Em C1, verifica as rotas que sustentam
as duas ligações overlay de acesso:

```bash
ip route get 10.0.3.20 from 10.0.0.20
ip route get 10.0.4.20 from 10.0.0.20
```

## 4. Terminais dos nós — Arrancar as JVMs

Em cada linha da tabela, cola **só o comando do processo daquele
terminal**. Arranca pela ordem apresentada, aguardando `READY` antes de
seguir para a linha seguinte. `READY` indica que a JVM terminou o
arranque e, nos nós overlay, recebeu a configuração de vizinhança do
bootstrap. Os vizinhos só podem aparecer `ACTIVE` depois de ambas as
JVMs estarem disponíveis. À medida que cada cliente abre a janela
**OTT — catálogo e vídeo**, move-a manualmente para um lugar associado
ao terminal desse cliente. As cinco janelas têm o mesmo título.

| Ordem e terminal | Comando |
| --- | --- |
| 1. Servidor — BOOT | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role BOOTSTRAP --config config/BOOT.properties --log-format presentation` |
| 2. Servidor — S1 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role SERVER --config config/S1.properties --log-format presentation` |
| 3. Cliente4 — S2 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role SERVER --config config/S2.properties --log-format presentation` |
| 4. Cliente2 — R1 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role RELAY --config config/R1.properties --log-format presentation` |
| 5. Cliente6 — R2 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role RELAY --config config/R2.properties --log-format presentation` |
| 6. Cliente8 — R3 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role RELAY --config config/R3.properties --log-format presentation` |
| 7. Cliente1 — C1 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role CLIENT --config config/C1.properties --log-format presentation` |
| 8. Cliente3 — C2 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role CLIENT --config config/C2.properties --log-format presentation` |
| 9. Cliente5 — C3 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role CLIENT --config config/C3.properties --log-format presentation` |
| 10. Cliente7 — C4 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role CLIENT --config config/C4.properties --log-format presentation` |
| 11. Cliente9 — C5 | `./java21/bin/java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role CLIENT --config config/C5.properties --log-format presentation` |

Após os relays arrancarem, escreve `neighbors` em R1. Espera S1, S2, R2
e R3 `ACTIVE`. Depois dos clientes arrancarem, escreve `neighbors` em
R2, R3 e nos clientes que vais apresentar. Compara os resultados com
a tabela. Em cada cliente, usa `catalog` e confirma quatro UUIDs, com as
duas origens previstas. Um inquérito de catálogo pode ficar vazio
enquanto os anúncios ainda circulam. Confere `GUI_READY`; se aparecer
`HEADLESS_NO_GUI`, revê o ponto 3 antes de continuar com esse cliente.

## 5. Janelas Swing — Selecionar e apresentar vídeo

Deixa o canvas visível. Dispõe manualmente os terminais de R1, R2 e R3
junto ao canvas e mantém à vista as janelas de vídeo que estás a
mostrar. Os nomes C1–C5 são os dos processos da tabela, não os nomes
dos PCs no canvas.

Seleciona a linha de cada conteúdo na janela indicada e carrega no
botão **Play** dessa janela. Espera vídeo em movimento. No terminal
da JVM desse cliente, escreve `video` duas vezes com algum intervalo
e observa `phase=PLAYING`, `authorityValid=true` e `presented` a avançar.

| Janela | Seleção | Origem | UUID |
| --- | --- | --- | --- |
| C1 | movie.Mjpeg (teaching resource) | S1 | `00000000-0000-4000-8000-000000000001` |
| C2 | movie.Mjpeg (teaching resource) | S1 | `00000000-0000-4000-8000-000000000001` |
| C3 | Big Buck Bunny | S1 | `00000000-0000-4000-8000-000000000002` |
| C4 | Sintel | S2 | `00000000-0000-4000-8000-000000000003` |
| C5 | Tears of Steel | S2 | `00000000-0000-4000-8000-000000000004` |

Em R1, observa os `VIDEO_FLOW` de S1 e S2. Em R2 e R3, mostra
os destinos efetivamente confirmados para uma ou mais streams.
A e B partem de S1 e C e D partem de S2. Qual dos relays serve cada
cliente é determinado pelo estado observado durante a sessão. Se
`UNAVAILABLE` ocorrer no cenário complexo, usa os diagnósticos abaixo
e indica a interrupção observada. O cenário tem negativos históricos
em estabilidade e duplicação. [Matriz de V-027](../memory-bank/bolts/016-core/test-walkthrough.md)

### Comandos e leitura dos logs

Escreve os comandos no terminal onde a JVM correspondente está em
primeiro plano.

| Comando | O que confirma |
| --- | --- |
| `neighbors` | Sessões `ACTIVE` e os seus identificadores completos. |
| `metrics` | RTT suavizado, custo local e idade da amostra por vizinho. |
| `catalog` | UUID, título, origem e época conhecidos. |
| `routes` | Rotas e candidatos no snapshot de seleção. |
| `trace 00000000-0000-4000-8000-000000000001` | Percurso de diagnóstico para A, ou o motivo do erro. Espera `TRACE_RESULT` ou `TRACE_ERROR`. |
| `recovery` | Fase da recuperação, motivo e candidato quando disponível. |
| `video` | No cliente, seleção, autoridade, receção e apresentação. |

O modo `presentation` imprime os avisos automáticos como
`HH:mm:ss.SSSZ NÓ EVENTO campos`. Usa ciano e amarelo no rótulo em
terminais interativos compatíveis. Para texto simples, prefixa o
comando da JVM com `NO_COLOR=1`. O modo `raw` é o default e conserva
o formato consumido pelos coletores. As respostas dos comandos acima
continuam em formato detalhado.

- `NEIGHBOR_UP` e `NEIGHBOR_DOWN` identificam o peer, um prefixo da
  Session e, na perda, o motivo. `DISCOVERY` e `REPAIR` identificam
  a aprendizagem e a tentativa de reparação quando ocorrem.
- `LINK` mostra, de cinco em cinco segundos, o RTT suavizado e o
  custo em microssegundos. `CATALOG_SEEN` e `CATALOG_GONE`
  mostram alterações vistas no catálogo amostrado. `ACTIVATE_RX`
  e `ACTIVATE_ACK_RX` assinalam um pedido recebido e o ACK inicial,
  respetivamente. A renovação e as sondas individuais ficam no modo raw.
- `ROUTE_SWITCH SUCCESS` identifica uma troca por qualidade confirmada.
  `STARTED` indica o início e `FAILURE` indica falha da tentativa.
  Usa `VIDEO_FLOW` e `neighbors` para confirmar o percurso ativo
  observado e a sessão. Em `PEER_ERROR`, verifica o código, o peer e
  o `request`. Os resumos automáticos são amostrados e podem ser
  omitidos quando a fila da consola está pressionada.
- `VIDEO_FLOW` mostra o upstream e destinos da confirmação visível no
  momento, e os contadores cumulativos por UUID do forwarder.
  `accepted` conta fragmentos válidos e únicos aceites pelo forwarder,
  incluindo os da fonte local no servidor. `sent` conta envios bem
  sucedidos localmente, incluindo cada cópia para um destino.
  `local` conta entregas locais aceites. `discarded` soma os eventos
  de descarte atribuídos à stream, incluindo falhas de envio e
  rejeições; uma ocorrência por ramo também pode contribuir. Nenhum
  dos contadores mede a receção no destino remoto. Os descartes sem
  UUID aparecem em `VIDEO_DISCARDS`. As listagens periódicas mostram
  até oito entradas por tipo.

## 6. Fecho manual

1. Em cada janela de vídeo, carrega em **Stop**. Nas JVMs clientes,
   confirma pelo comando `video` que a reprodução terminou e escreve
   `quit` em C5, C4, C3, C2 e C1.
2. Escreve `quit` em R3, R2, R1, S2, S1 e, por fim, BOOT. Em cada
   terminal, logo após regressar ao shell, confirma o código Java e
   verifica que os portos da tabela ficaram livres.

   ```bash
   printf 'java_exit=%s\n' "$?"
   ss -H -ltn
   ss -H -lun
   ```

3. No canvas, clica no botão vermelho **Stop** e fecha a interface.
   No host, confirma que a sessão que abriste saiu da lista de sessões.
   Depois de saíres do CORE, guarda ou remove a autorização temporária
   criada para esta demonstração.

   ```bash
   docker exec core core-cli -js query sessions
   docker exec core rm /tmp/ott-demo-cenario3.Xauthority
   rm "$auth"
   ```

   Se o contentor estava parado e o usaste apenas para esta
   demonstração, podes terminar com `docker stop core` depois de
   confirmar que a lista está vazia.

## 7. Exemplos observados e verificação

Este evento `NeighborUp` de R1 foi recolhido durante o ensaio C3.2 no
CORE. A segunda linha foi produzida pelo formatador Java desta versão a
partir do mesmo evento, usando o carimbo UTC de receção do registo
histórico. Durante a demonstração, o carimbo indica a hora UTC em que a
JVM escreve a linha. [Registo original de C3.2](../experiments/scenario-3/test-receipts-01/runs/C3.2/run/log-receipts.jsonl.gz)

```text
EVENT node=R1 instance=21a217f2-56cb-44e4-bc68-8baf7e67846d NeighborUp[session=Session[nodeId=R2, instanceId=f839479f-8f3b-4685-9632-2e35638ab334, connectionId=b4336563-f81e-4417-b785-05b9841a4822, endpoint=Endpoint[nodeId=R2, instanceId=f839479f-8f3b-4685-9632-2e35638ab334, host=10.0.3.20, controlPort=5400, dataPort=5401, role=RELAY]]]
14:24:07.892Z R1 NEIGHBOR_UP peer=R2 session=b4336563
```

O bootstrap local `B` também foi arrancado separadamente em cada modo,
com saída direta da JVM.

```text
READY node=B role=BOOTSTRAP instance=internal-not-exposed
19:26:16.776Z B READY role=BOOTSTRAP instance=internal-not-exposed
```

- JDK 21.0.13.1 e `mvn -B -ntp -f Projeto/pom.xml clean verify`:
  1744 testes, zero falhas, zero erros e zero ignorados. O JAR verificado
  tem SHA-256 `2ac160702c7232a93b91bf93367df7123de81f88cebc763313b2a802fb9ec00c`.
- Conferidos os 11 perfis com o carregador real do JAR, as quatro
  streams, os hashes dos quatro binários e do XML, o mapeamento do
  canvas e a sintaxe Bash dos comandos. No host, foram confirmados o
  servidor X11 e a montagem do volume do contentor.
- A abertura do canvas, o arranque sequencial em cada PC, a reprodução
  nas cinco janelas e o fecho em sessão CORE ficam para a execução
  manual do operador.
