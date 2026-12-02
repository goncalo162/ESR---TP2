# IMP-023 / TASK-020-C — complemento humano do produtor

Estado: **preparado, execução pessoal pendente**. A reconciliação foi aprovada;
não foi aprovada a execução deste complemento nem a revisão Denji/Test global.
O auxiliar técnico passou uma execução automática e quatro controlos de protocolo;
nenhum deles conta como confirmação pessoal. I23/G-GUI Luis9/9 permanece aprovado.

## Comando para Luis

Na raiz do repositório, num terminal interativo; não é necessário display:

```bash
JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 python3 -B experiments/construction/028-video/producer-manual-tools/run-checks.py --kind human --operator Luis
```

Tempo previsto: 4–8 minutos para ler as saídas. Esperar cada pergunta e responder
exatamente `sim` ou `nao`, sem pipe. Usar o nome real se o operador for outro.
Cada execução cria um diretório novo `producer-manual-runs/<UTC>-<id>/` e conserva
entradas, compilação do auxiliar, eventos, fixtures, resultados e cleanup.
No fim indicar o caminho `REPORT=.../report.json`, também em caso de falha.
Não repetir até obter verde: conservar a primeira falha para diagnóstico.

## Artefacto e fronteira observada

Usa exclusivamente `StreamingServer` e `VideoSource` do JAR aprovado:
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
São verificados os hashes das 79 fontes/POM e do auxiliar; a origem da classe
`StreamingServer` tem de ser esse JAR. `javac21` compila apenas o auxiliar num
diretório da run. Não se executa Maven nem se reconstrói o projeto/JAR.

Os contratos públicos foram conferidos por `javap -public` e nos fontes:
`SourcePlan`, `SourceOpener`, `SourceHandle`, `prepare`, `localSourceBinding`,
`LocalSourceAccess`, `OwnerAccess`, `FramePort`, `metrics`, `ShutdownBudget`
e `TerminationStatus`. Não há reflexão privada, acesso package-private,
alteração de bibliotecas ou fabrico de `VideoSource.Frame`.

| Componente | Natureza do ensaio |
| --- | --- |
| Leitor/produtor | Implementações reais do JAR fixado; threads reais do produtor. |
| Fixtures | Dois ficheiros MJPEG sintéticos válidos, gerados com JPEGs 2×2 distintos: A com 4 cores, loop; B com 2 cores, sem loop; ambos 10 FPS. Não são os quatro conteúdos aprovados. |
| Cursor | `Frame.index/prefixOffset` do leitor real e SHA de cada JPEG, comparados com a ordem dos bytes escritos nas fixtures. |
| Relógio | `LongSupplier` controlado: inicia em 1 s e só avança nos passos. Fica parado enquanto o operador lê/confirma. Não mede jitter, throughput ou cadência de rede real. |
| Owner/procura | Executor explícito de uma thread/fila64; `SourceDemand`, Session, confirmação e lease de 60 s lógicos controlados. Não é RoutingService/overlay real. |
| Portos | `SourceOpener` envolve handles reais e regista leituras/fechos; `FramePort` verifica seq/time/hash e devolve ADMITTED apenas localmente. |
| Portas de rede | Nenhuma é aberta. 19001/19002 aparecem apenas no Endpoint da Session controlada; não são listeners nem ligações. Não há TCP/UDP neste complemento. |
| Observação | Até 3 s reais por predicado; janela estacionária de150 ms após ofertas/owner barrier; watchdog15 s por etapa. Falhas não são convertidas em sucesso. |
| Limites | 64 ofertas, 512 eventos, fila owner64. Não se alteram os limites ou deadlines da produção. |
| Cleanup | Tempo passa a decorrer realmente, ancorado no último instante lógico; um único orçamento2 s partilhado pelo produtor e owner. Sem reiniciar prazo. |

## Seis etapas pessoais

Antes de cada confirmação, ler `source_read`, `frame_offer`, `availability`,
`source_close` e `OBSERVED`. `frameSeq/timestampNanos` são do produtor;
`index/prefixOffset` pertencem ao leitor. Os hashes ligam as duas fronteiras.

1. **Qualificação.** A preparação negativa usa A válida e um path inexistente.
   A tem de fechar (`CLOSED`), B fica `NOT_OPENED`; nenhum binding/oferta ocorre.
   Depois, duas fontes válidas são preparadas e retêm um frame cada. Esperado:
   leituras A/B=1/1, ofertas=0/0, `metrics.readFrames=0`. Este contador do produtor
   não inclui as leituras iniciais feitas pela preparação; os wrappers incluem.
   A origem inexistente é um negativo esperado, identificado separadamente.
2. **Ausência de procura.** Ligar o produtor ao owner controlado, sem confirmação
   de procura. Avançar 3 s lógicos: leituras continuam1/1 e ofertas0/0. Os dois
   primeiros frames retidos são permitidos; não devem aparecer novas leituras.
3. **Cadência e cursor inicial.** Admitir confirmação de A. Primeiro JPEG retido:
   seq0/time0, sem releitura. Só após avançar100 ms chega o segundo JPEG:
   seq1/time100000000. Leituras A/B=2/1, ofertas=2/0. Os hashes dos JPEGs diferem.
4. **Pausa e retoma.** Retirar a procura e avançar5 s: nenhuma nova leitura ou
   oferta. Ver `pause_observed` no log completo. Retomar: terceiro JPEG original,
   index2, seq2/time200000000, uma oferta enquanto o relógio permanece parado.
   Só com mais100 ms vem index3/seq3/time300000000. A pausa não reinicia o cursor,
   a sequência ou a timeline, nem tenta emitir todos os períodos perdidos.
5. **Loop, EOF e atraso ativo.** A reabre após o quarto JPEG; seq4 usa novamente
   o hash do primeiro JPEG e timestamp400000000. B recebe exatamente2 ofertas,
   depois chega a EOF e publica `available=false` no owner; A continua disponível.
   A continua até seq9/time900000000, com2 loops e1 EOF agregado. Um salto ativo
   de40 períodos produz apenas uma oferta e a seguinte exige novo gap100 ms.
   Esperado final: ofertas A/B=10/2, leituras=12/3 (incluem EOFs), sem erro de fonte.
6. **Cleanup físico.** `producerComplete=true`, `coordinatorStopped=true`,
   `workersAlive=0`, `ownerTerminated=true`, todos os handles terminados.
   O handle atual de A deve acabar `CLOSED`, incluindo o substituto após loop.
   Handles que chegaram a EOF podem conservar `END`, conforme o contrato aprovado;
   não se alteram artificialmente para CLOSED. Invocações repetidas de close são
   registadas, inclusive duas no handle B; não se alegam fechos físicos duplicados.
   Por fim, JVM do auxiliar com exit0, sem kill. Os ficheiros gerados ficam como
   evidência; não são recursos em execução nem devem ser apagados.

Um positivo pessoal exige seis confirmações, `technical_complete=true`,
`manual_human_complete=true`, `wrapper_exit=0` e cleanup completo. O wrapper
recusa respostas vazias/concatenadas e não transforma falha/EOF do protocolo em
passagem de etapa. Mesmo um resultado positivo deixa aprovação global de Test,
TASK-020/LOCAL-01 e revisão Denji pendentes de conferência explícita.

## Reutilização e revisão

Não se repete a GUI: [I23/G-GUI aprovado](../../../experiments/construction/028-video/test-03/human-acceptance-01/README.md)
já cobre os quatro conteúdos, TCP/UDP reais, Play/Stop, partilha/isolamento,
continuidade, recuperação e fecho integrado. A/B mantêm a evidência de media e
leitura integral, com as exceções/limitações pessoais originais preservadas.
Este complemento não substitui esses conteúdos por fixtures nem alega rede real.
Não se exige repetição pessoal de todas as corridas/valores extremos P01–P20;
os oráculos automatizados históricos continuam a suportar essas fronteiras.

[Pacote Denji](../../../experiments/construction/028-video/test-03/denji-review-01/README.md):
versão, hashes, fontes congeladas, diffs desde9cabc12 e Q-C-59. Preparado para
revisão técnica; a aprovação final do revisor não está registada e o resultado
pessoal deste complemento terá de ser anexado posteriormente, sem reescrever
os relatórios originais. Waheed e integração da versão IMP-023 continuam para DONE.
Recusa original e R17 sem causa exata estabelecida. Sem produção, fecho, commits,
push, outro IMP ou novos gates externos.
