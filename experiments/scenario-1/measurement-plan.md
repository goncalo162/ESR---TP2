# V-025-B — protocolo de recolha e análise

Estado: ferramentas preparadas em Implement;nenhuma medição CORE atual.
[Plano aprovado](../../memory-bank/bolts/029-core/implementation-plan.md).
LOCAL-01/02 aprovadas: A/B completos dos sources equivalentes por hash;contadores
PCAP explicitamente derivados,corroborados por deltas reais de frames/presented.
Não são contadores internos independentes da aplicação. Não se alteram Java,
perfis,topologia,imagem CORE ou o guia/evidência histórica de014-core.

## Ferramentas

- tools/measure-run.py stage:confere o manifesto aprovado e os binários completos,
  recusa ponteiros LFS e destinos existentes,prepara uma pasta NOVA em CORE/volume.
  resolved-sources.json regista historical_source e resolved_source. Não inicia
  Docker/CORE,instala,descarrega ou altera originais. A/B equivalentes são
  Projeto/src/main/resources/media/a.Mjpeg e b.Mjpeg.
- tools/measure-run.py run:executa DENTRO do contentor Linux CORE já disponível,
  numa sessão nova aberta pelo operador. Requer prefixos argv dos quatro namespaces
  reais e BOOT/S no mesmo namespace,com PID/time namespace comum ao coletor.
  Verifica endereços,rotas,portas,qdisc,MTU,JDK,hashes e grafo;inicia cinco JVMs e
  três tcpdump próprios. Toda recusa de Play/alteração de contexto interrompe a
  prova afetada;sem retries ocultos nem seleção posterior de janelas.
- tools/analyze-captures.py RUN:parser independente de PCAP clássico (micro/nano,
  little/big endian,Ethernet/SLL/SLL2/raw IPv4),OTT1 e correlação por chave/bytes.
  PCAPNG/linktype não suportado,fragmentação IP,perdas desconhecidas/positivas,
  truncatura,hash alterado ou excesso de limites dão INCONCLUSIVE. Discrepância
  por chave em captura válida dá FAIL. Um campo booleano não é contador zero.
- tools/test-analyzer.py:49 testes offline com golden bytes independentes e
  datasets sintéticos temporários. Não constituem vídeo/CORE/GUI/manual reais.

## Capturas e fases

No namespace Router1,usar exclusivamente as observações canónicas:
SR=eth0/in,10.0.0.20:5101→10.0.0.1:5301;
RC1=eth2/out,10.0.0.1:5301→10.0.2.20:5401;
RC2=eth1/out,10.0.0.1:5301→10.0.1.20:5501.
Cada tcpdump usa BPF exato de src/dst IPv4 e portas,-Q,-s0,-U,-B4096.
O IP fonte deR nos dois ramos continua10.0.0.1. Não somar bridges/veth/any nem
outras observações. Capturas diagnósticas são explicitamente excluídas do oráculo.
Duplicado na observação canónica é preservado,não deduplicado.

Cada run mede baseline10s,W1 sóC1(60s),transição/warm-up10s,W2 C1+C2(60s),StopC1,
poda7s/warm-up10s,W3 sóC2(60s),últimoStopC2 e silêncio mínimo10s após deadline7s.
Admissão até20s. Três repetições independentes,mesmoUUID A,novas runs/épocas.
As janelas constam do manifesto antes da análise. Sem reduzir duração por testes
ou para contornar falha. A meta7s é operacional,não SLA do enunciado.

Intervalo numérico de frameSeq vem do tronco com guard1s por lado e exclusão
somente do primeiro/último frame nessa fronteira. Não é interseção de chaves.
Faltas interiores,fragmentos incompletos,frames fora da janela,hash diferente,
chaves extra ou multiplicidade diferente de1 reprovam. O relatório guarda limites,
contagens cruas e alinhadas. A revisão do lease pode avançar legitimamente;
verifica-se consumidor/stream/época/autoridade estáveis,sem exigir grantRevision
constante durante renovações saudáveis. Snapshots de início/fim ficam preservados.

Em R, `routes` publica a seleção. A prova de contexto exige o candidato
`[S, R]` não expirado e com custo finito, a seleção da sessão TCP de S
observada em `neighbors` e a mesma época dos clientes. A listagem pode
mostrar `INACTIVE` durante a reprodução. O forwarding efetivo é aferido pela
autoridade e progressão dos clientes e pelos PCAPs canónicos correlacionados
por endpoint, época, chave e bytes.

Antes de enviar Play, o coletor observa um custo finito em `routes` no cliente.
A espera de elegibilidade, a resposta ao único Play e a chegada de vídeo usam
o mesmo prazo de admissão de 20 s. O manifesto distingue prazo sem Play
enviado, pedido recusado e pedido aceite sem frames. A observação da rota
antecede o pedido e pode mudar até à resposta.

O clock de captura e coletor tem de pertencer ao mesmo domínio verificado.
Registam-se pares UTC/monotónico;variação de offset superior5ms invalida o timing
(tolerância de validade instrumental,não meta de rede ou SLA). Stop fica delimitado
por before_ns e reply_ns;last_packet-before_ns é tráfego residual conservador,não
instante interno exato da poda. Verificar silêncio até ao fim realmente coberto
pela captura,não ignorar reaparecimento posterior aos10s mínimos. O cutoff é
registado ANTES de pedir SIGINT,com flush_finished_ns separado.

## Dados,proveniência e limites

Cada run nova conserva manifest.json,preflight/,logs/,captures/,events.csv,
conditions.json,counter-snapshots.json,normalized.csv,key-counts.csv,analysis.json,
report.md,cleanup.json,manual-report.json e checksums.sha256. O manifesto liga a
versão/hash dos scripts,JAR,inputs e resolved_source,versão CORE/imagem inspecionada,
JDK/kernel/arquitetura,namespaces,session CORE,operador,clock,janelas e estatísticas.
Imagem/sessão são dados reais fornecidos pelo operador,nunca preenchidos da expectativa.
Não guardar cookie X11 nem segredos na evidência. DISPLAY isolado não prova janela.

metrics.csv tem neste momento APENAS cabeçalho,zero linhas de medição. O analisador
pode publicar dados de run técnica/humana CORE verificada com --metrics-output;
recusa dados sintéticos e run duplicada. A fase associa-se ao timestamp/janela no
manifesto;capture_video_* e client_frames_* distinguem as fontes. Runs negativas
continuam identificadas pelo analysis.json/manifesto;CSV sozinho não é aprovação.

Limites:600s de deadline global/run,3capturadores,5JVMs,128MiB/PCAP,1milhão de
registos na análise,log16MiB/processo e linha8192bytes. Comandos de preflight têm
prazo5s e saída1MiB;esperas de prontidão20s/captura5s. Leituras/filas são limitadas.
SQLite usa cache8MiB,spool com max_page_count512MiB;analisador CLI Linux executa
separado com RLIMIT_AS256MiB e RLIMIT_FSIZE512MiB. Esses limites NÃO são herdados
pelas JVMs. O coletor interrompe quando PCAP atinge128MiB;eventual excedente entre
amostras fica negativo,inconclusivo,não é aceito nem sobrescrito. Reservar2GiB
livres antes de CADA run e espaço para conservar as três. Sem rotação com overwrite.

## Cleanup e aceitação

Stop/silêncio precedem o fecho das capturas. SIGINT só aos PIDs próprios verificados,
flush/saída/estatísticas até5s. quit C1/C2,R,S,BOOT,deadline3s por JVM;se houver
falha,forçar somente processos próprios identificados e registar cleanup inconclusivo.
JAVA_EXIT é recolhido por shell próprio,separado de wrapper_exit. Ausência do código
não é zero. Leitor/pipe/PID/portas são verificados;PID sem start-time verificável
não é declarado terminado. OSPF/IP do CORE não são processos OTT.

O coletor nunca remove uma sessão externa automaticamente. Depois de confirmar o
cleanup,operador remove APENAS a sessão nova que criou e fornece prova posterior
à parte (sessão ausente,zero JVMs OTT),com hashes atualizados na recolha final.
A indicação CORE_session_removed=false no cleanup é honesta:significa não removida
pelo coletor,e mantém o gate pendente até haver evidência externa de remoção.
PASS da análise/coleta não aprova Test,G-CORE,manual,revisão ou TASK-025.
[Manual humano](manual-instructions.md). Conferir A+B,revisão final Denji e
integração antes de propor fecho do pai;sem publicação implícita.
