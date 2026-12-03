# Cenário 1 no CORE

Preparação de `014-core` / IMP-024. Os perfis usam os IPs de
[cenario1.xml](../../CORE/topologies/cenario1.xml) e o grafo overlay S–R, R–C1,
R–C2. As interfaces, rotas, portos e a reprodução gráfica foram verificados na
sessão CORE 1. [Resultados V-025-A, G-CORE e G-GUI](../../memory-bank/bolts/014-core/test-walkthrough.md)

| Equipamento CORE | Processo | IP anunciado | TCP / UDP | Gateway IP esperado |
| --- | --- | --- | --- | --- |
| Servidor, 1, `eth0` | BOOT | `10.0.0.20` | `5002` / — | `10.0.0.1` |
| Servidor, 1, `eth0` | S | `10.0.0.20` | `5100` / `5101` | `10.0.0.1` |
| Router1, 2, `eth0` | R | `10.0.0.1` | `5300` / `5301` | Redes diretamente ligadas |
| Cliente1, 4, `eth0` | C1 | `10.0.2.20` | `5400` / `5401` | `10.0.2.1` |
| Cliente2, 3, `eth0` | C2 | `10.0.1.20` | `5500` / `5501` | `10.0.1.1` |

O router tem ainda `eth1` em `10.0.1.1/24` e `eth2` em `10.0.2.1/24`.
O endpoint UDP de R é `10.0.0.1:5301`, ligado à sua interface `eth0`. Os clientes
chegam a esse IP através do gateway nas respetivas redes. BOOT partilha o IP de
S e usa uma JVM e um porto TCP próprios. [Manifesto do cenário](config/manifest.json)

## Preparar a pasta da sessão

Na raiz do repositório, preparar uma pasta nova. As cópias são os binários
aprovados de media A/B e o JAR da aplicação normal fixado no Test de IMP-036.
O manifesto identifica a origem e o SHA-256 de cada entrada.
[Artefacto fixado](../construction/036-overlay/test-01/fixed-artifact.json)

```bash
mkdir -p CORE/volume/ott
run=$(mktemp -d "$PWD/CORE/volume/ott/scenario1-XXXXXXXX")
mkdir "$run/media"
cp -r experiments/scenario-1/config "$run/config"
cp CORE/topologies/cenario1.xml "$run/cenario1.xml"
cp experiments/construction/036-overlay/test-01/artifacts/ott-streaming-1.0-SNAPSHOT.jar "$run/ott-streaming.jar"
cp experiments/construction/025-video/test-02/media/{a,b}.Mjpeg "$run/media/"
(cd "$run" && sha256sum -c config/SHA256SUMS)
printf 'Pasta dentro de CORE: /volume/ott/%s\n' "${run##*/}"
```

Só avançar após todos os hashes conferirem. Se os vídeos estiverem ausentes ou
forem ponteiros LFS, recuperar os binários aprovados pelos hashes do manifesto.
Os UUID acabados em `0001` e `0002` correspondem a A e B, respetivamente. Este
passo não copia ficheiros para versionamento.

## Preflight na sessão real

1. A partir de `CORE/`, abrir o launcher existente `./core-gui`. Abrir a cópia
   `cenario1.xml` da pasta em `/volume/ott/` e iniciar a sessão. Registar o ID da
   sessão, versão da imagem CORE, JDK, versão do JAR e o operador. Abrir terminais
   pelo canvas CORE para Servidor, Router1, Cliente1 e Cliente2. No Servidor,
   abrir um segundo terminal para BOOT. [Launcher do projeto](../../CORE/README.md)
2. Em cada terminal de nó, entrar na pasta impressa no passo anterior. Confirmar
   `pwd`, `java -version`, `sha256sum -c config/SHA256SUMS`, `ip -br -4 address`,
   `ip link show`, `ip route` e portos livres em `ss -H -ltn` e `ss -H -lun`.
   No router, verificar `sysctl net.ipv4.ip_forward`. Conferir a origem escolhida
   por `ip route get` com o endereço `from` indicado abaixo, nos dois sentidos
   de cada ligação lógica e do contacto com BOOT. Investigar divergências do XML
   antes de arrancar e registar o resultado real da sessão.

   | Terminal | `from` | Destinos a verificar |
   | --- | --- | --- |
   | Servidor | `10.0.0.20` | `10.0.0.1`, `10.0.2.20`, `10.0.1.20` |
   | Router1 | `10.0.0.1` | `10.0.0.20`, `10.0.2.20`, `10.0.1.20` |
   | Cliente1 | `10.0.2.20` | `10.0.0.20`, `10.0.0.1` |
   | Cliente2 | `10.0.1.20` | `10.0.0.20`, `10.0.0.1` |

   Exemplo no terminal do Cliente1: `ip route get 10.0.0.1 from 10.0.2.20`.
   Uma resposta a ping só comprova alcance IP. `NeighborUp` e `neighbors`
   verificam o controlo TCP após o arranque. A receção e apresentação de frames
   no cliente verificam o percurso de dados UDP durante Play. Usar `ss` para
   confirmar os IPs e portos realmente ligados, sobretudo o UDP do relay.
3. Verificar `DISPLAY` e acesso ao X11 nos terminais dos clientes. A lista de
   pacotes do contentor declara `openjdk-21-jdk-headless`. Confirmar se o Java
   efetivamente selecionado inclui o backend gráfico. Em Linux, verificar
   `java.home` em `java -XshowSettings:properties -version` e a presença de
   `lib/libawt_xawt.so` nesse Java. Se faltar, usar um JDK21 completo compatível
   com a imagem, disponibilizado pelo operador em `/volume`, com as bibliotecas
   X11 de que depende. Confirmar abertura de janela na sessão antes de dar
   G-GUI por satisfeito. `HEADLESS_NO_GUI`, ausência de janela, ecrã preto ou
   frames parados são sinais para registar a limitação e investigar. Uma mudança
   necessária no contentor fica sujeita à revisão de âmbito.

## Arranque normal e apresentação

Usar `bash` no terminal de cada processo e executar `set -o pipefail`.
Correr estes comandos pela ordem indicada, cada um no seu terminal de nó e a
partir da pasta da sessão. Esperar `READY` para BOOT antes de iniciar os restantes
processos e conferir a formação da topologia com `neighbors`.

| Terminal | Comando |
| --- | --- |
| Servidor — BOOT | `java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role BOOTSTRAP --config config/BOOT.properties 2>&1 \| awk -f config/presentation.awk` |
| Servidor — S | `java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role SERVER --config config/S.properties 2>&1 \| awk -f config/presentation.awk` |
| Router1 — R | `java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role RELAY --config config/R.properties 2>&1 \| awk -f config/presentation.awk` |
| Cliente1 — C1 | `java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role CLIENT --config config/C1.properties 2>&1 \| awk -f config/presentation.awk` |
| Cliente2 — C2 | `java -cp ott-streaming.jar pt.uminho.esr.ott.app.OttApplication --role CLIENT --config config/C2.properties 2>&1 \| awk -f config/presentation.awk` |

Se o JDK completo estiver em `/volume`, usar o seu `bin/java` no mesmo comando.
O filtro só trata a saída. O stdin continua no terminal e os erros continuam
visíveis. `pipefail` faz o pipeline assinalar falha de qualquer lado. Para guardar
os dois códigos individuais, executar logo após o fim do processo:

```bash
printf 'java_exit=%s awk_exit=%s\n' "${PIPESTATUS[@]}"
```

O `STARTED` identifica o PID da JVM. No relay, esperar vizinhos S, C1 e C2
`ACTIVE`. Nos clientes, esperar R `ACTIVE`, abrir `catalog` e selecionar A uma
vez na janela ou pelo CLI `play 00000000-0000-4000-8000-000000000001`.
Se for pelo CLI, conferir `requested=true`. Observar `GUI_READY`, imagem em
movimento e aumento de `frames` e `presented` entre duas consultas `video`.

Deixar o canvas CORE visível, o terminal do relay aberto ao lado e a janela de
C1 à vista. Explicar o grafo e o percurso da stream com estado dos vizinhos,
catálogo e vídeo real. O filtro omite sondas e mensagens de manutenção repetidas
e encurta `NeighborUp` e `NeighborDown`, incluindo o peer, a conexão e o motivo
quando disponível. Passa as respostas do CLI, `DiscoveryAccepted`, `RepairStarted`,
`ROUTE_SWITCH`, diagnósticos e erros. Se houver ocorrências durante a operação
normal, usar os logs para as interpretar. Os ensaios de atraso e falha correm
noutras sessões técnicas. Para a apresentação bastam os excertos relevantes do
terminal. Se for preciso ver a linha íntegra de um evento num ensaio, arrancar
o mesmo comando Java diretamente, sem o filtro.

## Fecho e registo de V-025-A

Nos clientes, usar Stop e `quit`. Depois enviar `quit` ao relay, ao servidor e
por fim ao bootstrap. Conferir os códigos Java/awk, os PIDs que terminaram e
`ss -H -ltn` / `ss -H -lun` em cada namespace antes de parar a sessão CORE.
Guardar por nó o perfil, IP, interface, rotas observadas, PID, `READY`, vizinhos,
endpoints TCP/UDP e estado de saída. Registar a observação gráfica, o operador e
uns excertos de `video` antes do fecho. A medição de cópia única é V-025-B e usa
as suas capturas e contadores próprios. G-CORE e G-GUI exigem este preflight e
verificação no ambiente real, com os resultados e limitações registados.
