# IMP-022 — repetição gráfica pessoal de V-023/U20

Test/V-023/U20/G-GUI aprovados pelo utilizador após a [execução de Luis](../../../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json),
sete etapas confirmadas. [Confirmação posterior separada](../../../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
«todas as etapas funcionaram e consegui ver os quatro vídeos». Originais,
capturas e hashes preservados; Fillmore e integração continuam pendentes.

O roteiro abaixo permanece disponível para repetição. Abre o **VideoPlayer do
JAR fixado** com portas controladas de ensaio; não é a aplicação OTT integrada
e não demonstra streaming UDP ou árvores reais. App/UDP/assembler/tick ficam
para IMP-023. A execução aprovada não autoriza fecho, commits ou push.

## Preparação

Usar um terminal interativo na raiz do repositório, num ambiente gráfico onde
possas ver/interagir com a janela. Requer JDK21 completo, Python3 e os quatro
binários completos já aprovados. Tempo estimado:5–10min. Não requer root,
Maven, CORE, sockets, processos OTT ou nova dependência.

```bash
JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 python3 -B experiments/construction/013-video/test-manual-tools/run-checks.py --kind human --operator Luis
```

Usar o nome real do operador se for diferente. Ajustar JAVA_HOME se necessário.
O caminho de media por omissão é `experiments/construction/025-video/test-02/media`.
Opcionalmente fornecer `--media-dir /caminho/dos/binarios`, com a.Mjpeg,
b.Mjpeg,c.Mjpeg,d.Mjpeg. Ponteiros LFS e fixtures não passam a comparação SHA.
Não modificar o manifesto para contornar divergências.

JAR fixado: `experiments/construction/013-video/test-01/ott-streaming-1.0-SNAPSHOT.jar`.
SHA-256: `98ec54ef46b11b7237493c8a67c58b0dc8573ca6e2dca240ac803576fe376b85`.
[Manifesto](../../../experiments/construction/013-video/test-01/fixed-artifact.json):
74 fontes/POM e quatro binários por hash. O lançador Java compila apenas o
auxiliar em memória; as classes de produção vêm exclusivamente deste JAR.
Não recompila o projeto nem altera código aprovado.

## Portas controladas e fronteira da prova

| Porta | O que o roteiro faz | O que não demonstra |
| --- | --- | --- |
| ControlPort | Fila limitada a1, uma intenção local de ensaio; ADMITTED e RELEASED correlacionados. Fecha a fonte e remove a intenção antes de RELEASED | RoutingService/OverlayNode, ACTIVATE/ACK TCP, árvore ou cancelamento real de routing |
| Frame completo/contexto | Um feeder local lê JPEGs reais por VideoSource e oferece frames/contextos de ensaio ao presenter | App, UDP, upstream autorizado de rede ou relógio/tick integrado |
| Construção do valor Frame | Fixture em memória usa APIs públicas de FrameAssembler, tal como os oráculos unitários, apenas para obter o valor opaco Frame completo; clock constante, sem scheduler/advanceTime | Composição de ingress/reassemblagem/tick da aplicação, reservada a IMP-023 |
| UI | Swing/EDT e JFrame reais, pelo VideoPlayer de produção, com Play/Stop/X acionados pessoalmente | Sucesso visual a partir de headless ou apenas callbacks de teste |

O contexto/época são explicitamente controlados pelo ensaio. O feeder não é um
owner paralelo de routing e não abre qualquer rede. O seu thread e as fontes
são contabilizados no fecho. A janela inicial exercita UNWIRED real: recusa,
sem intenção admitida ou imagem. Não transformar essa recusa em admissão.

## Sete etapas

Ler cada instrução antes de responder. Nas perguntas de confirmação escrever
exatamente `sim` ou `nao`; entradas inválidas repetem a pergunta. Não usar pipe
ou respostas antecipadas. Nas etapas3–6 há primeiro uma pergunta de descrição
do conteúdo, que deve receber uma frase descritiva, seguida da confirmação.

1. **Versão e âmbito.** Conferir Java21, JAR_SHA256, SOURCE_HASHES_OK count=74
   e MEDIA_HASH_OK para A/B/C/D. Ler as etiquetas de portas controladas e
   confirmar no terminal. Hash de ficheiro é conferência integral de bytes,
   não prova de nova leitura/descodificação de todos os frames.
2. **Recusa UNWIRED.** Surge uma janela com catálogo. Selecionar um vídeo e
   clicar Play. Deve mostrar «Cliente sem ligação à aplicação (UNWIRED)»,
   sem vídeo. Confirmar no terminal. O programa verifica UNAVAILABLE, intenção
   vazia e zero imagens; fecha esta janela e verifica o seu worker/recursos.
   Depois abre a janela de reprodução com a porta controlada.
3. **Vídeo A.** Selecionar UUID terminado em0001, «movie.Mjpeg (teaching resource)».
   Clicar Play, observar conteúdo e movimento reais até ser identificável.
   Aguardar `VIDEO_READY alias=A` (mínimo30 imagens apresentadas), clicar
   Stop e aguardar «Escolhe uma stream». Descrever o que viste e confirmar.
4. **Vídeo B.** Só quando surgir a instrução, selecionar UUID terminado em0002,
   «Big Buck Bunny». Repetir Play, observar, aguardar VIDEO_READY alias=B,
   Stop/estado inativo, descrição do conteúdo e confirmação.
5. **Vídeo C.** Selecionar UUID terminado em0003, «Sintel». Repetir com C,
   observando o vídeo, parando-o e confirmando apenas após o Stop efetivo.
6. **Vídeo D.** Selecionar UUID terminado em0004, «Tears of Steel». Repetir
   com D, verificar que é conteúdo distinto e confirmar descrição/Stop.
7. **Fecho pessoal.** Fechar a janela pelo X e confirmar que desapareceu.
   O programa exige que o X tenha pedido fecho e depois verifica a retirada,
   worker de decode, feeder, fontes e janela. Ler os resultados finais.

O contador `presented` regista entregas do presenter à vista; não instrumenta
paintComponent nem mede FPS visível. A observação pessoal de conteúdo e
movimento na janela é indispensável, mesmo quando esse contador cresce.

Cada vídeo usa pelo menos30 imagens; podes observar mais até reconhecer o
conteúdo. Não é necessário ler o ficheiro até EOF: esta prova é de reprodução,
seleção e Stop; não substitui nem repete a prova integral de V-020-B. O log
indica expressamente se EOF foi atingido. Não iniciar outro vídeo antes da
instrução seguinte, para manter correlação entre as confirmações e as sessões.

Quando o ambiente permite, o roteiro guarda um PNG recortado à janela no
marcador VIDEO_READY. Manter a janela desobstruída. Uma restrição de captura
fica registada, sem criar imagem fictícia: o roteiro pessoal e a descrição do
conteúdo continuam obrigatórios. A captura automática, isoladamente, não é
aprovação humana ou G-GUI.

## Resultado e recursos

Cada execução cria um diretório novo em
`experiments/construction/013-video/test-manual-runs/`, sem sobrescrever runs.
Inclui report.json, manual.log, eventos JSONL, propriedades do ensaio, cópia do
auxiliar e capturas quando disponíveis. Guardar também resultados parciais.

No sucesso, conferir:

- GRAPHIC_SCRIPT_EXIT=0 e WRAPPER_EXIT=0;
- sete etapas verificadas e sete confirmações pessoais;
- descrições e sessões A/B/C/D com pelo menos30 imagens apresentadas;
- fontes abertas=fechadas, admissões=retiradas, zero comandos pendentes e
  feeder terminado;
- workerTerminated/viewClosed/shutdownComplete verdadeiros, sem decode ou
  buffers pendentes, fase CLOSED e janelas efetivamente disposed;
- `kind=human`, `manual_human_complete=true` e `G_GUI_satisfied=true`.

O campo Test_approval fica **pending** mesmo numa run humana completa. Depois
indicar operador e caminho REPORT para conferência/reapresentação de Test.
Revisão final Fillmore e integração continuam pendentes para DONE.

Se houver GUI_UNAVAILABLE ou execução headless, não houve prova gráfica.
Uma execução automática, mesmo com EDT/decoder reais, não substitui observar
a janela pessoalmente. Interrupção, recusa ou erro conservam relatório incompleto;
não editar as confirmações nem os hashes para o converter em sucesso.

App/UDP/assembler/tick de produção permanecem em IMP-023. O R17 histórico
continua sem causa estabelecida; esta prova não demonstra essa causa.

## Fecho posterior — 2026-12-01T15:16:14Z

[IMP-022 DONE](closure-walkthrough.md) após autorização de fecho, confirmação da
revisão Fillmore e integração local da versão. O manual original de Luis,
confirmação posterior separada e capturas/hashes permanecem intactos. As
instruções acima ficam como roteiro de repetição com portas controladas;
App/UDP/assembler/tick continuam para IMP-023.
