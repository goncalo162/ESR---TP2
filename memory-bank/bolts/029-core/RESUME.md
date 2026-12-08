# RESUME — IMP-025 / 029-core / TASK-025 parte B

## Fecho — 8 de dezembro

O 029-core foi concluído. IMP-025 e TASK-025 ficam DONE após parecer
final de Denji e integração em `main` local. O próximo bolt elegível é
015-core, que permanece planeado.
[Fecho e verificação](closure-walkthrough.md)

## Test — 8 de dezembro

Luis aprovou Test, V-025-B e G-CORE após o ensaio pessoal
`imp025-manual-20261208T001420120634Z`. As sete respostas, a análise de
capturas e a remoção da sessão estão associadas. A revisão final de Denji
e a integração da versão revista seguiram-se a esta aprovação.
[Relatório de Test](test-walkthrough.md) · [Pacote para Denji](closure-review.md)

## Retoma em Linux — 7 de dezembro

No fim de 7 de dezembro, o 029-core aguardava revisão de Implement.
As três novas repetições técnicas de V-025-B passaram W1/W2/W3 no CORE
com o JAR normal revisto. G-CORE e Test continuam pendentes. Luis fará o
manual antes de aprovar Test. Revisão de Denji e integração precedem o fecho.
[Série técnica com o JAR revisto](../../../experiments/construction/029-core/verify-cache-core-01/README.md)

**Histórico.** V-025-B reprovou em
`imp025-technical-04` após completar W1/W2/W3 com o JAR aprovado.
A correlação, os resultados parciais e os negativos estão arquivados.
Luis aceitou o diagnóstico da ocorrência instrumentada de 601 em R
e autorizou a correção da cache de origem nos dois caminhos Java
registados. As faltas canónicas de 601 e de W2/W3 mantêm causas por confirmar.
[Reprodução negativa, regressão e JAR normal](../../../experiments/construction/029-core/cache-refresh-correction-01/README.md)
[Decisão e evidência](bolt.md#decisão-de-estado--7-de-dezembro)

O ponto de retoma abaixo descreve o estado anterior no Mac. Em Linux foi
possível reutilizar a imagem, o contentor, o volume e o JDK gráfico do
014-core. As três execuções técnicas negativas, o diagnóstico de captura
e os resultados atuais estão registados no walkthrough. Implement continua
aberto. As autorizações de Test, fecho e publicação continuam pendentes.
[Estado e evidência atuais](implementation-walkthrough.md)

## Base e estado

Base operacional: `8f88fd2a7179ad818198c94b1f7ece722c5bbaeb`, ramo `main`.
O utilizador pediu um commit WIP local, sem push. Conferir HEAD, git status,
allowlist e hashes antes de continuar. Não fazer checkout/reset/restauro que
possa perder trabalho local ou evidência.

Plan aprovado, incluindo LOCAL-01/02. A preparação offline foi aceite, mas
**Implement continua aberto até verificar a integração real do coletor**.
`stages_completed` contém apenas Plan. Test não está autorizado nem aprovado.
G-CORE, V-025-B integral, manual humano antes de aprovar Test, revisão final de
Denji e integração continuam pendentes. Bolt `in-progress`,
`current_stage: implement`, `completed: null`; história 005 `planned`, sem
`implemented=true`. TASK-025 e unidade 006 continuam em progresso.
Só conferir os critérios das partes A e B permite propor o fecho do pai.

## Trabalho realizado

[Plano](implementation-plan.md), [walkthrough](implementation-walkthrough.md),
[protocolo](../../../experiments/scenario-1/measurement-plan.md) e
[manual preparado](../../../experiments/scenario-1/manual-instructions.md).

Coletor Python, analisador PCAP/OTT1 independente, fixtures golden e testes em
`experiments/scenario-1/tools/`. Capturas canónicas em R: SR em eth0/in, RC1 em
eth2/out e RC2 em eth1/out. Mesma A e época nos dois clientes; correlação por
(stream, session, frame, index) e bytes, sem interseção que esconda faltas interiores.
Três repetições, janelas estáveis de 60 s e warm-up separado. Meta operacional de
poda ≤7 s, que não é um SLA do enunciado. Contadores derivados dos PCAPs,
corroborados por deltas reais de `video`, nunca apresentados como contadores
internos independentes. `metrics.csv` contém só o cabeçalho: zero medições.

## Verificações realmente executadas

Última execução: **49 testes offline Python, zero falhas e erros**.
[Log](../../../experiments/construction/029-core/implement-01/analyzer-tests-08.log) e
[inventário](../../../experiments/construction/029-core/implement-01/test-inventory.json).
São casos sintéticos e pequenos processos Python para verificar pipes/saídas;
não são testes Java, CORE, GUI ou manual humano. Não se executou Maven nesta parte.
V-ADD passou com zero erros; o WIP tem relatório próprio.

Negativos preservados: 28 testes/2 falhas; 43/1 falha+1 erro; 43/1 falha.
Verdes posteriores: 43/0, 44/0, 48/0 e 49/0. As fontes exatas de cada tentativa
negativa não foram arquivadas individualmente. As correções incluíram fecho do
pipe stdout e recusa de declarar um PID terminado sem start-time verificável.
A ausência de `/proc` no Mac não é prova de terminação física no CORE.
Os negativos do 014-core, a primeira recusa de Play em C1 sem causa estabelecida
e as limitações do JDK gráfico permanecem intactos.

## Bloqueio do ambiente e candidatos Linux

Docker Desktop foi aberto por autorização e o daemon respondeu em `desktop-linux`.
Não existe contentor CORE nem candidata CORE entre as oito imagens locais
inspecionadas; cache de build Docker: zero. Nenhum volume CORE identificado entre
21 nomes/labels. Não foram lidos dados internos das bases de dados alheias.
O runtime temporário do 014-core está ausente. As ferramentas X11 existem no host,
mas o JDK/libXtst encontrados são Mach-O macOS, não substitutos Linux.

Não se iniciou sessão CORE, JVM OTT ou tcpdump neste incremento. Na verificação
WIP não havia processos ativos do experimento; não foi necessário terminar nenhum.
O Docker Desktop partilhado ficou aberto, sem alterar contentores alheios.

**O utilizador autorizou os dois candidatos Linux para execução posterior, mas
NÃO foram descarregados nem preparados.** A interrupção atual suspende a execução.
Só foram obtidos metadados e checksums oficiais.
[Registo da autorização atual](../../../experiments/construction/029-core/wip-01/linux-candidates-authorization.json).

- Temurin HotSpot 21.0.13.1+2, JDK completo Linux x64, 207869899 bytes:
  SHA-256 `bb8a93f9ae6e7a693b2b721e85dbeff26ae1a77447985a8d7afcdd9c7cf6222e`.
- Ubuntu Jammy security, `libxtst6_1.2.3-1ubuntu0.22.04.1_amd64.deb`, 13436 bytes:
  SHA-256 `1cda20d06d364fbe534755cfbe60e387fcecac537e7ab5b8c7a9e83bffd911f8`.

Os registos do 014-core não guardaram origem/hash exatos do JDK/libXtst.
Os candidatos são reposição compatível, sem identidade binária histórica provada.
[URLs e preparação](../../../experiments/construction/029-core/linux-artifacts-01/download-proposal.md),
[proveniência](../../../experiments/construction/029-core/linux-artifacts-01/historical-provenance.md),
[roteiro do ambiente](../../../experiments/construction/029-core/environment-resume-01/resume-roadmap.md).

Os textos «aguarda autorização» nesses snapshots são anteriores à confirmação
registada na mensagem WIP. Não reescrever os originais. A autorização dos dois
arquivos não autoriza imagem/contentor CORE, build/pull, outras bibliotecas ou
alterações globais de X11. A sua reposição continua separada.

## Próximos comandos — apenas depois de retomar

```bash
git status --short
git log -1 --format='%H %s'
python3 -B scripts/validate-planning.py
bash -n experiments/construction/029-core/linux-artifacts-01/prepare-linux-artifacts.sh
```

Conferir a [allowlist WIP](../../../experiments/construction/029-core/wip-01/allowlist.txt)
e o [manifesto WIP](../../../experiments/construction/029-core/wip-01/manifest.json).
Sem mudança de código não é necessário repetir os 49 testes. Se houver adaptação,
repetir em log novo, preservando todos os negativos:

```bash
python3 -B experiments/scenario-1/tools/test-analyzer.py
```

Depois de o responsável retomar a execução, a autorização registada permite
preparar os dois arquivos fixos, se âmbito e hashes continuarem iguais:

```bash
bash experiments/construction/029-core/linux-artifacts-01/prepare-linux-artifacts.sh --authorized
```

Não executar agora ou por timer. O script descarrega/confere/extrai apenas para
uma pasta nova em `CORE/volume/ott/imp025-linux-XXXXXXXX`. Não executa binários
Linux no Mac, não instala pacotes globais e não resolve a falta de imagem/contentor.
Intervenções CORE/X11 e novos downloads precisam da autorização separada descrita
na proposta. Não alterar originais, hashes ou usar binários macOS como substitutos.

Quando houver ambiente real autorizado, retomar o roteiro e o preflight com versões,
volumes, display e namespaces efetivos. Executar só a prova técnica autorizada se
tudo conferir. Guardar cada negativo e parar a prova afetada perante divergência
ou captura inválida. Reapresentar Implement antes de Test. Manual humano, Denji
e integração não são presumidos de checks automáticos ou da aceitação histórica A.

## WIP e transferência

Mensagem: `wip(core): preservar IMP-025 e ponto de retoma do 029-core`.
Só entram documentos, ferramentas e evidência desta allowlist. Excluem-se target/,
binários temporários, caches, media/JAR duplicados, Java/infraestrutura, dados
alheios e qualquer fecho. [Evidência WIP](../../../experiments/construction/029-core/wip-01/README.md).

O commit só existe neste computador, sem push. Quem continuar noutro terá de
receber o trabalho posteriormente, por meio a autorizar. Um clone/pull remoto
não garante este WIP. Não foi criado bundle, push ou upload por inferência.
Nenhum outro IMP foi iniciado.
