---
stage: plan
bolt: "029-core"
implementation: "IMP-025"
status: approved
created: "2026-12-05T15:40:25Z"
---
# IMP-025 — Plan de V-025-B / TASK-025 parte B

## Estado, fontes e dependências

Base operacional8f88fd2a7179ad818198c94b1f7ece722c5bbaeb,main,checkout inicialmente
limpo. Apenas Plan autorizado;nenhuma sessão,medição,Implement ou aprovação
presumida. [Entrada e hashes](../../../experiments/construction/029-core/plan-01/entry.json).

ADD secções2/5/6/8–12 e IMP-025,specs,intent/unidade/história,TASK-025,
contratos docs07,stratégia docs09,DoD docs14 e progresso docs15 consultados.
Reutilizar ADR-001/008/011/024 e aplicar ADR-026:sem novas dependências runtime,
CI,linter,JaCoCo ou limiar percentual. TCP operacional v2/19 tipos,código3
rejeitado,UDP OTT1 v1/cabeçalho64/datagrama1200/payload1136 permanecem intactos.

Dependências fechadas:014-core/IMP-024 e028-video/IMP-023 complete,integrados;
unidade005 complete. [Fecho A](../014-core/closure-walkthrough.md) e
[Test A](../014-core/test-walkthrough.md) preservados. V-025-A/G-CORE/G-GUI foram
aceites por Luis na execução anterior,sem prova de cópia única. O nome de revisor
independente em A ficou por indicar;não converter essa aceitação num parecer de
Denji. A conferência final do pai deverá preservar esta proveniência e obter a
revisão dos critérios A+B. Nesta parte,o revisor final previsto é **Denji**,pendente.

## Objetivo e fronteira

Medir,numa NOVA sessão CORE real,a mesma stream A em C1/C2:uma cópia por chave
no tronco e uma em cada ramo estável;Stop parcial conserva o outro consumidor;
último Stop elimina vídeo no prazo medido. Não testar falhas/alternativas de outros
cenários nem modificar aplicação,topologia,infraestrutura,perfis ou media.
TASK-025 só fecha depois da conferência dos critérios A+B,manual,Test,revisão e
integração. Nenhum resultado antigo é contado como medição desta parte.

## Allowlist proposta

Nesta etapa:este implementation-plan.md,bolt029,unidade006,história005,
construction-log de006,project.yaml,story-index,docs15,TASK-025 e
experiments/construction/029-core/plan-01/ (entrada,preservação,V-ADD,diff,numstat).
Não modificar os ficheiros de014-core nem o ambiente existente durante Plan.

Após aprovação,Implement fica limitado a:
- experiments/scenario-1/measurement-plan.md e manual-instructions.md;
- experiments/scenario-1/tools/measure-run.py,analyze-captures.py,test-analyzer.py;
- experiments/scenario-1/tools/fixtures/ (PCAPs sintéticos pequenos/expectativas
  independentes,apenas para testar a análise,nunca evidência CORE);
- experiments/scenario-1/runs/<RUN-ID>/manifest.json,events.csv,conditions.json,
  preflight/,logs/,captures/,normalized.csv,key-counts.csv,counter-snapshots.json,
  analysis.json,report.md,cleanup.json,checksums.sha256 e manual-report.json;
- experiments/scenario-1/metrics.csv,agregação rastreável de runs reais;
- experiments/construction/029-core/ para evidência e os documentos de acompanhamento
  acima,mais implementation-walkthrough.md e test-walkthrough.md quando autorizados.

As paths por RUN-ID serão concretizadas em allowlist exata antes de integração;
sem varrer todo o diretório nem incluir ficheiros alheios. Snapshot negativo é
imutável;nova execução usa pasta nova. Nenhum CSV com valores fictícios agora.
CORE/topologies/cenario1.xml,config/ existente,JAR,Java/testes/POM,outros XML,
Dockerfile/compose/launchers,display global e demo ficam fora de alteração.
Staging operacional numa pasta nova do volume já existente,como em014-core,
é temporário,não versionado,não é instalação nem alteração de infraestrutura.

## Ambiente e versão reutilizados

[Guia A](../../../experiments/scenario-1/environment.md),
[manifesto A](../../../experiments/scenario-1/config/manifest.json).
CORE9.2.1/imagem efetiva e digest devem ser reconferidos em execução. JAR normal:
SHA-25667c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81.
A=00000000-0000-4000-8000-000000000001,10FPS configurados,loop=true;
B permanece oferecido mas sem Play nesta experiência. BOOT é separado e não encaminha.

| Nó/processo | Namespace CORE | UDP publicitado | TCP | Vizinhos |
| --- | --- | --- | --- | --- |
| BOOT | Servidor,id1 | nenhum |10.0.0.20:5002|grafo inicial |
| S | Servidor,id1,eth0 |10.0.0.20:5101|5100|R |
| R | Router1,id2,eth0 |10.0.0.1:5301|5300|S,C1,C2 |
| C1 | Cliente1,id4,eth0 |10.0.2.20:5401|5400|R |
| C2 | Cliente2,id3,eth0 |10.0.1.20:5501|5500|R |

R tem eth1=10.0.1.1 e eth2=10.0.2.1. Mesmo no egress por eth1/eth2,a origem UDP
é10.0.0.1,não o endereço dessas interfaces. Revalidar ip addr,ip route get com
origem explícita,ss,IP forwarding,MTU,qdisc e ausência de perda/duplicação/delay
adicionais. Bandwidth=0 no XML não é medição de capacidade infinita. Sem tc/offload
ou firewall alterados por inferência. Se divergirem,guardar e parar a prova afetada.

Pré-requisitos reais:volume/JAR/media/perfis por hash,JDK21 gráfico compatível,
libs/X11/cookie e ferramentas de captura disponíveis no namespace. A imagem
headless exigiu JDK completo21.0.13.1 e libXtst no volume em A;preservar essa
limitação,rever a disponibilidade atual sem presumir que os ficheiros transitórios
continuam presentes. Não instalar ou mudar imagem neste âmbito. Se indisponíveis,
G-CORE fica pendente e apresenta-se proposta de âmbito antes de intervenção.

## Questões locais apresentadas com Plan

IMP-025-LOCAL-01 — Dois sources históricos de A apontam a
experiments/construction/025-video/test-02/media/{a,b}.Mjpeg,agora ausentes.
Os binários completos em Projeto/src/main/resources/media/{a,b}.Mjpeg conferem
com os SHA aprovados ca461cb1...b0cca e ceb64976...37c5f. Proposta:copiar desses
sources equivalentes para a pasta NOVA de run e registar resolved_source no seu
manifesto;preservar guia/manifesto histórico e perfis. Alternativa:operador repõe
os sources históricos exatos antes de arrancar. Não usar fixtures pequenas ou
conteúdo parecido. Não foi feita cópia/alteração de guia nesta etapa.

IMP-025-LOCAL-02 — CLI metrics expõe RTT,video expõe frames/presented e routes
expõe seleção/estado;não há contador CLI de bytes/datagramas por peer da aplicação.
Proposta sem Java:contadores por ligação derivados de PCAP,mais deltas reais de
video nos clientes e estatísticas da captura. Distinguir as fontes;contadores PCAP
não são confirmação independente de envio da aplicação. ip -s link é diagnóstico
agregado (inclui controlo/OSPF),não substitui contadores OTT. Se for exigido contador
interno independente por peer,parar essa parte e pedir extensão mínima;sem API
ou instrumentação inventada. Ambas as propostas ficam para aprovação de Plan.

## Capturas canónicas e filtros

Três capturas primárias no MESMO namespace Router1,relógio de captura comum:

| Ligação lógica | Interface/direção de R | Filtro BPF IPv4 exato |
| --- | --- | --- |
| S→R |eth0,in|udp and src host 10.0.0.20 and src port 5101 and dst host 10.0.0.1 and dst port 5301 |
| R→C1 |eth2,out|udp and src host 10.0.0.1 and src port 5301 and dst host 10.0.2.20 and dst port 5401 |
| R→C2 |eth1,out|udp and src host 10.0.0.1 and src port 5301 and dst host 10.0.1.20 and dst port 5501 |

Modelo futuro de comando:tcpdump -n -i INTERFACE -Q in|out -s 0 -U -B 4096
-w FICHEIRO 'FILTRO'. Verificar versão,suporte -Q,linktype,timestamp precision e
privilégios no preflight. Não usar interface any,bridge/veth externa nem captura
combinada sem identificação da interface. Iniciar e confirmar readiness das três
capturas ANTES de Play;terminar só depois da janela de silêncio. stdout/stderr,
PID,exit e estatísticas de cada tcpdump preservados. Não executar estes comandos
em Plan. Se -Q não estiver disponível,propor adaptação documentada;sem alterar
infraestrutura. Snaplen completo e datagramas sem truncatura são obrigatórios.

Nunca somar observações de interfaces diferentes como duplicados. Uma eventual
captura adicional em S/C1/C2 para diagnóstico é dataset separado,rotulado por
observer/interface/direção e não entra na multiplicidade canónica. Duplicados na
mesma captura válida NÃO são removidos:ficam como count>1 e reprovam o critério.

## Relógios,eventos e janelas pré-fixadas

Coletor dentro do mesmo contentor regista CLOCK_MONOTONIC e UTC emparelhados,
envio dos comandos e receção das respostas. Conferir namespace de tempo e
compatibilidade do relógio do PCAP;detetar salto de wall-clock e invalidar timing
se não houver correspondência. Não usar hora de chegada ao Mac nem mediaTimeUs
para inferir atraso unidirecional. Intervalos de ações humanas são delimitados por
marcadores antes/depois;nenhum timestamp exato é inventado de uma nota humana.

[PRESSUPOSTO proposto] Três repetições independentes com session/epoch/run novos;
janela estável60s,warm-up mínimo10s,admissão/convergência limitada20s por fase.
Origem destas escolhas:docs09/ADD e custo limitado da recolha,não obrigação do PDF.
Sequência de cada repetição:
1. Preflight,cinco JVMs READY,grafo1/3/1/1;capturas prontas,baseline sem Play10s.
2. Play A só emC1,requested=true e frames apresentados. Excluir ativação e10s
   sem mudanças;medir W1=60s com um consumidor.
3. Play A emC2,mesma stream E serverEpoch;excluir transição/warm-up10s após ambos
   admitidos. Medir W2=60s com dois consumidores.
4. Stop C1 com marcador/resposta;registar transição e esperar silêncio do ramo
   desligado,sem parar JVM/TCP deC1. Após10s estáveis,medir W3=60s:sóC2 continua.
5. Último Stop emC2;medir fim do vídeo nas três ligações e observar silêncio10s
   após o deadline. Só depois encerrar capturas/JVMs/sessão pertencentes ao run.

Toda mudança deepoch,instância/sessão TCP,rota/parent,recusa Play ou autoridade
inválida durante W1/2/3 invalida essa janela. Preservar a run negativa;não escolher
retroativamente trechos favoráveis. Recusa Play inicial não é sucesso nem causa
atribuída ao histórico;registar estado,resposta e,após nova elegibilidade,uma nova
tentativa explicitamente marcada/repetição separada. Nunca esperar indefinidamente.

A janela temporal vale [início,fim). Para equalizar fronteiras,usar frames com
todos os fragmentos temporalmente cobertos nas três observações ativas,aparando
apenas os frames que atravessam as DUAS fronteiras declaradas (com guard1s por
lado fixo). Fixar antes da análise um intervalo NUMÉRICO de frameSeq pela cobertura
inicial/final das capturas. NÃO usar interseção dos conjuntos de chaves para esconder
faltas interiores. Preservar contagens da janela bruta e da janela alinhada,limites
e razão de cada exclusão. Qualquer falta/duplicação interior permanece erro.

## Correlação e critérios de multiplicidade

Parser offline independente do encoder Java,não gerar expected com o próprio
codec. Ler Ethernet/SLL conforme linktype real,IP/UDP por comprimentos válidos,
rejeitar caplen<wirelen e payload truncado. OTT1:magic/version/flags/header64,
streamUUID@8,sessionUUID@24,frameSeq@40,index@60,count@62,big-endian,limites e
consistência do frame. Sem alocar por frameLength antes de validar;não montar JPEG
para contar. Cap UDP2MiB distingue-se do JPEG do perfil99999.

Chave K=(streamId,sessionId,frameSeq,fragmentIndex);sessionId é serverEpoch,não
connectionId TCP. Guardar observers/endpoints,timestamp,len e SHA256 dos bytes
OTT1. Em W2,para TODAS as chaves do intervalo elegível:
count_SR(K)=count_RC1(K)=count_RC2(K)=1,mesmo hash de payload OTT1,comprimento,
fragmentCount/frameLength. Conjuntos iguais,não apenas médias ou totais iguais.
Chave extra num ramo,chave faltante,duplicação ou bytes divergentes reprovam.
W1 eW3:tronco e ramo ativo iguais;ramo sem consumidor sem vídeo após poda.
Exigir conjunto não vazio e avanço de frames nos clientes;zero tráfego não passa.
A relação datagramas de tronco/ramo deve ser1,sem multiplicar tronco porN.
W1/W2 não exigem MESMA taxa exata em frames distintos:o oráculo é por chave.

## Captura válida e perdas

Exigir início/fim cobrindo janelas,0 drops de kernel/interface reportados por
capturador,saída íntegra,sem truncatura/rotação que sobrescreva dados. Guardar
estatísticas originais;received-by-filter não é sinónimo de packets-written.
Ausência de estatísticas não é zero drops. Snapshot ip -s link/qdisc antes/depois
separa diagnóstico underlay de captura. IP fragmentation inesperada ou MTU
incompatível invalida a análise,não reduzir o OTT1 nem ocultar fragmentos.

Perda de captura>0/unknown,truncatura ou estouro de limite implica INCONCLUSIVE
para prova de unicidade/ausência,com negativo e nova repetição;nunca compensar
faltas descartando chaves. Captura válida com discrepância entre ligações é FAIL,
sem causa de rede/aplicação presumida. Zero perda configurada não garante zero
perda real. Avisos de checksum por offload ficam registados;sem alterar offload.

## Stop,poda e contadores

[PRESSUPOSTO proposto] Meta operacional de poda<=7000ms (docs09/ADD,não SLA do PDF).
Capturar t_before (antes de submeter Stop),t_reply (STOP requested=true observado)
e estados video posteriores. Ambos usam o coletor e o relógio correlacionado ao
PCAP. O instante interno do comando fica num intervalo;não o inventar.

Registar último datagrama em SR,RC1,RC2. Reportar last_packet-t_before como medida
conservadora do tráfego residual,não instante interno exato de remoção da tabela.
Se não houve tráfego positivo antes do Stop,o ensaio não prova poda. Para Stop
parcial:ramoC1 silencioso a partir de t_before+7s,C2 com aumento de frames/presented
e tronco/RC2 ativos emW3. Para último Stop:zero pacotes A em TODAS as três ligações
em [t_before+7s,t_before+17s],com captura válida e overlay ainda vivo.
Silêncio finito comprova apenas a janela observada. Poda>7s reprova a meta e deve
ser investigada;vídeo persistente reprova o comportamento,não se aprova por tuning.
Sem Play novo depois deStop,sem matar as JVMs para fabricar silêncio.

Contadores por fase/ligação:total datagramas,bytes UDP-aplicação,chaves únicas,
extra_copies=sum(max(count-1,0)),missing/extra keys,malformed e limites;deltas reais
de VIDEO frames/presented com timestamp,seleção/epoch/consumer/grantRevision.
Guardar os snapshots completos e lidar com reset como transição inválida.
metrics.csv mantém o cabeçalho de docs09:
run_id,sample_time_utc,elapsed_ms,node_id,stream_id,direction,neighbor_id,metric_name,metric_value,unit.
Para R,SR é ingress/neighborS;RC1/RC2 egress/neighborC1/C2. Distinguir nomes
capture_video_datagrams/capture_video_bytes de client_frames_complete/client_frames_shown.
O manifesto liga cada métrica à fase/fonte/método e sample real;CSV não inventa
counters internos. O sumário agrega runs identificadas e mantém os negativos.
Não há resultados numéricos nem ficheiro metrics.csv preenchido em Plan.

## Manifesto,limites e cleanup

Manifesto por RUN-ID:commit,hash do plano/analisador/JAR/topologia/12payloads do manifesto e ficheiros de controlo,origem
resolvida dos media,CORE/imagem+digest,JDK/libXtst/display (sem expor cookie),
OS/kernel/arquitetura,operador,sessionId CORE,namespace/ifindex/MTU/endpoints,
qdisc/delay/banda/perda/dup,janelas/relógios/precisão,comandos/seeds,PCAPs/logs/SHA,
eventos,contadores,fontes,status e limitações. Anexar captura crua e normalizada;
nenhuma inferência de configuração estática substitui observação desta sessão.

[PRESSUPOSTO proposto] Máximo3capturadores e5JVMs da aplicação por repetição,
600s/run,128MiB/PCAP e384MiB total de captura/run,logs16MiB/processo,análise
até1milhão de registos/run e256MiB de memória;agregação streaming com spool
disco limitado512MiB,não mapas ilimitados. Verificar espaço livre>=2GiB antes
(e orçamentar3repetições). Ao atingir limite,parar como INCONCLUSIVE,preservar
parcial;não usar ring/rotação com overwrite. stdout/stderr e buffers limitados.

Cleanup:fazer Stop mantendo capturas pela janela de ausência;SIGINT apenas aos
PIDs tcpdump próprios,esperar flush/estatísticas até5s,timeout é limitação explícita.
quit C1/C2,R,S,BOOT,guardar códigos Java/awk/tee quando usados;não inventar saída
de wrapper. Budget global shutdown3000ms existente por JVM,não o aumentar.
Conferir PIDs/threads/listeners/UDP próprios terminados em cada namespace antes
de remover só a sessão criada;serviços OSPF/IP do CORE não são processos OTT.
Falha obriga cleanup limitado,sem pkill global,docker down alheio ou sessão oculta.

## Oráculos V-025-B (todos por executar)

| ID | Oráculo e evidência exigida |
| --- | --- |
| B01 | Preflight real e hashes/condições/endpoints;revalidação da parteA,sem novo resultado herdado. |
| B02 | Três capturas canónicas com interface,direção,filtro,relógio e drops verificáveis. |
| B03 | Analisador:duplicado real detetado,falta interior reprovada,captura duplicada noutro observer não somada. |
| B04 | Negativos deparser:truncatura,OTT1 inválido,epoch diferente,frame incompleto,limites e drops desconhecidos não dão PASS. |
| B05 | W1:uma stream emC1,SR=RC1 por chave,RC2 sem vídeo. |
| B06 | W2:mesma stream/epoch emC1/C2,SR=RC1=RC2=1 por chave ebytes iguais,duas apresentações a avançar. |
| B07 | Transições/warm-up excluídos por regra pré-fixada,sem interseção que esconda faltas. |
| B08 | StopC1 conserva C2,W3 positiva,ramoC1 sem vídeo após deadline. |
| B09 | ÚltimoStop:prazo medido por ligação e10s de silêncio válido após deadline,sem matar origem/relay. |
| B10 | Contadores/CSV reprodutíveis dos dados crus,unidades/fontes/deltas explícitos. |
| B11 | Três repetições ou desvio aprovado e justificado;indicar amostra mínima/máxima/mediana,sem p95 fictício. |
| B12 | Cleanup físico,logs/saídas,PIDs/portas e hashes finais;negativos preservados. |

B03/B04 usam fixtures próprias offline apenas emImplement;B01/02/05–12 exigem
nova execução CORE. Não executar Maven nem alterar testes históricos para um
incremento experimental sem Java;aplicar ADR-026 e validação documental.

## Manual humano,gate e checkpoints

Manual futuro:nova run kind=human,operador real confirma preflight/canvas/versão,
C1 sozinho,C1+C2 mesmaA,StopC1 com C2 a continuar,últimoStop e silêncio,cleanup.
Guardar sete confirmações com observações próprias,PCAP/contadores da MESMA run,
relatório/hash e limites. Automatização pode executar recolha/análise mas não
preencher confirmação humana,nem reutilizar confirmação deLuis em014-core.

G-CORE desta parte só satisfeito após PCAPs/medições reais,B01–B12 aplicáveis e
verificação humana. Janela gráfica/frames corroboram consumo;não declarar nova
aprovação G-GUI herdada como resultado atual. Recursos indisponíveis mantêm
prova afetada pendente,sem impedir preparação offline autorizada.

Plan termina para aprovação,incluindo LOCAL01/02 e pressupostos. Implement só
após autorização própria,com walkthrough/diff;Test consolida run técnica e manual
humano antes de aceitação. Revisão final Denji vinculada aos hashes e integração
comprovada continuam pendentes. Conferir explicitamente todos os critérios de
TASK-025 partesA+B antes de solicitar DONE do pai;parteB isolada não o fecha.
Sem staging,commits,push,uploads,instalações ou arranque de serviços nesta etapa.

## Aprovação do checkpoint

Plan e LOCAL01/02 aprovados explicitamente pelo utilizador;Implement autorizado.
3repetições,janelas60s e meta7s aceites sem natureza de SLA do enunciado.
Preservar originalidade/hashes e resolved_source;contadores PCAP não são
contadores internos independentes. Texto acima conserva o checkpoint proposto.
Apenas Implement:não é aprovação de Test,G-CORE,manual,Denji ou integração.
