---
stage: implement
bolt: "029-core"
status: approved
created: "2026-12-05T16:36:26Z"
---
# IMP-025 — Implement aprovado

Em 8 de dezembro, Luis aprovou Implement e a série técnica V-025-B com
o JAR revisto. O manual pessoal fica na etapa Test.
[Relatório de Test](test-walkthrough.md)

## V-025-B com o JAR revisto — 7 de dezembro

As três repetições técnicas independentes passaram W1/W2/W3 no CORE 9.2.1
com o JAR normal aprovado. O tronco transportou uma cópia por fragmento
com os dois clientes ativos. C2 continuou após Stop de C1 e o último Stop
foi seguido pelo silêncio requerido nos três pontos. Sessões e processos
foram encerrados. Logs, capturas, análises e hashes das novas repetições
ficam em evidência separada. A lacuna canónica de 601 e as faltas históricas
de W2/W3 continuam sem causa confirmada.

O resultado técnico fica para revisão em Implement. G-CORE, manual humano,
aprovação de Test, revisão de Denji e integração continuam pendentes.
[Série, resultados e preservação](../../../experiments/construction/029-core/verify-cache-core-01/README.md)

## Correção da cache UDP para revisão — 7 de dezembro

A exceção ficou registada antes da edição. Em JDK21, o teste reproduziu
o descarte em `t=60 s` com apenas a injeção do relógio. A renovação agora
começa um segundo antes do TTL dos hosts ativos. O conjunto de endereços
e o prazo são publicados juntos. A falha de resolução conserva o prazo
original. Os controlos de IP, porto, renovação atrasada ou falhada e
remoção com resolução em curso passaram.

Os testes focados deram 16/0/0/0. `clean verify` em JDK21 deu 1740/0/0/0,
com 33 XML e um JAR normal identificado por SHA-256. A série W1/W2/W3
aguarda revisão do JAR com os critérios atuais. V-025-B continua
reprovado. G-CORE, manual, Test, Denji e integração ficam pendentes.
A lacuna canónica de 601 e as faltas W2/W3 continuam sem causa confirmada.
[Pacote de revisão](../../../experiments/construction/029-core/cache-refresh-correction-01/README.md)

## Retoma em CORE real — 7 de dezembro

Em Linux, a imagem, o contentor e o runtime gráfico de 014-core estavam
disponíveis. O contentor existente arrancou com CORE 9.2.1, os 13 hashes
do cenário conferiram e o coletor lançou cinco JVMs e três capturas
em sessões novas. A captura ocorreu no grafo original, com as janelas
de cliente no display X11 real.

As primeiras duas execuções expuseram erros do coletor. A validação
confundia a seleção de `routes` com o estado do forwarding e o registo
da janela colidia com o nome do evento. As correções estão nos auxiliares
autorizados. Os testes determinísticos preservam as guardas de contexto e
os 60 s de cada janela.

A terceira execução completou W1, mas a sequência 601 falta no tronco
e no ramo ativo. C2 recusou o único Play após W1 e a série foi interrompida.
O coletor passou a observar elegibilidade antes de Play dentro do orçamento
original de 20 s, continua a exigir `requested=true` e termina perante recusa.
Os 52 testes offline passaram. As execuções originais, PCAPs, hashes e fechos
ficaram arquivados.
[Evidência e diagnóstico](../../../experiments/construction/029-core/implement-linux-01/README.md)

O diagnóstico separado repetiu a lacuna 601 já na saída de S, com os
mesmos bytes nas 4 639 chaves alinhadas à entrada de R. Ambos os clientes
aceitaram Play e apresentaram vídeo nessa execução. A causa da lacuna
antes da saída de S e a causa da recusa anterior de C2 permanecem por
estabelecer. A regra de continuidade e o cabeçalho sem medições de
`metrics.csv` foram preservados.

Uma investigação separada confirmou que o JAR aprovado pode recusar o envio
UDP durante a expiração e reposição da cache de destino. O tempo observado
em torno da lacuna coincide com a fronteira de 60 s. Falta observar a
decisão de cache para a sequência 601 em S. Em C2, a recusa ocorreu entre
uma retirada e um anúncio da mesma ligação/época. O controlo demonstrou
recusa por ausência de catálogo ou métrica, sem iniciar ativação, e a
causa exata da ocorrência original continua em aberto.
[Controlos separados](../../../experiments/construction/029-core/diagnosis-separate-01/README.md) ·
[Instrumentação proposta para aprovação](../../../experiments/construction/029-core/diagnosis-separate-01/instrumentation-proposal.md)

Luis autorizou a instrumentação JFR apenas nos três ficheiros da proposta
da lacuna. Num JAR separado, os controlos JDK21 confirmaram a observação
da consulta de cache efetivamente usada por UDP e passaram os 19 testes
pertinentes. Em CORE, 601 foi atribuído, admitido e capturado na íntegra
em S e R. O diagnóstico fica inconclusivo para a lacuna. O ensaio
separado com o JAR aprovado completou W1, W2 e W3 e reprovou a continuidade
e a igualdade por chave. A ausência de 601 reapareceu em W1. C2 continuou
a apresentar vídeo após Stop de C1 e o último Stop foi seguido do
silêncio requerido. Estes resultados parciais não satisfazem V-025-B.
[Controlos, correlação e ensaio canónico](../../../experiments/construction/029-core/diagnosis-jfr-01/README.md)

A análise posterior localizou a lacuna 601 até à captura de ingresso
em R. Em W2, 1190/0 falta nas duas saídas, e a sequência 1297 falta
só na saída para C2. Em W3, 1788/2–8 falta entre a entrada em R e a
saída ativa para C2. Os 256 pedidos de ativação/renovação observados
têm ACK correlacionado. Os logs de sessões e controlo permitem delimitar
o contexto, sem atribuir causa ou descarte a um fragmento.
[Correlação dos arquivos](../../../experiments/construction/029-core/diagnosis-link-localization-01/README.md)

V-025-B fica registado como **reprovado** na repetição
`imp025-technical-04`. A investigação JFR em R, entretanto autorizada
em separado, observou os sete fragmentos de 601 no ingresso e na JVM
e registou `UNAUTHORIZED_UPSTREAM` após `EXPIRED` na consulta de cache
do upstream. O diagnóstico só atribui causa à ocorrência nova. Em
W2/W3 ficaram faltas sem causa observada.
[Diagnóstico em R](../../../experiments/construction/029-core/diagnosis-relay-jfr-01/README.md)

Implement, G-CORE e Test continuam pendentes. Luis fará o manual após
uma execução válida de V-025-B e antes de aprovar Test. Revisão final
de Denji e integração precedem o fecho.
[Decisão de estado](bolt.md#decisão-de-estado--7-de-dezembro)

Luis aceitou o diagnóstico instrumentado em R. Foi preparada a proposta
separada de renovação antecipada da cache UDP para hosts ativos, com
validação do IP e do porto e reprodução determinística no limite do
TTL. A alteração de produção aguarda aprovação. A série W1/W2/W3 fica
para depois da aprovação e validação da correção, com o JAR revisto e os
critérios atuais.
[Proposta de correção](../../../experiments/construction/029-core/cache-refresh-correction-proposal-01/README.md)

## Preparação offline inicial — 5 de dezembro

Plan e LOCAL-01/02 aprovados explicitamente. Ferramentas offline de preparação,
recolha e análise implementadas dentro da allowlist,sem Java/topologia/perfis/
infraestrutura alterados. Não se avançou para Test. A prova real afetada parou
antes de qualquer sessão/JVM/captura:docker ps no contexto desktop-linux falha
por inexistência do socket. O runtime temporário de014-core também está ausente.

## Structure Overview

O coletor usa o runtime aprovado e prefixos argv dos namespaces de uma sessão
CORE nova,preparada e confirmada pelo operador. Não instala nem inicia Docker,
não adivinha IDs/PIDs e não altera permissões/display/imagem. Os contadores por
ligação são derivados dos PCAPs,corroborados por deltas reais de frames/presented.
O analisador é independente do encoder Java e mantém os duplicados como erros.

## Completed Work

- [x] [measure-run.py](../../../experiments/scenario-1/tools/measure-run.py):staging
  de dados verificados com resolved_source,preflight limitado,cinco processos,
  três capturas,relógios/janelas/Stops,saídas explícitas e cleanup próprio.
- [x] [analyze-captures.py](../../../experiments/scenario-1/tools/analyze-captures.py):
  PCAP clássico Ethernet/SLL/SLL2/raw IPv4,OTT1,chaves/bytes,fronteiras fixas,
  perdas,Stop/poda,contadores PCAP e recusa de publicação sintética.
- [x] [test-analyzer.py](../../../experiments/scenario-1/tools/test-analyzer.py):49
  testes offline de parser/correlação/limites/fontes/saídas/cleanup. Fixtures de
  bytes literais próprios,não JPEGs/vídeo nem resultados CORE.
- [x] [golden bytes](../../../experiments/scenario-1/tools/fixtures/golden-ott1.hex)
  e [expectativas independentes](../../../experiments/scenario-1/tools/fixtures/golden-expected.json).
- [x] [Protocolo](../../../experiments/scenario-1/measurement-plan.md) e
  [manual preparado](../../../experiments/scenario-1/manual-instructions.md):
  procedimentos com dados reais a preencher,prazos/limites e sete confirmações.
- [x] metrics.csv criado apenas com o cabeçalho de docs09,zero medições.

## Resultados atuais e negativos

[Inventário](../../../experiments/construction/029-core/implement-01/test-inventory.json):
última execução offline49 testes,zero falhas/erros,OK. Não são1736testes Java
novos,nem V-025-B/G-CORE. Os logs anteriores permanecem sem sobrescrita:
28/2falhas;43/1falha+1erro;43/1falha;43/0;44/0;48/0;49/0.
Primeiro negativo:expectativas de diagnóstico/retorno ajustadas à API que devolve
INCONCLUSIVE em path inválida,sem enfraquecer a rejeição. Segundo:diretório
config explicitamente criado,pipe stdout fechado e PID só declarado terminado
quando start-time foi verificado (a ausência de /proc no Mac não é prova de fim).
Terceiro:expectativa de path canónica corrigida para alias /var→/private/var.
Logs/contagens preservados;as fontes exatas de cada tentativa negativa não foram
arquivadas individualmente. Código atual e hashes permitem repetir os testes atuais.

[Diagnóstico real do ambiente](../../../experiments/construction/029-core/implement-01/environment-readonly.json).
Nenhum processo CORE/Java/tcpdump foi iniciado nesta retoma. Os pequenos processos
Python dos testes de pipe/cleanup terminaram;nenhuma prova física CORE foi simulada
como real. Não foi feita cópia dos media para runtime nem publicada linha métrica.

## Key Decisions

- LOCAL-01/02 aprovadas:mesmos binários completos por SHA,origem efetiva registada;
  contadores PCAP nunca apresentados como contadores internos independentes.
- Três repetições,60s e meta7s permanecem aceites;7s não é SLA do enunciado.
- GrantRevision pode avançar por renovação saudável;consumidor,stream,epoch e
  autoridade continuam estáveis. Não se exigiu congelar uma revisão de lease.
- Clock mapping tem tolerância instrumental5ms;silêncio é verificado até ao cutoff
  conservador anterior a SIGINT,com flush separado. Não ignorar reaparecimento
  de tráfego posterior aos10s mínimos de ausência.
- A análise CLI Linux é processo separado com cap256MiB,para não impor esse
  limite ao espaço de endereços das JVMs. Sem dependências runtime novas.
- A sessão CORE foi criada externamente:remoção posterior depende de prova do
  operador;coletor não a declara removida por inferência nem apaga sessão alheia.

## Deviations from Plan e limitações

Sem alteração de âmbito. V-025-B real não pôde ser exercitado porque falta o
ambiente;capturas,integração real e três repetições permanecem por executar.
Prefixos/versão/imagem/JDK gráfico efetivos terão de ser verificados no CORE.
O analisador não suporta PCAPNG;coletor pede PCAP clássico tcpdump e interrompe
outro formato. Qdisc netem é conservadoramente recusado pelo preflight atual;
não se altera rede para contornar essa recusa. Remoção da sessão é externa.
Nenhuma conclusão de performance,multiplicidade real,poda real ou GUI é alegada.

## Dependencies Added

Nenhuma dependência Java/runtime,instalação,CI,linter ou cobertura percentual.
Python standard library é ferramenta offline de experiência. ADR-026 preservada.

## Developer Notes / checkpoint

G-CORE,V-025-B integral,manual humano antes de aprovar Test,revisão final Denji e
integração pendentes. Conferir os critériosA+B antes de fechar TASK-025;Luis emA
não é revisão Denji deB. Implement permanece para revisão/aceitação;stages_completed
contém apenasPlan. Sem staging,commits,push,uploads ou fecho.
[Pacote e preservação](../../../experiments/construction/029-core/implement-01/README.md).

Conferência final acrescentou casos de baseline semPlay,cronologia deStop inválida
e publicação atómica deCSV que preserva bytes anteriores. São49casos offline,
sem nova execução real. Baseline,Play e warm-up têm marcadores próprios emevents.csv.

A análise exige output novo e recusa sobrescrever resultados positivos ou negativos;
o caso adicional conserva os bytes do relatório anterior. Última execução49/0/0.
