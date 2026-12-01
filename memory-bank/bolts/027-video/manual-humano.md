# IMP-021 — repetição pessoal de V-022

Luis concluiu pessoalmente as sete etapas e o utilizador aprovou Test.
[Relatório original](../../../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json) e
[aceitação posterior](../../../experiments/construction/027-video/test-acceptance-01/acceptance.json).
SHA-256 do relatório: `d1c14fd527a070f5e23cddcf741fe9ad25582e4fdd4a2c3dfd46ce66397a7103`.
Todas as respostas foram `sim`, exit0; nenhum original foi reescrito.
Revisão final de Waheed confirmada e integração local comprovada no [fecho](closure-walkthrough.md).

O roteiro abaixo continua disponível para repetição com o mesmo JAR, sem
recompilar o projeto. O ensaio automático de Codex é evidência separada da
execução pessoal de Luis.

Pré-requisitos: terminal interativo na raiz do repositório, Python3 e JDK21
completo (`java` e compilador). Tempo estimado: 5–10 minutos. Não exige root,
rede, media MJPEG, Maven, processos OTT ou portas disponíveis.

```bash
JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 python3 -B experiments/construction/027-video/test-manual-tools/run-checks.py --kind human --operator Luis
```

Usar o nome real do operador se for diferente. Se o JDK estiver noutro caminho,
ajustar `JAVA_HOME`. Aguardar cada pergunta e escrever exatamente `sim` ou `nao`;
não encaminhar respostas por pipe. Uma resposta inválida repete a pergunta.
Falha técnica, EOF, interrupção ou recusa deixam um relatório parcial preservado.
Cada execução cria um diretório novo em `experiments/construction/027-video/test-manual-runs/`.

O lançador Java21 compila apenas o pequeno roteiro auxiliar em memória e carrega
a biblioteca do JAR fixado. Os ficheiros `.jsh` são fragmentos de entrada desse
roteiro; nesta versão não são executados pelo JShell. A origem da classe é
conferida em cada etapa. Relógio, contexto e sink são controlados explicitamente.
Os bytes são vetores independentes; não há reprodução de vídeo ou integração
com App/player/scheduler. O chamador continua responsável por `advanceTime`
quando não chegam datagramas; `nextDeadline` não agenda trabalho sozinho.

JAR fixado: `experiments/construction/027-video/test-01/ott-streaming-1.0-SNAPSHOT.jar`.
SHA-256: `76c61122deef69387e4fcd111d33957ed1139146d0212a7295b48afd71620b96`.
O programa verifica também os hashes das 73 fontes Java/POM e dos auxiliares.
Uma divergência deve ser investigada; não atualizar hashes para contornar a falha.

1. **JDK/JAR/fontes.** Conferir Java21, o SHA acima e `SOURCE_HASHES_OK count=73`.
   Não existe confirmação de Test nesta etapa.
2. **Reordenação e imutabilidade.** O último fragmento chega primeiro:
   `offered=[] pending=[7]`. Após completar: `order=[7]`, comprimento1137,
   `bytesEqual=true immutableCopy=true`. SHA dos bytes:
   `38fb94c37f33b0300983687c92fdbcaa51632c8b01fc980065bbcf4ffd998b27`.
3. **Expiração sem novas entradas.** Só um fragmento aceite. Avançar o relógio
   controlado até D−1 mantém um ns; em D=250ms o chamador executa `advanceTime`.
   Conferir `acceptedPackets=1`, `pending=[] bytes=0 timeoutCount=1`,
   `nextDeadline=EMPTY offered=[]`. Não foi necessário novo `accept`.
4. **Ordenação e READY expirado.** Frame11 completo espera por10 incompleto;
   o tick expira10 e oferece apenas `[11]`. Num segundo caso, READY11 atinge o
   seu próprio prazo antes de10: `orderWaitExpired=1 pending=[10] offered=[]`,
   com10ms remanescentes. READY expirado nunca é salvo pela drenagem.
5. **Overflow e M→D→O.** C=2, admissão `[20,10]` ao mesmo instante, duplicado20
   e nova30: expulsar20, `pending=[10,30] bytes=2274 overflowCount=1`.
   A sequência não desempata, e o duplicado não renova a antiguidade.
   No segundo caso expirar10 e oferecer11 liberta espaço para12:
   `offered=[11] pending=[12] overflowCount=0`.
6. **Contexto confiado.** Rebind na mesma época: chamadas antigas dão
   `STALE_CONTEXT`, sem ler relógio ou alterar snapshot. Finais preservados:
   seq2=`FINALIZED`, seq1=`ALREADY_OFFERED`. Instalar explicitamente nova época
   permite seq0; `[1,0]` no log atravessa duas épocas, não é inversão numa época.
7. **512/MAX, recusa, reentrância e fecho.** Em MAX, limite inferior
   `9223372036854775296`; abaixo é `STALE_SEQUENCE`. Fecho deixa bytes0 e prazo
   vazio. Sink recusado: `attempts=1 refused=1 admitted=0 noRetry=true`.
   A reentrância mutante é um negativo deliberado: mesmo engolida pelo sink,
   termina `FAILED`, preserva o erro primário e oferece apenas `[10]`, bytes0.

As etapas2–7 terminam com `FA_SCRIPT_PASS stage=N`; todas devem passar. O
programa exige também exit0 e origem correta, rejeitando marcadores de falha.
No fim, conferir `WRAPPER_EXIT=0` e o `REPORT=.../report.json`. O relatório
pessoal válido tem `kind=human`, sete confirmações, `technical_complete=true`
e `manual_human_complete=true`. O campo `Test_approval` continua `pending`:
a aprovação é uma decisão posterior do utilizador.

Comunicar o operador e o caminho do relatório após a repetição. Preservar
qualquer execução parcial; não a apagar nem editar confirmações. A revisão
final de Waheed e a integração foram entretanto cumpridas no [fecho](closure-walkthrough.md).
