# Repetição pessoal de V-035

Executa na raiz do repositório, num terminal interativo Linux com Python 3,
JDK21 (`java` e `javac`), `ss` e acesso ao `/proc` dos teus próprios processos.
O roteiro leva cerca de cinco minutos, incluindo inspeção. Usa portas livres em
localhost e as duas pequenas fixtures JPEG arquivadas, usadas só para carregar
o perfil SERVER. Cada nó é uma JVM separada com o `OverlayNode` ou
`BootstrapServer` do JAR aprovado. O observador reutiliza as APIs públicas e os
transportes reais do projeto. O ensaio verifica o plano de controlo, sem
reprodução de media.

```bash
python3 -B experiments/construction/036-overlay/test-manual-tools/run-checks.py --kind human --operator Luis
```

Substitui `Luis` pelo nome de quem efetivamente executar o roteiro. O JAR é
selecionado pelo [manifesto fixado](../test-01/fixed-artifact.json). O programa
imprime o diretório `EVIDENCE` e os caminhos das observações. Em cada pergunta,
inspeciona primeiro o resultado e escreve `sim` ou `nao`. `nao`, EOF ou erro
registam uma execução falhada e desencadeiam o cleanup dos próprios processos.
O ficheiro `actions.json` regista os PIDs e sinais. O auxiliar suspende brevemente
apenas a JVM de destino que lançou, até C iniciar a reparação local, e retoma-a
logo após esse evento. Isso torna inequívoco quem iniciou a ligação.

1. **Versão.** Confere JDK21, manifesto de 79 hashes e SHA-256 do JAR
   `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`.
2. **Losango, arranque.** Em `01-initial.json`, S e C têm R1/R2 ACTIVE e cache
   vazia. Confirma a saída 0 de BOOT antes de qualquer morte.
3. **Losango, primeira perda.** Após SIGKILL de R1, consulta
   `02-between-deaths.json`. C tem só R2 e um `DiscoveryAccepted` com S em
   `availableCandidateIds`. O `lostConnectionId` corresponde ao Down de R1,
   o `source.connectionId` coincide com o de R2, e `queryStartedNanos` é
   posterior a `lossAtNanos`. A prova AVAILABLE partilha geração e início da
   consulta. R2 permanece vivo e não há nova ligação C–S nesta etapa.
4. **Losango, reparação.** Após SIGKILL de R2, `04-repaired.json` mostra o
   `RepairStarted` de C depois da segunda perda e a seleção da prova guardada,
   dentro dos 60 s originais. Verifica C–S ACTIVE nos dois sentidos, os PIDs e
   instâncias originais e um TCP físico em `repaired-physical-tcp.json`.
5. **Losango, fecho.** Confere os códigos de saída em `result.json`: BOOT, C e S
   saem 0, R1 e R2 saem -9. Leitores terminados e portas TCP reutilizáveis.
6. **Assimétrico, arranque.** S–R1 saudável, R1 ligado também a R2/R3 e C ligado
   aos dois relays. Caches iniciais vazias e bootstrap parado.
7. **Assimétrico, primeira perda.** Após SIGKILL de R2, C aceita R1 via R3.
   Confere a correlação de sessão, perda, tempos e prova `AVAILABLE` em
   `02-between-deaths.json`. O ficheiro `03-before-second-death.json` regista a
   prova imediatamente antes da segunda morte e a ausência de reparação
   prematura. R1 manteve S/R3 ACTIVE e não aprendeu C.
8. **Assimétrico, reparação.** Após SIGKILL de R3, verifica `RepairStarted` de C
   em isolamento e um único TCP C–R1. Em `04-repaired.json`, compara a sessão
   S–R1 de ambos os lados com `01-initial.json`. Deve manter os `connectionId`,
   sem Down dessa sessão. O TCP saudável também está em
   `healthy-physical-tcp.json`.
9. **Assimétrico, fecho.** S, R1 e C terminam com código 0, os dois relays mortos
   com -9, BOOT com 0. Confirma o fim dos leitores e a reutilização das portas.

O auxiliar volta a capturar a prova antes da segunda morte, pelo que a inspeção
interativa pode demorar. Se faltar uma aceitação correlacionada com o alvo
AVAILABLE, a execução falha em vez de passar à segunda perda. No final, indica
`REPORT=.../report.json` e o resultado observado para revisão de Test. A execução
`--kind automatic` tem um diretório próprio e não preenche as confirmações pessoais.
