# IMP-025 — retoma técnica em Linux

Em 7 de dezembro, o daemon Docker respondeu em Linux x86_64. O contentor
existente `core` estava parado e tinha a mesma imagem registada no 014-core,
`sha256:49c19ecb30465722e5b6974d4e4a3297bee317de2320a8ee2f0007e42853ddc8`.
Foi arrancado esse contentor e confirmada a versão CORE 9.2.1. O JDK 21.0.13.1
gráfico e a biblioteca X11 do volume anterior estavam presentes. As dependências
de AWT resolveram na imagem e os clientes deram `GUI_READY` no display real.
Os dois candidatos Linux autorizados para reposição ficaram por descarregar
porque os recursos existentes serviram. Esta retoma usou as montagens
existentes e um ficheiro de autenticação X11 temporário.
[Imagem](image-inspect.json) · [AWT](awt-ldd.log) · [Staging](stage.json)

O XML, os perfis, o JAR aprovado e os binários completos A/B foram copiados
para uma nova pasta do volume. Os 13 hashes conferiram. Cada papel entra
na rede do nó via `nsenter --net`, com o alvo obtido da sessão recém-criada
e verificado também via `vcmd`. O coletor partilha com as JVMs os namespaces
de PID e de tempo. BOOT e S partilham a rede de Servidor. Nenhuma sessão
anterior foi reutilizada.
[Sessão inicial](core-session-runtime.json) · [Identidades](namespace-verification.json)

## Primeira execução e correção

A execução `imp025-technical-01` iniciou cinco JVMs e três capturas. C1
obteve `requested=true`, autoridade válida e um frame apresentado. R
registou o `ACTIVATE` de C1, o `ACTIVATE_ACK` de S e três vizinhos
`ACTIVE`. A execução saiu inconclusiva antes de W1. O coletor exigia
`ROUTE state=ACTIVE`, mas `routes` mostrava `snapshotOnly=true`, seleção
de S e candidato com custo finito, `expired=false` e `state=INACTIVE`.
`RoutingTable.project` produz esta projeção de seleção. `RoutingService.publish`
publica o forwarding separadamente e a CLI `routes` lista a seleção.
[Resultado](../../../scenario-1/runs/imp025-technical-01/manifest.json) ·
[Terminal de R](../../../scenario-1/runs/imp025-technical-01/logs/R.log) ·
[Terminal de C1](../../../scenario-1/runs/imp025-technical-01/logs/C1.log)

O coletor passou a validar o candidato `[S, R]` não expirado e com custo
finito, a seleção da sessão TCP de S atualmente ativa e a igualdade da época
com a de reprodução. A autoridade válida, a sessão/época/caminho estáveis e
a correlação de PCAPs por chave e bytes continuam exigidas. O teste
determinístico reproduz o erro no coletor anterior e verifica também a
rejeição de outra sessão, época, caminho, autoridade inválida ou candidato
expirado. Foram executados 50 testes offline com zero falhas.
[Negativo determinístico](relay-selection-regression-before.log) ·
[Suite offline intermédia](analyzer-tests.log) · [Hashes intermédios](tools-current.sha256)

O PCAP curto de RC1 no primeiro ensaio ficou vazio após a interrupção.
Um controlo de captura separado, após o fecho das cinco JVMs, enviou três
datagramas marcados sem payload OTT. Os três chegaram à escuta em C1 e foram
capturados por `eth2 -Q out` em R e `eth0 -Q in` em C1, sem drops. A
captura paralela de diagnóstico em modo imediato também guardou os três.
Isto confirma a direção do observador para o controlo. O PCAP curto
continua inconclusivo para tráfego OTT e o controlo fica fora de V-025-B.
[Capturas de diagnóstico](direction-diagnostic/) · [Receção](direction-receiver.log)

Os cinco processos da execução original terminaram com código Java e wrapper
zero, os PIDs desapareceram, as portas OTT ficaram livres e a sessão CORE
foi removida. A execução original e os hashes foram preservados.
[Cleanup](../../../scenario-1/runs/imp025-technical-01/cleanup.json) ·
[Sessões após remoção](session-01-after.json) · [Verificação de hashes](run-01-sha256.log)

## Segundo negativo

`imp025-technical-02` passou a validação de contexto e completou os 10 s
de aquecimento após a apresentação de vídeo em C1. Antes de W1, o coletor
falhou com `Run.event() got multiple values for argument 'name'`. O parâmetro
posicional do evento colidia com o nome da janela nos seus detalhes. A
correção altera só o nome do parâmetro. O teste com relógio controlado
reproduz a colisão sem a correção e verifica os marcadores de início e fim
da janela de 60 s após a correção. A suite atual tem 51 testes e zero falhas.
Os PCAPs interrompidos, a saída e o fecho de todos os recursos próprios
ficaram registados. W1, W2 e W3 continuam ausentes desta execução.
[Manifesto negativo](../../../scenario-1/runs/imp025-technical-02/manifest.json) ·
[Saída do coletor](session-02/collector.log) · [Fecho](session-02/close-observed.json) ·
[Regressão antes](window-marker-regression-before.log) · [Suite atual](analyzer-tests-final.log) ·
[Hashes atuais](tools-final.sha256)

## Terceira execução e verificação de elegibilidade

`imp025-technical-03` completou W1, com C1 a apresentar mais 599 frames.
Na janela alinhada, ambas as capturas ativas têm as mesmas 4 647 chaves e
bytes OTT1, uma cópia por chave observada. O ramo de C2 ficou vazio.
A sequência 601 falta no interior, tanto em SR como em RC1, embora as
estatísticas reportem zero drops de kernel e interface. A análise conserva
essa falta como erro. Como SR é a entrada no Router1, estes dados não
localizam o desaparecimento antes desse ponto.
[Análise parcial](partial-analysis-03/analysis.json) · [Fronteiras e sequência em falta](partial-w1-03.json)

C2 respondeu `requested=false` ao único Play, após um `STREAM_WITHDRAW`
de A e antes do anúncio seguinte observado no log. Este ordenamento não
identifica de forma atómica a condição que fez `StreamingClient.play`
recusar. A execução terminou sem W2/W3 e sem repetir Play. O coletor passou a
observar a elegibilidade em `routes` antes de enviar o pedido, reutilizando
os 20 s de admissão para a espera, resposta e frames. O teste controlado
cobre ausência de elegibilidade até ao prazo, recusa após observação
e pedido aceite. A suite atual tem 52 testes e zero falhas.
[Manifesto negativo](../../../scenario-1/runs/imp025-technical-03/manifest.json) ·
[Terminal de C2](../../../scenario-1/runs/imp025-technical-03/logs/C2.log) ·
[Suite atual](analyzer-tests-with-eligibility.log) · [Hashes atuais](tools-with-eligibility.sha256)

## Controlo da saída da fonte

A sessão separada `imp025-diagnosis-04` comparou a saída `eth0 -Q out` em
S com a entrada `eth0 -Q in` em R. Manteve o JAR, a topologia e a janela
de 60 s. Ambos os clientes aceitaram o único Play e apresentaram vídeo na
mesma época. As duas capturas tiveram 6 406 registos e zero drops de kernel.
No interior alinhado, as 4 639 chaves e hashes coincidiram. A sequência 601
voltou a faltar nos dois pontos, incluindo a saída de S. A comparação com
o conteúdo A confirmou que as sequências 600 e 602 carregaram os frames
100 e 102 do segundo ciclo e que o frame 101 foi observado no primeiro
ciclo. A medição localiza a falta no máximo até à saída observada de S.
A decisão entre admissão, fragmentação, envio ou outra causa a montante
continua sem prova.
[Comparação das capturas](diagnosis-04-comparison.json) ·
[Amostras do conteúdo](source-samples-04.json) ·
[Diagnóstico bruto](imp025-diagnosis-04/diagnostic.json)

O controlo não entra na série de V-025-B. A lacuna reproduzida impede
aceitar a regra de continuidade no intervalo de sequência. O coletor
mantém a rejeição e `metrics.csv` continua só com o cabeçalho. Investigar
a próxima ocorrência correlacionando a sequência na atribuição pelo
produtor, a resposta de admissão e descartes do forwarder, e o resultado
do envio UDP na origem. A CLI do JAR fixado não publica esses três pontos
por sequência. Qualquer instrumentação Java exige proposta e autorização
prévias. A causa da recusa da terceira execução também permanece por
estabelecer.

As sessões criadas foram removidas. A inspeção final registou zero
processos da aplicação ou de captura e o contentor voltou ao estado
`exited`. Foram preservados os originais e os hashes de cada execução.
[Sessões finais](final-core-sessions.json) · [Processos](final-owned-processes.json) ·
[Contentor](final-core-container-state.log)
