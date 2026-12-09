# Progresso do projeto

## IMP-030 / 017-entrega — Artigo ampliado para revisão (9 de dezembro de 2026)

A pedido de Luis, a descrição da implementação foi desenvolvida e
o artigo passou a 12 páginas, com diagramas de ativação e vídeo,
gráficos de D22 e W2 e secção de extensões ao enunciado. Os gráficos
foram confrontados com os relatórios primários. Implement mantém-se
para revisão, com V-029, revisão de Denji e integração pendentes.
[Artigo revisto e evidência](../memory-bank/bolts/017-entrega/implementation-walkthrough.md)

## IMP-030 / 017-entrega — Implement para revisão (9 de dezembro de 2026)

Luis aprovou Plan e Q-C-66. O ADD fixou o template de
`Projeto/docs/Report` antes da edição do LaTeX. O artigo foi compilado
em oito páginas A4, com identidade PL3/G30 e referências. As análises
primárias sustentam os resultados e o artigo mantém os FAIL,
inconclusivos e dados em falta. V-029, revisão de Denji e integração
continuam pendentes.
[Artigo e evidência](../memory-bank/bolts/017-entrega/implementation-walkthrough.md)

## IMP-030 / 017-entrega — Plan para revisão (9 de dezembro de 2026)

PHASE-07 e TASK-029 em curso. O Plan confere o formato e as secções do
artigo com o enunciado. Propõe usar o template colocado em
`Projeto/docs/Report`, com um máximo de 12 páginas e os históricos dos
três cenários. A revisão do formato e dos caminhos está registada em
Q-C-66. Implement e V-029 aguardam as etapas próprias.
[Plan do artigo](../memory-bank/bolts/017-entrega/implementation-plan.md)

## PHASE-06 — DONE por fecho administrativo (9 de dezembro de 2026)

Luis autorizou o fecho da fase com as pendências documentadas. V-028
continua aprovado e integrado. A TASK-026 fica em curso para arquivar
a evidência de V-026-B. A TASK-027 fica em curso com V-027 e G-CORE do
cenário complexo pendentes. A matriz original mantém três FAIL e um
INCONCLUSIVE. O 017-entrega fica disponível para revisão do Plan.
[Decisão de fecho](phases/PHASE-06-CORE-VALIDATION.md#decisão-de-fecho--9-de-dezembro-de-2026)

## IMP-029 / 031-core — DONE (9 de dezembro de 2026)

Luis aprovou Test e V-028; Fillmore aprovou a revisão. Commit `da0e716c`
integrou o bolt em Waheed3. V-028: 6/6 oráculos PASS, 8/8 testes offline
PASS, 55072 linhas consolidadas, tabela reproduzível e limitações
documentadas. TASK-028 DONE. G-CORE satisfeito. Desbloqueia IMP-030
(017-entrega / TASK-029). 32 bolts completos, 0 em curso, 4 planeados.
[Fecho](../memory-bank/bolts/031-core/closure-walkthrough.md)

## IMP-029 / 031-core — Test aprovado por Luis (9 de dezembro de 2026)

Luis aprovou Test e V-028. 6/6 oráculos PASS, 8/8 testes offline PASS,
55072 linhas consolidadas, tabela reproduzível e limitações documentadas.
docs/13 atualizado com evidência V-028 nos requisitos RF-008, RF-011,
RNF-001, RNF-002, RNF-005, RC-001, RP-008. G-CORE, revisão de Fillmore
e integração pendentes. TASK-028 IN PROGRESS.
[Test](../memory-bank/bolts/031-core/test-walkthrough.md)

## IMP-029 / 031-core — Test para revisão (9 de dezembro de 2026)

V-028 executada: 6/6 oráculos PASS, 8/8 testes offline PASS, 55072 linhas
consolidadas, tabela reproduzível e limitações documentadas. Maven base
1740 testes com 3 erros preexistentes (strace ausente). Análise distingue
perda de datagrama, frame incompleto e frame não mostrado. G-CORE, revisão
de Fillmore e integração pendentes. TASK-028 IN PROGRESS.
[Test](../memory-bank/bolts/031-core/test-walkthrough.md)

## IMP-029 / 031-core — Implement para revisão (9 de dezembro de 2026)

Bolt 031-core (TASK-028, V-028) avançou para implement. Plan aprovado em
estrutura: agregação de 55072 linhas de métricas dos três cenários,
6 oráculos offline (O1–O6) todos PASS, 8 testes de oráculos PASS,
tabela reproduzível e limitações documentadas. Ficheiros em
`experiments/metrics/` e `experiments/results/`. Maven base 1740 testes
com 3 erros preexistentes de ambiente (strace ausente). Test (V-028),
G-CORE, revisão de Fillmore e integração pendentes. TASK-028 IN PROGRESS.
[Implement](../memory-bank/bolts/031-core/implementation-walkthrough.md)

## IMP-029 / 031-core — Plan proposto (9 de dezembro de 2026)

Bolt 031-core (TASK-028, V-028) iniciado. Dependências 016-core e 028-video
confirmadas complete. Etapa atual: plan — [implementation-plan.md](../memory-bank/bolts/031-core/implementation-plan.md)
proposto com agregação de métricas dos três cenários CORE, oráculos offline
e tabela reproduzível de condições/resultados. Implement, Test, V-028, G-CORE
e integração pendentes. TASK-028 IN PROGRESS.
[Estado do bolt](../memory-bank/bolts/031-core/bolt.md)

## IMP-028 / 016-core — Fecho administrativo (9 de dezembro de 2026)

Por autorização explícita de Luis, o bolt e a etapa Test foram encerrados
administrativamente. V-027 mantém 3 FAIL e 1 INCONCLUSIVE; V-027, G-CORE,
a revisão humana e o parecer de Fillmore não estão aprovados. TASK-027
permanece IN PROGRESS e a fase não avança.
[Fecho](../memory-bank/bolts/016-core/closure-walkthrough.md) ·
[Matriz](../memory-bank/bolts/016-core/test-walkthrough.md)

## IMP-028 / 016-core — Correlação em Test (9 de dezembro de 2026)

C3.2 confirmou 436 chaves que entraram uma vez pelo tronco e chegaram
a C3 por R2 e R3. Em C3.4, as perdas de A/B após a paragem de S1 ficam
separadas da perda transitória de autoridade em C enquanto S2 emitia.
C3.3 recuperou por R3 após um corte guardado, com FAIL do caso por
incumprimento do baseline. V-027, Test, G-CORE e o manual estão pendentes.
[Diagnóstico e repetição](../experiments/scenario-3/test-correlation-01/report.md)

## IMP-028 / 016-core — Matriz técnica de V-027 (9 de dezembro de 2026)

Implement aprovado. Luis reduziu a série em CORE real a uma repetição
por condição. A matriz mantém C3.1, C3.2 e C3.4 em FAIL e C3.3 em
INCONCLUSIVE. As oito sessões abertas, incluindo as tentativas
adicionais, foram removidas. V-027, Test, o manual e G-CORE continuam
pendentes.
[Matriz e evidência](../memory-bank/bolts/016-core/test-walkthrough.md)

## IMP-028 / 016-core — Histórico de Implement (9 de dezembro de 2026)

O mapa estático do cenário 3 distribui duas origens, três relays, cinco
clientes e BOOT pelos dez PCs existentes. O loader JDK21 aceitou os
onze perfis. Os 22 controlos offline do coletor e dos oráculos passaram.
V-027 e G-CORE aguardam prova em sessão real. O manual humano precede
a aprovação de Test.
[Implement](../memory-bank/bolts/016-core/implementation-walkthrough.md)

## IMP-027 / 030-core — DONE (9 de dezembro de 2026)

Luis confirmou que os testes passaram e autorizou o fecho, com os logs
fora do Git. O merge `b4e4ae64` integrou os documentos do Plan e de Implement.
A TASK-026 continua em curso para consolidar a evidência de V-026-B.
O parecer final de Waheed fica por documentar.
[Registo de fecho](../memory-bank/bolts/030-core/closure-walkthrough.md)

## IMP-027 / 030-core — Histórico de Implement (2026-12-08T16:55:00Z)

Bolt 030-core (TASK-026 parte B, V-026-B) avançou para implement. Plan aprovado
em estrutura: B1 inversão sustentada de atraso, B2 ruído junto do limiar, B3 falha
TCP ignora histerese, três repetições por condição. O relatório menciona auxiliares em
`experiments/scenario-2/adaptation/` (adapt.py, oracles_b.py, test-oracles-b.py,
metrics-collect.py) e 14/14 controlos offline aprovados.
V-ADD 0 erros; Maven base 1740 testes com 3 erros preexistentes de ambiente
(strace ausente). Test (V-026-B em CORE real), G-CORE, Waheed e integração
pendentes. TASK-026 continua em curso.
[Implement](../memory-bank/bolts/030-core/implementation-walkthrough.md)

O caminho de evidência indicado para os controlos é
`experiments/construction/030-core/implement-01/oracle-controls.log`.

## IMP-027 / 030-core — Histórico de Plan (2026-12-08T16:50:05Z)

Bolt 030-core (TASK-026 parte B, V-026-B) iniciado. Dependências 015-core e
028-video confirmadas DONE e integradas. Etapa atual: plan —
[implementation-plan.md](../memory-bank/bolts/030-core/implementation-plan.md)
proposto com condições B1 (inversão sustentada de atraso), B2 (ruído junto do
limiar) e B3 (falha TCP ignora histerese), três repetições por condição.
Implement, Test, V-026-B, G-CORE, revisão de Waheed e integração pendentes.
TASK-026 continua em curso até V-026-B ficar DONE.

## IMP-026 / 015-core — DONE

V-026-A consolidado e Test aprovado. Luis aprovou G-CORE, dispensou a
repetição manual completa e confirmou o parecer favorável de Waheed.
A versão `1889f286` foi integrada em `main` local com hashes verificados.
A TASK-026 continua em curso até V-026-B no 030-core.
[Fecho](../memory-bank/bolts/015-core/closure-walkthrough.md)

## IMP-026 / 015-core — V-026-A tecnicamente consolidado

Os controlos offline passaram e as três repetições A5 com o oráculo
revisto passaram como reconvergência IP seguida de reconexão R1↔R2.
As capturas confirmaram o novo tuplo e os fragmentos de vídeo pelo
desvio. Os negativos históricos foram preservados. Test permanece em
curso até ao manual pessoal. G-CORE, Waheed e integração continuam
pendentes. [Prova A5](../experiments/construction/015-core/test-a5-oracle-01/report.md)

## IMP-026 / 015-core — Perfil A5 executado, V-026-A pendente

Luis aceitou A1, A2, A3, A4, A6 e D22 como 3/3. O perfil A5 aprovado
foi executado três vezes. Cada corte confirmou IP por R3 nos dois
sentidos, TCP C1↔R2 e novos frames de R2 na mesma época. R1↔R2
reconectou e a ordem pedida pelo oráculo ficou por provar. Os três FAIL
e os fechos foram registados. Manual, Test, G-CORE, Waheed e integração
mantêm-se pendentes. [A5](../experiments/construction/015-core/test-a5-profile-01/report.md)

A proposta de revisão do oráculo A5 distingue continuidade de R1↔R2 de
reconexão e especifica a prova de trânsito pelo desvio. Aguarda aprovação
antes de alterações ou nova execução. Os três `FAIL` permanecem.
[Proposta](../experiments/construction/015-core/test-a5-oracle-proposal-01/proposal.md)

## IMP-026 / 015-core — A3, A4 e A6 completaram 3/3 técnicos

Luis aceitou A1, A2 e D22. A3, A4 e A6 passaram a repetição em falta com
o JAR aprovado. A tentativa inconclusiva de A3 foi preservada e as quatro
sessões fecharam. A5 tem uma proposta com R2 como único relay de vídeo
de C1 e redundância no percurso IP. Aguarda aprovação antes da execução.
V-026-A, Test, o manual, G-CORE, revisão de Waheed e integração pendentes.
[Matriz atual](../experiments/construction/015-core/test-completion-01/matrix.json) · [Proposta A5](../experiments/construction/015-core/test-completion-01/a5-profile-proposal.md)

## IMP-026 / 015-core — A1 e A2 com três resultados positivos

A2 completou as duas repetições válidas em falta. A1, A2 e D22 estão em 3/3.
A3, A4 e A6 estão em 2/3. A5 validou a cronologia IP, overlay e vídeo no
CORE, mantendo a reprovação do oráculo de classificação. Fecho confirmado
nas oito sessões adicionais e negativos preservados. Manual completo,
V-026-A, Test, G-CORE, revisão de Waheed e integração permanecem pendentes.
[Matriz consolidada](../experiments/construction/015-core/test-follow-up-01/matrix.json)

## IMP-026 / 015-core — D22 aprovado tecnicamente e A2 revisto

Luis aprovou D22 tecnicamente (3/3). A2 passou uma nova repetição em CORE
com corte TCP efetivo após corrigir a leitura de IPv4 mapeado em `ss`.
O socket e a sessão do outro relay mantiveram-se. O coletor de A5 regista
intervalos separados para IP e overlay. As tentativas anteriores e as
pendências por caso estão documentadas. Manual completo, V-026-A, Test,
G-CORE, Waheed e integração continuam pendentes.
[Nova evidência e propostas](../experiments/construction/015-core/test-a2-01/follow-up.md)

## IMP-026 / 015-core — Série CORE executada, Test pendente

Luis aprovou Implement, incluindo D22. A série técnica em CORE real teve
5 PASS, 5 FAIL e 8 INCONCLUSIVE em A1–A6. D22 passou 3/3, com aprendizagem
entre perdas, ligação TCP direta e retoma do vídeo sem novo Play verificadas
separadamente. Fecho confirmado nas 21 sessões. V-026-A e Test continuam
pendentes. O roteiro pessoal está preparado. G-CORE, revisão de Waheed
e integração aguardam confirmação.
[Relatório de Test](../memory-bank/bolts/015-core/test-walkthrough.md)

## IMP-026 / 015-core — A1–A6 aprovados, extensão D22 para revisão

Luis aprovou Implement de A1–A6 e o âmbito da extensão V-035/D22.
O subensaio separado tem perfil, coletor, oráculos e preflight real.
A série completa e o manual serão executados em Test após revisão de
Implement da extensão. G-CORE, revisão de Waheed e integração pendentes.
[Implement e evidência](../memory-bank/bolts/015-core/implementation-walkthrough.md)

## IMP-026 / 015-core — Implement para revisão

Os perfis e o auxiliar de A1–A6 estão preparados. O preflight confirmou
os percursos IP, o volume e o JDK 21 gráfico em CORE real. A série
técnica completa, o manual e G-CORE mantêm-se pendentes. A extensão
V-035/D22 continua a aguardar aprovação própria.
[Implement e evidência](../memory-bank/bolts/015-core/implementation-walkthrough.md)

## IMP-026 / 015-core — Plan para revisão

O Plan propõe a validação de falhas TCP, partição, limitação UDP e
reconvergência IP no cenário de seis nós. A extensão de V-035 permanece
como proposta técnica separada. V-026-A, manual e G-CORE aguardam execução.
[Plan](../memory-bank/bolts/015-core/implementation-plan.md)

## IMP-025 / 029-core / TASK-025 — DONE

O parecer final de Denji foi confirmado por Luis. A versão revista
`94f2b52` foi integrada em `main` local e os hashes conferiram.
V-025-A e V-025-B estão aprovados. A série técnica passou 3/3 e o
ensaio pessoal de Luis passou. A PHASE-06 mantém-se em curso e o
015-core permanece planeado.
[Fecho, integração e métricas](../memory-bank/bolts/029-core/closure-walkthrough.md)

## IMP-025 / 029-core — Test, V-025-B e G-CORE aprovados

Luis aprovou o seu ensaio pessoal no CORE. As sete respostas, o PASS
das capturas e a remoção da sessão estão associados à versão do JAR.
O fecho do 029-core e da TASK-025 aguarda revisão de Denji e integração.
[Relatório de Test](../memory-bank/bolts/029-core/test-walkthrough.md) · [Pacote para Denji](../memory-bank/bolts/029-core/closure-review.md)

## IMP-025 / 029-core — Implement aprovado, Test em curso

Luis aprovou Implement e a série técnica V-025-B. O manual pessoal
está preparado com o mesmo JAR aprovado. G-CORE, manual, aprovação de
Test, revisão de Denji e integração permanecem pendentes.
[Relatório de Test](../memory-bank/bolts/029-core/test-walkthrough.md)

## IMP-025 / 029-core — série técnica V-025-B passou 3/3

Três repetições W1/W2/W3 passaram no CORE com o JAR normal revisto.
O resultado fica para revisão em Implement. O manual humano, G-CORE,
Test, revisão de Denji e integração permanecem pendentes. A lacuna
canónica anterior de 601 e as faltas W2/W3 continuam sem causa confirmada.
[Resultados e negativos preservados](../experiments/construction/029-core/verify-cache-core-01/README.md)

## IMP-025 / 029-core — correção da cache UDP para revisão

O teste reproduziu o descarte no limite do TTL em R com relógio
controlado. A renovação dos hosts ativos passou a começar um segundo
antes do prazo. `clean verify` em JDK21 passou com 1740 testes e produziu
o JAR normal para revisão. A falta canónica de 601 e as faltas W2/W3
continuam sem causa confirmada. V-025-B permanece reprovado. O 029-core
continua em Implement e G-CORE e Test aguardam a validação aplicável.
[Resultados e JAR](../experiments/construction/029-core/cache-refresh-correction-01/README.md)

## IMP-025 / 029-core — diagnóstico separado em R

Uma sessão com JFR apenas em R observou 601 no PCAP de ingresso e na
JVM. A cache de S expirara quando o forwarder validou o upstream,
e os sete fragmentos foram rejeitados antes da fila para C1. A
conclusão aplica-se a essa ocorrência. O ensaio canónico e os
negativos continuam preservados. V-025-B permanece reprovado na
última repetição canónica. O 029-core fica em Implement.
[Diagnóstico para reapresentação](../experiments/construction/029-core/diagnosis-relay-jfr-01/README.md)

## IMP-025 / 029-core — V-025-B reprovado em CORE

`imp025-technical-04` completou W1/W2/W3 com o JAR aprovado e reprovou
por faltas de sequências e fragmentos. Foram preservados a correlação,
os resultados parciais de continuidade e poda e os negativos. O 029-core
fica em Implement. A proposta de diagnóstico em R aguarda autorização
própria. G-CORE e Test continuam pendentes. Luis fará o manual antes da
aprovação de Test. Revisão Denji e integração precedem o fecho.
[Estado e evidência](../memory-bank/bolts/029-core/bolt.md#decisão-de-estado--7-de-dezembro)

## IMP-025 / 029-core — retoma de Implement em CORE real

O ambiente Linux permitiu reutilizar o CORE 9.2.1 e o runtime gráfico de
014-core. Três execuções técnicas ficaram preservadas. A terceira completou
W1 e registou uma sequência ausente no tronco e no ramo ativo e uma recusa
de Play em C2 antes de W2. Foram corrigidos três aspetos do coletor e os
52 testes offline passaram. Implement continua aberto, com V-025-B
incompleto e a TASK-025 em curso.
[Resultados e negativos](../memory-bank/bolts/029-core/implementation-walkthrough.md)

## IMP-025 /029-core — Implement para revisão (preparação offline)

Plan e LOCAL01/02 aprovados. [Walkthrough](../memory-bank/bolts/029-core/implementation-walkthrough.md).
49 testes offline atuais OK;negativos preservados. Não é regressão Java ou
V-025-B real. Docker desktop-linux sem socket e runtime transitório ausente:
prova afetada interrompida antes do arranque. Sem instalação/infraestrutura.
Ferramentas de recolha/análise e manual preparados;metrics.csv só tem cabeçalho.
Capturas/medições CORE,manual humano antes de aprovar Test,G-CORE,revisão final
Denji e integração pendentes. Implement por aprovar,nãoTest;stages_completed
apenasPlan. TASK-025 IN PROGRESS até conferênciaA+B. Sem Java/topologia/perfis/
media/demo alterados,staging,commits,push ou fecho.

## IMP-025 /029-core — checkpoint Plan proposto

Base8f88fd2a,main inicialmente limpo. Dependências014-core/028-video completas e
integradas;unidade005 complete. [Plan](../memory-bank/bolts/029-core/implementation-plan.md).
Só preparação documental:PCAP porligação/chave,janelas fixas,Stops/poda medida,
contadores/fontes e manual. Nenhuma sessão CORE ou medição nova;históricoA preservado.
LOCAL01:source transitórioA/B ausente;binários equivalentes porhash disponíveis.
LOCAL02:contadores PCAP+video propostos,sem inventar counters internos porpeer.
029 in-progress/current_stage=plan,stages_completed vazio,história planned;
TASK-025/unidade006 em progresso. Plan,G-CORE,V-025-B,manual,Denji e integração
pendentes. Sem Implement,Java/topologia/infraestrutura,staging,commits ou push.

## IMP-024 — 014-core concluído (2026-12-03T17:20:25Z)

Test/V-025-A, G-CORE e G-GUI foram confirmados por Luis após a repetição
pessoal. O bolt `014-core` e IMP-024 estão completos, integrados localmente em
`main` na versão revista `bb5e684`; 69 hashes foram conferidos. A TASK-025
continua IN PROGRESS até V-025-B, no 029-core, e a revisão do pai.
[Fecho e evidência](../memory-bank/bolts/014-core/closure-walkthrough.md)

## IMP-024 — Test do 014-core em sessão CORE real (2026-12-03T17:09:22Z)

No cenário 1, o ensaio automático verificou arranque e fecho de cinco JVMs,
ligações S–R, R–C1 e R–C2 e apresentação de frames em duas janelas X11. A
sessão CORE continua aberta com novos processos para a verificação pessoal
de V-025-A, G-CORE e G-GUI. Test e TASK-025 continuam em curso. V-025-B,
revisão humana e integração continuam pendentes.
[Resultados e roteiro pessoal](../memory-bank/bolts/014-core/test-walkthrough.md)

## IMP-024 — Implement do 014-core para revisão (2026-12-03T16:55:59Z)

Perfis do cenário 1, mapa e guia de arranque normal preparados. A apresentação
usa o canvas CORE, terminais dos relays e janela do cliente, com filtro apenas
na vista de consola. Cinco perfis aceites localmente pelo JAR fixado em JDK21,
13 hashes conferidos. Sessão CORE real, V-025-A, G-CORE e G-GUI continuam pendentes.
O 014-core fica em Implement. A TASK-025 continua em curso.
[Walkthrough](../memory-bank/bolts/014-core/implementation-walkthrough.md)


## IMP-036 e TASK-035 — DONE (2026-12-03T16:13:38Z)

O utilizador confirmou a validação final do pacote e autorizou o fecho.
Versão `9336b391be717752c59a5ab09e5d8c188511d4b3` integrada por fast-forward em `main` local. O arquivo Git da
base integrada confirmou os 79 hashes Java/POM, JAR, relatório manual, delta e
2001 ficheiros de evidência. V-ADD passou com zero erros. Test e V-035/D01–D24
estão aprovados, com 1736 testes JDK21 sem falhas e as nove confirmações de Luis.
O bolt 036 e a história 008 estão `complete`. O plano mantém 26 bolts completos
e 10 planeados. [Registo de fecho](../memory-bank/bolts/036-overlay/closure-walkthrough.md)

## IMP-036 — Test aprovado e fecho preparado (2026-12-03T16:02:49Z)

O utilizador aprovou Test e V-035/D01–D24. Luis confirmou as nove etapas pessoais
nos dois grafos com o JAR fixado e bootstrap parado. Os 68 ficheiros enumerados
no relatório conferem com os hashes. O original e os negativos foram preservados.
Regressão JDK21 com 1736 testes, zero falhas, erros ou ignorados e 33 XML.
As causas históricas de D11a, R17 e recusa original de Play continuam por estabelecer.

As cinco etapas estão aprovadas. A revisão final e a integração da versão revista
continuam pendentes. Bolt `in-progress`, `current_stage: test`, `completed: null`.
[Relatório Test](../memory-bank/bolts/036-overlay/ddd-03-test-report.md) · [Pacote de revisão](../memory-bank/bolts/036-overlay/closure-review.md)

## IMP-036 — V-035 consolidado em Test (2026-12-03T15:58:10Z)

Utilizador aprovou Implement, incluindo Q-C-65, e autorizou Test. Versão fixada
com 79 fontes/POM e JAR SHA-256
`67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81`.
Regressão aprovada com 1736 testes, zero falhas, erros e ignorados, 33 XML.
Suplementares com nove verificações controladas e seis variantes JVM/TCP reais.
Os dois grafos aprenderam entre mortes com bootstrap parado. O losango concorrente
convergiu para um TCP. O assimétrico preservou a sessão saudável. Sem intervalo
para aprender, os dois sobreviventes ficaram isolados. Negativos preservados,
incluindo as duas falhas iniciais de configuração do auxiliar. R17 e D11a
históricos e recusa original de Play continuam sem causa estabelecida.
[Relatório Test](../memory-bank/bolts/036-overlay/ddd-03-test-report.md) · [Roteiro pessoal](../experiments/construction/036-overlay/test-manual-tools/README.md)

Test pendente da repetição pessoal e aprovação. `current_stage: test`,
`stages_completed: [model, design, adr, implement]`, `completed: null`.
História 008 continua planeada. Revisão final e integração pendentes para DONE.


## IMP-036 — Q-C-65 aplicada; Implement reapresentado (2026-12-03T12:54:52Z)

[Walkthrough](../memory-bank/bolts/036-overlay/implementation-walkthrough.md). Q-C-65 registada antes da alteração no ADD/Design/docs07,
índices e dúvidas:9caminhos Java,2produção/7testes. Aplicado **exclusivamente** o
patch aprovado em OttApplicationTest.D11a. Restantes78fontes/POM idênticos à entrada;
produção e outras6classes intactas. Asserções funcionais/prazos preservados.

Resultados JDK21 em diretórios novos: **D11a1/0/0/0; classe54/0/0/0;
clean verify1736/0/0/0,33XML,BUILD SUCCESS**. Mesmos1736casos do negativo anterior,
0casos adicionados/removidos por Q-C-65. Novo JAR de Implement por SHA-256:
`67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81` (760988bytes).
[Resultados/JAR](../experiments/construction/036-overlay/implement-q-c-65-01/README.md),79fontes/POM e logs/XML fixados porhash.
Negativo1736/1/0/0 e todos os anteriores preservados, sem os substituir pelo verde.

Implement continua **pendente de revisão/aprovação**. current_stage=implement,
stages_completed=[model,design,adr],completed=null;história008planned/implemented=false.
V-035 consolidado, manual humano antes de aprovar Test, revisão final e integração
continuam pendentes. G-EXTRA-ADR satisfeito, LOCAL-01 resolvida, sem novo gate.
Não se atribui a causa atual às falhas históricas de D11a/R17 ou à recusa original.
Sem avanço a Test,manual,fecho,commits,push,outroIMP. Fechos históricos intactos.


## IMP-036 — Implement pendente; Q-C-65 proposta (2026-12-03T12:44:06Z)

[Walkthrough](../memory-bank/bolts/036-overlay/implementation-walkthrough.md). ADR-037/A01–A08/Q-C-63/64 formalizadas antes deJava;
G-EXTRA-ADR satisfeito, LOCAL-01 continua resolvida. Produção só2caminhos,
6testes autorizados. Janela pós-perda e watermark preservado; guarda apósDNS
sem tick; DiscoveryAccepted imutável/limitado, observado até console das JVMs.
Migrações preservam asserções funcionais/prazos; ausência/lista vazia do evento
não avançam o ensaio. Negativos e117ficheiros de evidência anteriores intactos.

Focused2/0/0/0;6classes168/0/0/0;controlos adicionais117/0/0/0.
**clean verify JDK21:1736/1/0/0,33XML; BUILD FAILURE.** +15testes,0removidos.
Única falha:OttApplicationTest.D11a exige rejeição de cache sem perda ACTIVE,
fora dos8caminhos aprovados. Todas as6classes autorizadas passaram na regressão.
Não há novoJAR. [Q-C-65](../experiments/construction/036-overlay/implement-01/q-c-65-proposal/README.md):patch exclusivo não aplicado, git apply --check
passou; ampliar só um caminho de teste e substituir a expectativa pré-perda por
oráculos de ausência de aprendizagem, conservando handshake/CLI/fecho/prazos.
Aguardar autorização antes de tocar nesse ficheiro; não repetir para obter verde.

Implement não aprovado;current_stage=implement,stages_completed=[model,design,adr],
completed=null,história008 planned/implemented=false.25complete,1in-progress,10planned.
V-035/Test/manual/revisão final/integração pendentes; consolidação global exige
regressão verde. R17 e recusa original sem causa exata estabelecida; diagnóstico
atual não explica as falhas históricas. Sem Test,manual,fecho,commits,push,outroIMP.


## IMP-036 — revisão ADR com Q-C-63/64 propostas (2026-12-03T12:08:23Z)

[Revisão A01–A08](../memory-bank/bolts/036-overlay/adr-review.md).

Revisão A01–A08 nas APIs e assinaturas compiladas preparada, não aprovada.
Há ponte serial e identidade suficientes dentro de NeighborManager.java e
NeighborDiscovery.java; a janela deve atualizar-se sem up/retire do mesmo Peer,
preservando watermark/TTL. resolve já posta o resultado DNS no owner, mas
não revalida eligible antes de connect; o predicado existe em OverlayRecovery,
com prova/prazo originais, e já é usado antes de HELLO/ACTIVE. Guarda ausente
localizada no gestor autorizado, sem necessidade de alterar recovery/transporte.

Duas propostas apresentadas antes de código: Q-C-63 conserva watermark de
snapshot validado mesmo com filtros da cache (accept é void); Q-C-64 propõe
observação local limitada DiscoveryAccepted dentro dos mesmos dois caminhos
para provar a cache entre mortes nas JVMs App. A CLI não tem candidates e não
há Received18/19; vídeo/sleep não substituem a prova. Três testes adicionais
diretamente afetados apresentados: OverlayNodeMonitoringTest, routing/RecoveryTest
e integration/MultiStreamIntegrationTest. Mudanças de contrato/allowlist não
foram aplicadas ou presumidas aprovadas. A assimetria não exige cache recíproca.

ADR-037 Proposta registra o delta temporal parcial de034/035; Q-C-20, protocolo,
admissão cooperativa, recursos físicos/quotas e lifecycle herdados preservados.
Model/Design aprovados; G-EXTRA-ADR temporal e Q-C-63/64 pendentes da aprovação
própria da revisão. LOCAL-01 validada resolvida. V-035/D01–D24, regressões
pertinentes/V-033/V-034/JDK21, manual humano antes de aprovar Test, revisão final
e integração continuam obrigatórios e não executados nesta etapa.79 hashes
fontes/POM intactos, nenhum Java alterado; javap/leitura estática não são testes.
R17/recusa original sem causa exata. Sem Implement, fecho, commits, push ou
outro IMP; nenhum gate externo novo.036 emADR,stages_completed=[model,design],
completed=null,história008 planned/implemented=false.25complete,1in-progress,10planned.

**Checkpoints anteriores preservados como histórico:**

## IMP-036 — Design para revisão; LOCAL-01 resolvida (2026-12-03T11:47:26Z)

[Design](../memory-bank/bolts/036-overlay/ddd-02-technical-design.md).

Model e recomendações Q-C-61/62 aprovados; apenas Design autorizado.
Design para revisão: contexto local imutável de perda/sobrevivente capturado
por cada QueryContext, commit serial da autorização antes dos efeitos, nova
consulta pós-perda e cancelamento só lógico das antigas. Responder a QUERY é
independente da autorização de aprendizagem do respondente. Watermark continua
na mesma SourceIdentity, sem reset por janela; TTL60 s começa na consulta,
com prazo lógico2 s e quotas/tickets/cadência herdados.

A janela fecha em redundância/isolamento/substituição/shutdown sem apagar
claims já aceites. A prova selecionada pelo recovery conserva geração/âncora/
prazo originais e não exige a fonte ou a janela ainda abertas. Após DNS e antes
de admitir connect, revalidar contexto exato, vencedor, isolamento/lifecycle,
endpoint/AVAILABLE, TTL e orçamento da tentativa; tick não é condição para
expirar. Atualização da cache não amplia o prazo antigo. Operações físicas
admitidas continuam reservadas até término real; sem novos budgets/filas.

Produção futura prevista: só NeighborManager.java e NeighborDiscovery.java;
A01–A08 emADR devem conferir APIs, predicados e allowlist antes deImplement.
Ausência de ponte/guarda exige proposta de âmbito prévia, não mudança inferida.
Nenhum fonte/teste Java foi analisado ou alterado; V-035/M01–M24/D01–D24,
regressões pertinentes/V-033/V-034/JDK21, manual humano antes de aprovar Test,
revisão técnica final e integração continuam futuros. Design não aprovado;
G-EXTRA-ADR temporal pendente, sem novo gate externo. Sem ADR/Implement/Test,
Maven/build/aplicações/GUI/CORE, fecho, commits, push ou outro IMP.

LOCAL-01 resolvida só após patch documental exclusivo de4 caminhos e V-ADD na
árvore real0 erros; originais e negativos preservados. Os corpos/valores dos
três fechos históricos ficaram iguais;014-core continua planned, só blocks
corrigido. Fechos históricos intactos; R17 e recusa original sem causa exata.
036-overlay in-progress,current_stage=design,stages_completed=[model],completed=null;
história008 planned/implemented=false.25complete,1in-progress,10planned.

**Checkpoints anteriores preservados como histórico:**

## IMP-036 / 036-overlay — Model para revisão (2026-12-03T11:26:54Z)

[Modelo](../memory-bank/bolts/036-overlay/ddd-01-domain-model.md),
[Q-C-61/62 propostas](construction-duvidas.md),
[entrada preservada](../experiments/construction/036-overlay/model-01/entry-state.json).

Model documental preparado para revisão: aprendizagem só após perda confirmada
≥2→1 ACTIVE, sobrevivente exato e consulta nova; reparação apenas em isolamento,
por Q-C-20/ADR-035. Q-C-61 propõe perdas correntes confirmadas incluindo NODE_LEAVE
remoto, excluindo shutdown local e callbacks antigos. Q-C-62 propõe janela enquanto
persistir o mesmo sobrevivente único, refresh pelas quotas existentes, fecho ao
regressar redundância/isolamento/substituição/shutdown e retenção de observações
já aceites só até ao TTL original. Nenhuma proposta está aprovada.

Correlação local com a perda/SourceKey/consulta, watermark preservado na mesma
Session, TTL60 s desde início da consulta e revalidação da prova antes do dial
mesmo sem tick. Respondente pode servir QUERY com aprendizagem fechada/cache
vazia. Produção futura prevista continua NeighborManager.java/NeighborDiscovery.java;
viabilidade das APIs e qualquer necessidade fora do âmbito serão apresentadas emADR
antes de código. Não se analisaram fontes ou testes Java nesta etapa.

V-035/M01–M24 planeados, não executados; V-033/V-034 históricos preservados.
RegressãoJDK21, manual humano aplicável, revisão técnica final e integração futuros;
G-EXTRA-ADR temporal pendente antes deImplement, sem gate externo adicional.
Fechos históricos preservados; R17 e recusa original sem causa exata estabelecida.
Sem Design/ADR/Implement/Test, Java/Maven/GUI/CORE, commits, push ou outro IMP.
036-overlay in-progress,current_stage=model,stages_completed=[],completed=null;
história008 continua planned/implemented=false.25complete,1in-progress,10planned.

**Checkpoints anteriores preservados como histórico:**

## PHASE-05 — DONE (2026-12-02T23:22:19Z)

PHASE-05 fechada após reconciliação dos estados e critérios: TASK-019–024
DONE; V-019–V-024 executados e aceites; critérios da fase assinalados e
rastreabilidade de RF-010, RF-015, RP-001 e RP-003 atualizada. V-024 usou o JAR
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`,
79 hashes fonte/POM e clean verify JDK 21 `1721/0/0/0`, 33 XML; I23/G-GUI
`9/9`, complemento humano do produtor `6/6`, revisão final Waheed e integração
local em `main` (`2867c0d`). PHASE-06 não foi iniciada; não houve push.

Limitações preservadas: o fecho original de V-021 foi autorizado sem revisão
independente de Fillmore nem integração em `main` naquele momento; a revisão e
integração posteriores de V-024 não são apresentadas como aprovação retroativa
de V-021. A causa de R17 continua desconhecida. LOCAL-04/G-MEDIA-DISTRIBUTION
fica para TASK-030 e não bloqueia PHASE-05.

## IMP-023 — complemento do produtor e pacote Denji preparados (2026-12-02T22:56:00Z)

Reconciliação aprovada pelo utilizador. Sem alterações de produção, repetição da GUI
(I23 reutilizado) nem rebuild do projeto/JAR (`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`):
- [Roteiro humano do produtor](../memory-bank/bolts/028-video/manual-produtor.md) e auxiliar
  (`ProducerManual.java`/`run-checks.py`) preparados sobre `StreamingServer` e contratos
  públicos reais, com fixtures 2x2 MJPEG, relógio controlado (`AtomicLong`) e owner/FramePort
  locais sem sockets/GUI. Ensaio automático `20261202T225259Z-6c894c67`, 4 controlos e
  saída antecipada controlada verdes; execução pessoal por Luis pendente.
- [Pacote de revisão Denji](../experiments/construction/028-video/test-03/denji-review-01/README.md)
  preparado: versão, 79 hashes fontes/POM, JAR, evidências, deltas desde `9cabc12` e
  `Q-C-59`; `verify-package.py` verde (`package_verified=true`), `review_approved=false`.

Test global, `TASK-020/LOCAL-01`, Waheed e integração continuam pendentes; recusa
original e R17 sem causa exata estabelecida. `status=in-progress`, `current_stage=test`,
`stages_completed=[plan,implement]`, `completed=null`. Sem fecho, commits, push ou outro IMP.

## IMP-023 — I23/G-GUI aprovado; Test pendente de LOCAL-01 (2026-12-02T22:36:05Z)

As nove etapas de Luis estão aprovadas em I23/G-GUI, com o JAR
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
Na continuidade: 41 amostras em 6 s, anúncios 28/29/30, duas retiradas reais,
`PLAYING` e `authorityValid=true`, mesma seleção/admissão/consumidor/época/grant;
frames 401→459, sem novo Play. Os tempos internos da lease não foram
serializados e não se alega monitorização contínua entre amostras.
A recuperação após matar/reiniciar S1 conservou o consumidor, mudou época/grant
e manteve Play 6→6; D/S2 continuou. Partilha/isolamento e Stop passaram.
Seis JVMs finais terminaram com exit 0/readers fechados e 11 portas reutilizáveis;
a S1 original tem exit -9 por falha injetada, em log separado.

Test global continua pendente de TASK-020/LOCAL-01: faltam evidência humana
aplicável do produtor da parte C e aprovação final Denji dessa versão.
Os testes históricos de 026 e a sua integração não comprovam essas duas
obrigações. Waheed e integração da versão IMP-023 permanecem para DONE.
Recusa original e R17 continuam sem causa exata estabelecida.
Não repetir I23 sem alteração relevante de código/artefactos ou nova falha.
Sem fecho, commits, push, outro IMP ou gates externos adicionais.

[Nove etapas e aprovação](../experiments/construction/028-video/test-03/human-acceptance-01/README.md);
[reconciliação concreta de TASK-020](../experiments/construction/028-video/test-03/human-acceptance-01/local-01-reconciliation.md).

Estado atual: `status=in-progress`, `current_stage=test`,
`stages_completed=[plan,implement]`, `completed=null`. TASK-020/TASK-024
IN PROGRESS; PHASE-06/07 inalteradas. A aprovação parcial não conclui Test.

**Checkpoints anteriores preservados como histórico:**

## IMP-023 / 028-video — Implement para revisão (2026-12-02T16:09:23Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md) e [I01–I24](../experiments/construction/028-video/implement-01/I01-I24-matrix.md).
Plan/Q-C-57 B/Q-C-58/ADR-036 incorporados no ADD/índices antes de Java;
Q-C-59 autoriza apenas o patch END em StreamingServer.java como nono caminho.
Admissão/retirada no owner, grant capturado, coordenador/assembler/tick sem
tráfego e CLI/GUI compostos; wire/caps/configuração e bibliotecas anteriores
preservados. Snapshot mantém6 componentes e construtores4/5/6.

[Clean verify JDK21 final](../experiments/construction/028-video/implement-01/regression-03/result.json):1709/0/0/0,
33XML,1686 históricos+23 novos; fontes/POM79 por hash. JAR SHA-256
`054226a9553546b1a49054e75c2899f8bca572b04f89d75fe252c7f78045a6d4`. Oito JVMs para quatro streams e nove para recuperação
canónica, TCP/UDP reais; partilha por aresta/seq/fragmento e poda observadas.
Fixtures pequenas independentes identificadas; não substituem os quatro vídeos
aprovados nem manual humano. I23/G-GUI pendente pela composição TCP/UDP real.

Negativos de catálogo/cleanup/contexto/fixtures/compatibilidade e regressão
1708/3/0/0 preservados; nenhuma asserção/prazo histórico removido. Q-C-59
confirma handle substituto CLOSED,coordenador parado,workers0,complete=true,
preservando FAILED/CLOSE_FAILED. Sem avanço a Test ou V-024 global aceite.

IMP-023-LOCAL-01/TASK-020 continuam abertas, sem presumir manual/revisão Denji;
[reconciliação factual](../experiments/construction/028-video/implement-01/local-01-reconciliation.json). R17 inicial
continua sem causa conhecida. Revisão final Waheed e integração para DONE;
manual humano antes de aprovar Test, sem gate externo novo. Sem fecho,commits,
push,outro IMP ou alteração de estado de PHASE-06/07.

status=in-progress,current_stage=implement,stages_completed=[plan],completed=null.
24 bolts complete,1 in-progress,10 planned; história006 planned,TASK-024 e
unidade005/PHASE-05 em progresso.

**Checkpoints anteriores, históricos:**

## IMP-023 / 028-video — Plan para revisão (2026-12-02T14:51:04Z)

[Plan](../memory-bank/bolts/028-video/implementation-plan.md), Q-C-57/58 propostas; [ADR-036 proposta local](../memory-bank/bolts/028-video/adr-proposal.md).
Oito caminhos propostos antes de código: cinco ficheiros de produção, um teste
específico e dois diretórios. ADD mantém três entradas vigentes; ampliação não
aplicada. Pontes owner/admissão/retirada e contexto de entrega ausentes estão
identificadas por [APIs/linhas/hashes](../experiments/construction/028-video/plan-01/api-inspection.json).

Coordenador/assembler/tick/CLI/GUI e grants/retirada reais propostos; sem polling
ou sucesso fictício. V-024/I01–I24/G-GUI não executados; baseline histórico
JDK21 1686/0/0/0,29XML não foi repetido. Nenhum Java/POM, build/teste/GUI,
Implement/Test,commit/push/fecho/outro IMP. Regressão JDK21/manual humano antes
de Test, revisão final Waheed/integração para DONE; nenhum novo gate externo.

status=in-progress,current_stage=plan,stages_completed=[],completed=null.
História006 planned,TASK-024 IN PROGRESS,unidade005/PHASE-05 em progresso.
24 bolts complete,1 in-progress,10 planned. PHASE-06/07 TODO; IMP-022 DONE,
originais/manuais/capturas/hashes/negativos e R17 inicial sem causa preservados.

Pendência herdada IMP-023-LOCAL-01: TASK-020 pai continua IN PROGRESS;
026 complete não confirma manual humano/revisão Denji. [Proveniência](../experiments/construction/028-video/plan-01/dependency-parent-inspection.json).
Não se fecha o pai nesta etapa nem se acrescenta gate externo.

**Fecho e checkpoints anteriores, históricos:**

## IMP-022 — DONE após revisão e integração local (2026-12-01T15:16:14Z)

[Fecho](../memory-bank/bolts/013-video/closure-walkthrough.md), [Fillmore confirmado pelo utilizador](../experiments/construction/013-video/closure-01/review-confirmation.json)
e [integração local da versão](../experiments/construction/013-video/integration-01/integration-proof.json),commit `a193014eb70c191dd8e2929ac33f68d7c0029062`.
Test/V-023/U20/G-GUI e manual gráfico pessoal Luis de sete etapas aprovados;
confirmação posterior dos quatro vídeos separada, originais/capturas/hashes e
negativos preservados.34 testes do presenter,regressão JDK21 aceite1686/0/0/0,
29XML,sem novo build após a aceitação;74 fontes/POM e JAR iguais por hash.

Cascata oficial exit0:013-video/história005 complete,implemented=true,
current_stage=null; TASK-023 DONE.24 bolts complete,0 in-progress,11 planned.
Unidade005/PHASE-05 em progresso,PHASE-06/07 TODO;028-video/IMP-023 apenas
planned e desbloqueado pelas dependências,sem iniciar outro IMP.
Integração funcional App/UDP/assembler/tick fica IMP-023;prova com portas
controladas,UNWIRED recusa. R17 inicial sem causa conhecida. Sem push nem
novos gates externos; remoções da demo e históricos mantidos.

**Preparação e checkpoints anteriores, históricos:**

**IMP-022 / 013-video — Test/V-023/U20/G-GUI aprovados; fecho para revisão (2026-12-01T15:08:21Z):**
[Manual pessoal Luis](../experiments/construction/013-video/test-manual-runs/20261201T150033Z-fdd64bb7/report.json): sete etapas confirmadas, janela real,
seleção/Stop de A/B/C/D e X, fontes4/4 fechadas, worker/feeder terminados.
[Confirmação posterior separada](../experiments/construction/013-video/test-acceptance-01/post-run-user-confirmation.json):
«todas as etapas funcionaram e consegui ver os quatro vídeos».
[Test aprovado](../memory-bank/bolts/013-video/test-walkthrough.md) e
[fecho preparado para revisão](../memory-bank/bolts/013-video/closure-review.md).
34 oráculos U01–U19/1686 totais JDK21,0 falhas/erros/skips,29XML, preservados;
fontes74 e JAR98ec54ef…376b85 iguais por hash, sem novo build. Relatório original,
capturas/hashes e negativos intactos; aprovação guardada apenas no novo registo.

Prova com portas controladas; UNWIRED recusa, App/UDP/assembler/tick reservados
a IMP-023. R17 inicial sem causa estabelecida. Fillmore e integração continuam
pendentes; status=in-progress, stages_completed=[plan,implement,test], completed=null.
23 bolts complete,1 in-progress,11 planned; TASK-023/PHASE-05 IN PROGRESS,
PHASE-06/07 TODO. Sem fecho, commits, push ou outro IMP; nenhum gate externo novo.

**Checkpoint anterior de Test, histórico:**

**IMP-022 / 013-video — Test técnico consolidado; gráfico pessoal pendente (2026-12-01T14:53:34Z):**
Implement aprovado, incluindo Q-C-56/U12/U17. [Test](../memory-bank/bolts/013-video/test-walkthrough.md),
[manual gráfico de sete etapas](../memory-bank/bolts/013-video/manual-grafico.md) e
[V-023/U01–U20](../experiments/construction/013-video/test-01/V-023-consolidated.json) preparados.
U01–U19:34 testes PASS; regressão JDK21 aceite1686/0/0/0,29XML reutilizada
após igualdade por hash das74 fontes/POM, sem rebuild. JAR fixado SHA-256
`98ec54ef46b11b7237493c8a67c58b0dc8573ca6e2dca240ac803576fe376b85`.
Quatro binários completos aprovados conferidos por SHA; roteiro automático
passou amostras A/B/C/D e recursos terminados, sem janela nem confirmação humana.
Recusa headless e human sem terminal verificadas, sem sucesso gráfico fictício.

U20/G-GUI/manual pessoal e aprovação Test pendentes. Portas controladas de
intenção/frames explicitadas: sem App/UDP/routing/tick integrado; assembler só
constrói valores Frame de fixture, sem ingress/scheduler da aplicação. UNWIRED
permanece recusa. current_stage=test, stages_completed=[plan,implement],
completed=null.23 bolts complete,1 in-progress,11 planned; TASK-023/PHASE-05
IN PROGRESS, PHASE-06/07 TODO. Fillmore e integração para DONE; sem fecho,
commits, push, outro IMP ou novos gates externos. Negativos/originais/remoções
da demo e causa desconhecida do R17 preservados.

**Checkpoint anterior de Implement, histórico:**

**IMP-022 / 013-video — Implement pendente, cleanup corrigido (2026-12-01T14:32:45Z):**
Desvio Q-C-56/U12/U17 reproduzido no presenter com IOException de leitura e
RuntimeException/Error no dispose: permanecia WAITING e aceitava outro decode.
[Negativo](../experiments/construction/013-video/implement-cleanup-01/negative-01/result.json) preservado, [correção](../memory-bank/bolts/013-video/implementation-walkthrough.md)
limitada a StreamingClient/VideoPlayerTest. Canal limitado de falha de cleanup
preserva primária/cause IOException e secundária verificável; FAILED impede nova
oferta/decode. JPEG inválido com cleanup bem-sucedido continua recuperável.

Foco34/34; [clean verify JDK21 atual](../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json)
1686/0/0/0,29XML (+3 sobre1683,1652 históricos+34 atuais). Os31 oráculos
anteriores e todos os resultados/negativos mantidos; nenhum prazo/asserção
relaxado. VideoPlayer/portas/quotas/configuração/protocolo inalterados.

current_stage=implement, só Plan aceite, completed=null; Implement não aprovado.
U20/G-GUI/manual gráfico humano antes de aprovar Test, V-023 consolidado/Test,
Fillmore/integração pendentes. Sem App/UDP/assembler/tick integrado, sucesso
UNWIRED, fecho, commits, push ou outro IMP.23 bolts complete,1 in-progress,
11 planned; TASK-023/PHASE-05 IN PROGRESS, PHASE-06/07 TODO. R17 inicial sem
causa estabelecida; IMP-021/remoções da demo/negativos preservados, sem novos gates.

**Checkpoint anterior de Implement, histórico:**

**IMP-022 / 013-video — Implement para revisão (2026-12-01T13:32:43Z):**
Plan/Q-C-55 alternativa A/Q-C-56 aprovados; [implementação](../memory-bank/bolts/013-video/implementation-walkthrough.md)
apenas nos três caminhos. Presenter/decoder/vista com portas explícitas,
retirada confirmada, contexto correlacionado, mailboxes limitados e um worker
físico partilhado entre gerações. UNWIRED recusado, sem subscrição/streaming
operacional presumidos. App/UDP/assembler/tick ficam IMP-023, sujeitos a
conferência prévia de contratos/âmbito.

[Regressão final JDK21](../experiments/construction/013-video/implement-01/regression-02/result.json):
clean verify1683/0/0/0,29XML; diferença+31 sobre1652 históricos intactos.
U01–U19 cobertos por31 testes automáticos; U20/V-023 consolidado/G-GUI/manual
gráfico pessoal não executados/pendentes. EDT real em headless não é janela.
Negativo de oráculo e negativo de cleanup da vista preservados separadamente;
shutdown agora exige confirmação da vista além dos recursos/retirada de intenção.

current_stage=implement, só Plan em stages_completed, completed=null; Implement
não aprovado, sem avanço a Test/fecho. História005 planned, TASK-023/PHASE-05
IN PROGRESS, PHASE-06/07 TODO.23 bolts complete,1 in-progress,11 planned.
G-GUI existente/manual humano antes da aprovação Test, revisão final Fillmore
e integração para DONE. Sem novo gate externo, commits/push/outro IMP;
IMP-021/históricos/negativos/remoções da demo e R17 inicial sem causa preservados.

**Checkpoint anterior de Plan, histórico:**

**IMP-022 / 013-video — apenas Plan para revisão (2026-12-01T12:49:07Z):**
Seleção1 inicia o tipo simple-construction-bolt em Plan→Implement→Test.
[Plano](../memory-bank/bolts/013-video/implementation-plan.md), Q-C-55/56 propostas:
fronteira de presenter/player por portas versus composição da aplicação, e
limites/ownership/decode/EDT/shutdown. Inspeção local confirma ficheiros cliente
vazios, play NOT_IMPLEMENTED, entrega UDP local recusada e ausência de ponte
pública de subscrição no OverlayNode. Não presumir contratos/integração existentes.

Três caminhos do ADD preservados, sem ampliar âmbito. Q-C-55 propõe alternativa A:
componentes autónomos com portas explícitas; adaptação App/assembler/owner em
IMP-023 sujeita à conferência própria. Alternativa B exige apresentar ampliação
prévia se for necessária composição da aplicação já em IMP-022. Nada aprovado
ou implementado por inferência. Q-C-56 e U01–U20/V-023 propostos/não executados.

status=in-progress, current_stage=plan, stages_completed=[], completed=null.
23 bolts complete,1 in-progress,11 planned; história005 planned/TASK-023 IN
PROGRESS. PHASE-05 in-progress, PHASE-06/07 TODO. G-GUI existente mantido:
headless não demonstra janela. Sem Java/POM alterados, Maven/testes/GUI,
Implement, commits/push ou outro IMP. IMP-021/negativos/remoções da demo e R17
inicial sem causa estabelecida preservados. Fecho exige regressão JDK21,
manual humano gráfico aplicável antes de aprovar Test, revisão Fillmore e integração;
sem novos gates externos.

**Checkpoint anterior de IMP-021, histórico:**

**IMP-021 / 027-video — DONE (2026-12-01T12:34:39Z):**
Fecho/commits autorizados pelo utilizador. Test/V-022 e manual pessoal de Luis
sete etapas aprovados; revisão final de Waheed desta versão confirmada pelo
utilizador. [Integração local comprovada](../experiments/construction/027-video/integration-01/integration-proof.json)
em main `09e72f3d23b168c934ad6c9359eb612e435b9ee5`. [Fecho](../memory-bank/bolts/027-video/closure-walkthrough.md):
bolt/história complete, implemented=true, TASK-022 DONE; cascata specsmd executada.

V-022/F01–F20:40/40; regressão JDK21 preservada1652/0/0/0,28XML. Fontes/POM73,
JAR fixado e originais/negativos intactos; sem rebuild após aprovação. R17 inicial
continua sem causa estabelecida; nenhuma integração App/player/scheduler ou
reprodução de vídeo é alegada.23 bolts complete,0 in-progress,12 planned.
Unidade005/PHASE-05 IN PROGRESS, PHASE-06/07 TODO; TASK-020 e remoções da demo
preservadas. Sem push, outro IMP iniciado ou gates externos adicionais.

**Checkpoint anterior de preparação de fecho, histórico:**

**IMP-021 / 027-video — Test aprovado; fecho preparado para revisão (2026-12-01T12:24:07Z):**
O utilizador aprovou Test, V-022 e o [manual pessoal de Luis](../experiments/construction/027-video/test-manual-runs/20261201T122137Z-7f66fd5f/report.json):
sete etapas confirmadas, exit0, no JAR fixado76c61122…620b96. [Aceitação](../experiments/construction/027-video/test-acceptance-01/acceptance.json)
registada separadamente dos reports originais, que continuam intactos.
[Preparação de fecho](../memory-bank/bolts/027-video/closure-review.md) para revisão;
V-022/F01–F20:40/40 testes, regressão JDK21 preservada1652/0/0/0,28XML.
Nenhum rebuild ou alteração ao código aprovado nesta atualização documental.

Todas as cinco etapas aceites; bolt in-progress, current_stage=test,
completed=null. DONE depende de revisão final de Waheed e integração da versão
revista, ambas pendentes; não há gates externos adicionais. Sem integração
App/player/scheduler alegada; R17 inicial continua sem causa estabelecida.
22 bolts complete,1 in-progress,12 planned; TASK-022/PHASE-05 IN PROGRESS,
PHASE-06/07 TODO. Históricos, negativos, LOCAL-01 e remoções da demo preservados.
Sem fecho, commits, push ou início de outro IMP nesta autorização.

**Checkpoint anterior de preparação de Test, histórico:**

**IMP-021 / 027-video — Test técnico consolidado; manual pessoal pendente (2026-12-01T12:19:41Z):**
Implement aprovado. [Relatório Test](../memory-bank/bolts/027-video/ddd-03-test-report.md)
e [roteiro pessoal](../memory-bank/bolts/027-video/manual-humano.md) preparados.
V-022/F01–F20:20 famílias/40 testes; regressão JDK21 reutilizada por igualdade
por hash das73 fontes/POM:1652/0/0/0,28XML,1612 históricos+40 novos. JAR fixado
SHA-256 `76c61122deef69387e4fcd111d33957ed1139146d0212a7295b48afd71620b96`.
Ensaio automático do roteiro:7/7 etapas, exit0; não substitui manual humano.
Dois negativos do lançador JShell preservados, sem correção de produção.

current_stage=test, Model/Design/ADR/Implement aceites; Test não aprovado,
manual pessoal/Waheed/integração pendentes.22 bolts complete,1 in-progress,
12 planned; TASK-022/PHASE-05 IN PROGRESS, PHASE-06/07 TODO. Código aprovado,
históricos, negativos, remoções da demo e LOCAL-01 preservados; R17 inicial
sem causa estabelecida. Sem fecho/commits/push/outro IMP ou gates externos novos.

**Checkpoint anterior de Implement, histórico:**

**IMP-021 / 027-video — Implement para revisão (2026-11-30T18:54:26Z):**
ADR A01–A06 aprovada; [implementação](../memory-bank/bolts/027-video/implementation-walkthrough.md) apenas
em FrameAssembler.java/FrameAssemblerTest.java. Contexto confiado, janela C,
ring512/MAX, M→D→O, advanceTime/nextDeadline e sink controlado; sem ligação
App/player/scheduler ou alteração de componentes externos. F01–F20 cobertos
por40 testes novos com clock controlado/vetores independentes; malformados pelo
codec real, sem reflexão/Unsafe. Foco40/0/0/0 e clean verify JDK21 com
1652/0/0/0,28 XML; diferença+40 sobre1612 históricos, testes antigos intactos.

current_stage=implement, só Model/Design/ADR aceites; Implement por aprovar,
sem avanço a Test/fecho. V-022 consolidado, manual humano aplicável antes de
aprovar Test, revisão Waheed e integração pendentes.22 bolts complete,
1 in-progress,12 planned; TASK-022/PHASE-05 IN PROGRESS, PHASE-06/07 TODO.
LOCAL-01 permanece resolvido; originais/negativos e R17 inicial sem causa
estabelecida preservados. Sem commits/push/outro IMP ou gates externos novos.

**Checkpoint anterior de ADR, histórico:**

**IMP-021 / 027-video — revisão ADR para aprovação (2026-11-30T18:28:46Z):**
Design aprovado. [A01–A06](../memory-bank/bolts/027-video/adr-review.md) conferidos nas APIs reais;
sem impedimento para a biblioteca nos dois caminhos do ADD. StreamPacket clona
payload em cada acesso; revisão fixa uma cópia por entrada elegível, comparação
por bytes e fronteira tipada/codec. Contexto/tick/nextDeadline/sink são novos
contratos do assembler, sem alegar integração com timer/App/player.

Patch documental autorizado aplicado exatamente nos oito documentos; originais
e ensaios preservados. V-ADD na árvore real saída0/zero erros, validador
inalterado; LOCAL-01 resolvido **após** essa verificação. current_stage=adr,
só Model/Design em stages_completed; história004 planned, TASK-022 IN PROGRESS.
22 bolts complete,1 in-progress,12 planned. F01–F20/V-022 por executar; nenhum
Java/POM/teste alterado ou aplicação/Maven executados. Sem Implement/commits/
push/outro IMP. Regressão JDK21, manual humano aplicável antes de Test, revisão
Waheed e integração mantidos; nenhum gate externo adicional. R17 inicial
continua sem causa estabelecida; TASK-020/remoções da demo preservadas.

**Checkpoint anterior de Design, histórico:**

**IMP-021 / 027-video — Design para revisão (2026-11-30T16:41:23Z):**
Model e Q-C-53/54 aprovados; [Design](../memory-bank/bolts/027-video/ddd-02-technical-design.md) documental,
sem fontes Java lidos/analisados/alterados. Ordem manutenção→drenagem→overflow,
ring terminal512/Long.MAX_VALUE, APIs de contexto/tempo/saída e reentrância.
Expiração sem datagramas exige tick do chamador; nenhum scheduler/ligação
presumidos. Dois caminhos do ADD preservados, sem Implement/commits/push/outroIMP.

current_stage=design, apenas Model concluído; história004 planned.22 bolts
complete,1 in-progress,12 planned. F01–F20/V-022 por executar; TASK-022 IN PROGRESS,
PHASE-05 IN PROGRESS, PHASE-06/07 TODO. LOCAL-01 e negativos preservados;
correção documental proposta separada, não aplicada, V-ADD real não aprovado.
Regressão JDK21, manual humano aplicável antes de Test, revisão Waheed e
integração para fecho, sem gates externos adicionais. R17 causa desconhecida;
remoção da demo e pendências dos fechos anteriores mantidas.

**Checkpoint anterior de Model, histórico:**

**IMP-021 / 027-video — Model para revisão (2026-11-30T16:24:02Z):**
Utilizador selecionou opção1: iniciar027 apenas Model. [Modelo](../memory-bank/bolts/027-video/ddd-01-domain-model.md)
com Q-C-53/54 propostas: ordenação/retenção/overflow e conflitos/finalização/
contexto. Dois caminhos futuros do ADD; sem código lido/analisado/alterado,
Design/ADR/Implement, Java/Maven/testes, commits/push ou outro IMP.
F01–F20/V-022 por executar. V-ADD terminou por erro de parse pré-existente
na história008; **não aprovado**, negativo/diagnóstico preservados (LOCAL-01).

current_stage=model, stages_completed=[], completed=null; história004 planned.
22 bolts complete,1 in-progress,12 planned, segundo os metadados atuais.
TASK-022 IN PROGRESS só em Model; PHASE-05 IN PROGRESS e PHASE-06/07 TODO.
TASK-020 e limitações dos fechos anteriores preservadas. Fecho de027 exige
regressão JDK21/V-022, manual humano aplicável antes de aprovar Test, revisão
Waheed e integração; sem gates externos adicionais. Negativos/remoção da demo
e R17 inicial sem causa estabelecida mantidos.

**Checkpoint anterior, histórico:**

**IMP-019 / 026-video — Test aceite; bolt fechado (2026-11-28T19:55:07Z):**
Utilizador aprovou explicitamente Test, fecho do bolt e commit. Revalidação
OpenJDK 21.0.13.1/Maven 3.6.3: foco t14–t16 5/5, suíte pertinente 150/150,
completa 1599/1599, sem falhas/erros/skips. JaCoCo 0.8.12: 91,77% bundle
(7573/8252) e 81,58% linhas executáveis adicionadas (673/825), ambos >80%.
[Relatório](../memory-bank/bolts/026-video/ddd-03-test-report.md); bolt complete,
história 008 complete/implemented=true. Unidade 005-video permanece em progresso
e TASK-020 continua IN PROGRESS; este checkpoint não afirma manual humano,
revisão Denji ou integração. Total: 21 bolts complete, 0 in-progress, 14 planned.

**IMP-019 / 026-video — revisão ADR com impedimento (2026-11-28T15:37:32Z):**
Model/Design e Q-C-48/49 aprovados; A01–A08 conferidos nas APIs reais.
[Revisão](../memory-bank/bolts/026-video/adr-review.md): qualificação anterior ao nó
cabe na composição, mas faltam acesso ao owner, notificações de procura/revogação
e delegação de disponibilidade. Q-C-50 propõe oito caminhos (dois fontes e três
testes adicionais), sem ampliação aplicada. Os três caminhos do ADD mantêm-se.
UNWIRED recusado, sem alegar UDP; cleanup FAILED conservador, prazo global.

current_stage=adr, apenas Model/Design em stages_completed, história008 planned.
20 bolts complete,1 in-progress,14 planned; TASK-020 A/B concluídas, C ADR;
pai/PHASE-05 IN PROGRESS e PHASE-06/07 TODO. Sem Java alterado, aplicações,
Maven ou testes executados; javap apenas para assinaturas locais JDK21.
P01–P20/V-020-C por executar. Sem Implement/commits/push/outro IMP. Regressão
JDK21, manual humano aplicável antes de aprovar Test, Denji e integração para
fecho; nenhum gate externo novo. Negativos/remoção da demo/R17 inicial sem
causa estabelecida preservados;16MiB apenas raster.

**Checkpoint anterior de Design, histórico:**

**IMP-019 / 026-video — Design para revisão (2026-11-28T15:18:50Z):**
Model eQ-C-48/49 aprovados; apenas Design autorizado. [Design](../memory-bank/bolts/026-video/ddd-02-technical-design.md)
com aritmética exata de seq/timeline/cadência, deadlines relativos, retoma sem
burst e revalidação no owner e antes da leitura. W2, coordenador1, filas/heap
limitados, fairness e reservas partilhadas até conclusão física, shutdown global.
Todas as fontes qualificam antes de criar/start com routing; disponibilidade
publicada/retirada no owner real. Contratos de ligação propostos, não APIs
existentes presumidas: conferência A01–A08 emADR antes de qualquer código.

Só três caminhos do ADD. Sem leitura/análise de fontes, Java/testes/Maven,
Implement, commits/push ou outroIMP. P01–P20/V-020-C por executar;current_stage=design,
apenas Model concluído, história008 planned.20 bolts complete,1 in-progress,
14 planned; TASK-020 apenasA/B, C Design; pai/PHASE-05 IN PROGRESS.
Fecho exige regressãoJDK21, manual humano aplicável antes deTest, Denji e
integração;sem gates externos adicionais.16MiB apenas raster; negativos/demo
removida/R17 (causa original desconhecida) e limitações de media preservados.

**Checkpoint anterior de Model, histórico:**


**IMP-019 / 026-video — Model para revisão (2026-11-28T14:54:27Z):**
Iniciado por seleção explícita da opção1. [Modelo](../memory-bank/bolts/026-video/ddd-01-domain-model.md) preparado:
um produtor por stream, procura confirmada, posição/seq/timeline independentes,
cadência sem catch-up, pausa/retoma e EOF/loop, recursos físicos limitados.
Q-C-48/49 propostas de cadência/retoma e qualificação/ownership, por aprovar.
P01–P20/V-020-C não executados; baseline1582 e prova22687 JPEGs são de025,
não resultados deste produtor. current_stage=model, stages_completed=[],
história008 planned;20 bolts complete,1 in-progress,14 planned.

Somente Model/documentação: sem ler/analisar fontes, Java, Maven/testes,
Design/ADR/Implement, commits/push ou outro IMP. Três caminhos futuros do ADD;
sem antecipar UDP/forwarder/player. TASK-020 partesA/B concluídas, C apenasModel;
pai/PHASE-05 IN PROGRESS, PHASE-06/07 TODO. Fecho exige testes/regressãoJDK21,
manual humano aplicável, revisão Denji e integração, sem gates externos novos.
Exceção de delegação de025 não transferida; demo/negativos/R17 preservados.

**Checkpoint anterior, histórico:**


**IMP-018 / 025-video — concluído (2026-11-25T17:11:00Z):**
Leitor local MJPEG entregue e integrado em maine896643; [fecho](../memory-bank/bolts/025-video/closure-walkthrough.md).
1582/0/0/0 conferido, sem rebuild. JAR fixado e22687 frames completos verificados
(hashes,500/5965/8880/7342, comparação por frame, EOF e fecho único da entrada).
Negativo humano preservado; por instrução posterior do utilizador a execução
pessoal foi substituída por delegação em Codex neste fecho, nova run saída0.
Test aceite por essa condição; Denji reviu/aprovou a versão, confirmado pelo
utilizador. V-ADD0 erros, validador/demo/código aprovados preservados.
20 bolts/histórias complete,0 in-progress,15 planned. TASK-020 apenasA/B,
parteC/IMP-019 não iniciada; pai e PHASE-05 IN PROGRESS, PHASE-06/07 TODO.
Sem push;16MiB apenas raster e R17 original sem causa estabelecida.

**Checkpoint anterior, histórico:**


**IMP-018 — Test aceite por condição expressa; integração local a concluir (2026-11-25T17:06:50Z):**
Quatro binários completos com hashes aprovados,500/5965/8880/7342 frames,
cada Frame comparado, EOF/END e fecho único da entrada. [Prova nova](../experiments/construction/025-video/test-02/full-content-consolidation.json).
Sem rebuild: clean verify1582/0/0/0, JAR fixado e V-ADD conferidos pelo utilizador.
Negativo humano preservado (path sem /media, resposta sisim). O utilizador delegou
nova execução em Codex e autorizou commit/fecho se correto; run automática
saída0 satisfaz a condição. Não se afirma manual humano concluído. Denji reviu
e aprovou esta versão, confirmado explicitamente pelo utilizador.
[Autorização](../experiments/construction/025-video/test-02/acceptance-and-review.json).
Código/negativos/remoções da demo preservados; sem push ou IMP-019.
TASK-020 permanece IN PROGRESS atéA/B/C; integração local antes de marcar025 DONE.

**Checkpoint anterior de Test (histórico):**


**IMP-018 / 025-video — Test em curso, prova integral/manual pendentes (2026-11-25T16:50:39Z):**
Implement aprovado; apenas Test autorizado. [Relatório](../memory-bank/bolts/025-video/ddd-03-test-report.md).
Clean verify JDK21: **1582/0/0/0,23 XML,saída0**; novo JAR preservado com
SHA-256 `f9a3cb9cad6166d13e244a772398179731952fd8eb8ff0efe7b16a6f67b9787f`.
45 testes locais M01–M14 passam; V-020-B continua pendente da leitura dos
quatro conteúdos completos pelo novo VideoSource e do manual humano aplicável.
Ponteiros LFS/cache ausente: sem novos resultados integrais de hash/count/EOF/
cleanup; fixtures equivalentes não os substituem. [Manual preparado](../experiments/construction/025-video/manual-instructions.md),
ensaio técnico pendente por media ausente, sem execução humana presumida.

Os seis problemas V-ADD foram resolvidos pelo patch de3 paths explicitamente
autorizado: fences dos dois templates e referências históricas removidas da
demo. [Validação atual](../experiments/construction/025-video/test-01/v-add-after-patch.md):
**zero erros**, sem alterar/enfraquecer o validador nem repor a demo.
Código aprovado, históricos/negativos e limitação R17 preservados;16MiB
apenas raster. Sem pedido de aprovação Test, fecho, commits/push ou IMP-019.
Revisão final Denji e integração pendentes; TASK-020 só apósA/B/C. Sem gates
externos adicionais; PHASE-05 IN PROGRESS, PHASE-06/07 TODO mantidas.

**Checkpoint anterior de Implement (histórico):**


**IMP-018 / 025-video — Implement pendente de revisão (2026-11-25T16:28:55Z):**
ADR e A05/A06 aprovados; implementados apenas VideoSource.java e
VideoSourceTest.java. [Walkthrough](../memory-bank/bolts/025-video/implementation-walkthrough.md): leitura pull de5ASCII+LJPEG,
paths admitidos, JPEG validado, Frame imutável, guardas antes de decode,
cleanup de cada recurso distinto e erro primário preservado. Raster destino
≤16MiB; não é limite da memória total do decoder/JVM.

Verificações de Implement JDK21: **45 novos testes e regressão incremental
1582/0/0/0, 23 XML (1537 históricos +45 novos)**. Negativo inicial de compilação
preservado e corrigido só no teste. M01–M14 exercitados; V-020-B consolidado
e etapa Test pendentes. Os quatro vídeos estão como ponteiros LFS nesta
checkout: não se executou a leitura integral dos22687 JPEGs com o novo leitor.
Dimensões aprovadas verificadas com fixtures independentes e decoder real.

Seis problemas V-ADD continuam pendentes antes do fecho, sem validação
aprovada; remoções da demo preservadas. Sem Test, fecho, commits/push,
configuração/protocolo, pacing/loop/emissão ou outro IMP. Manual humano
aplicável, revisão final Denji e integração continuam por cumprir;
TASK-020 apenas fecha com A/B/C. Sem gates externos adicionais.
19 bolts complete,1 in-progress,15 planned; histórias19 complete,1 in-progress,
15 planned. R17 inicial continua sem causa estabelecida.

**Checkpoint anterior de ADR (histórico):**


**IMP-018 / 025-video — revisão ADR para aprovação (2026-11-25T16:00:22Z):**
Model eDesign/guardas aprovados; apenas revisão ADR autorizada.
[Revisão](../memory-bank/bolts/025-video/adr-review.md) confere fontes e APIs
JDK21 reais:paths,ownership,ImageReader/ImageReadParam,destino ecleanup.
Sem impedimento de API/ampliação identificado;A01–A08 concretizam o Design.
A05/A06 apresentam duas precisões antes de código:retorno nulo/distinto de
ImageReader com destino explícito é falha inesperada,e imagem extra também
exige cleanup (teto conservador6,no ramo anormal). Sem Implement/aprovaçãoADR.
16MiB limitam raster,não heap total;M01–M14/V-020-B continuam por executar.
Seis problemas V-ADD pendentes antes do fecho,validação não aprovada;remoção
da demo preservada. Dois caminhos VideoSource.java/VideoSourceTest.java.
Sem alteração Java,configuração/protocolo,pacing/loop/emissão,commits ou push.
Fecho:regressãoJDK21,manual aplicável,Denji e integração;TASK-020 só apósA/B/C.
19 bolts complete,1 in-progress,15 planned;nenhum novo gate externo.

**Checkpoint anterior de Design (histórico):**


**IMP-018 / 025-video — Design para revisão (2026-11-25T15:46:47Z):**
Model eIMP-018-LOCAL-01/02 aprovados; apenas Design autorizado.
[Design](../memory-bank/bolts/025-video/ddd-02-technical-design.md): API pull/síncrona,ownership/fecho/erro primário,
zero progresso com falha imediata e limites4096×4096/4194304pixels antes
de decode. Raster de destino≤16MiB;compatível com os22687 registos da
auditoria anterior (A384×288,B/C/D640×360),sem novo decode ou teste.
M01–M14/V-020-B continuam por executar. Dois caminhos VideoSource.java/
VideoSourceTest.java,sem configuração/protocolo,pacing,loop ou emissão.
[Seis pendências V-ADD](../experiments/construction/025-video/design-01/v-add-pendencias.md)
a resolver antes do fecho;validação não aprovada. Remoções da demo preservadas.
19 bolts complete,1 in-progress,15 planned;apenas Model concluído.
Sem leitura/análise/alteração de fontes,Implement,Java/Maven,commits ou push.
Fecho exige testes/regressãoJDK21,manual humano aplicável,Denji e integração.
TASK-020 só fecha apósA/B/C;sem gates externos adicionais.

**Checkpoint anterior de Model (histórico):**


**IMP-018 / 025-video — Model para revisão (2026-11-25T15:32:21Z):**
iniciado por instrução do utilizador após009-arvores/011-video complete.
[Modelo](../memory-bank/bolts/025-video/ddd-01-domain-model.md): leitor sequencial
5ASCII+LJPEG,limites,EOF/erro terminal,fecho e isolamento; propostas locais01/02
por aprovar. M01–M14/V-020-B por executar. Nenhuma etapa aprovada;sem leitura/
análise de fontes,Java,Maven,Design/ADR/Implement/Test,commits ou push.
Totais atuais:19 bolts complete,1 in-progress,15 planned;histórias19 complete/
16 planned. TASK-020 pai e PHASE-05 continuam IN PROGRESS,PHASE-06/07 TODO.
LOCAL-03 sem cópia runtime,LOCAL-04/G-MEDIA-DISTRIBUTION permanecem pendentes
como antes;sem gates externos adicionais. Remoções locais da demo preservadas.

**Registos de fecho anteriores (históricos):**


**IMP-017 / 011-video — complete;TASK-020 parte A concluída:**integração local
main8a91d9fbf0bd1de60f1d29e5576625c9b8320c81 comprovada,598 caminhos/hashes/modos,
quatro ponteiros LFS e459820128 bytes reais materializados do cache local;
V-ADD extraído0 erros. Test/G-MEDIA técnicos aprovados:22687 JPEGs e16 fronteiras,
quatro conteúdos distintos;manual Francisco13/7 etapas e revisão final Denji
confirmados pelo utilizador. [Fecho](../memory-bank/bolts/011-video/closure-walkthrough.md),
[integração](../experiments/construction/011-video/integration-proof-01/integration-summary.md).
História complete/implemented=true. TASK-020 inteira permanece IN PROGRESS,
unidade005-video e PHASE-05 em progresso;partes B/C não iniciadas.
Total:19 bolts/histórias complete,0 in-progress,16 planned;nenhum novo IMP iniciado.
LOCAL-03:cópia/hash para Projeto/media posterior,não instalada. LOCAL-04 e
G-MEDIA-DISTRIBUTION abertos para TASK-030:créditos B presentes mas ilegíveis,
sem aprovação de atribuição adequada,legibilidade,redistribuição/publicação ou
licença inventada de A. Quota/orçamento pendentes antes de publicar.
Originais,negativos,manual parcial e avisos de whitespace preservados;sem Java/
perfis/POM/fixtures/demo ou media alterados no fecho. Homebrew separado,sem
intervenção;sem uploads/push. Apenas fecho documental/evidência autorizado.
Registo de fecho anterior:

**IMP-016 / 010-video / TASK-019 — concluído:** integrado localmente em main72c9f92;
bolt/história complete,implemented=true,TASK-019 DONE por autorização de fecho.
[Fecho](../memory-bank/bolts/010-video/closure-walkthrough.md),
[commit verificado](../experiments/construction/010-video/commit-verification-01/README.md),
[integração](../experiments/construction/010-video/integration-verification-01/README.md).
Test clean verify1537/0/0/0,22 XML,78 U01–U08/V-019,manual humano Francisco24 e
revisão final Denji aprovados. Código/JAR intactos,sem repetir build/manual.
JAR SHA-256:588bd8e5f85c880666beab1a2033c8f100f3bd37e79d2d83ed4d15ec322ac3a2.
Unidade005-video/PHASE-05 em progresso;nenhum outro IMP iniciado.18 bolts complete,
0 in-progress,17 planned. IDs locais,demo/negativos preservados,target/ excluído,
fecho documental sem alterações Java ou push. Bloco datado da demo seguinte histórico.

**Preparação do checkpoint — 2026-11-22T23:40:32Z:** bolt de apoio
`DEMO-001-checkpoint-phase04` (`memory-bank/demonstrations/DEMO-001-checkpoint-phase04/bolt.md`, removido),
separado dos35 incrementos funcionais. Protótipo **em curso/pausado por pedido
do utilizador**, para continuar noutra iteração. Código da ferramenta em demo/,
sem alteração a produção/testes/CORE. Cenário1: uma run PASS31/31; cenário2:
última run FAIL (STARTED→FAILURE PATH_CHANGED, sem SUCCESS da troca por qualidade),
com cleanup completo; cenário3 não executado. Não há três runs consecutivas
da versão final nem aceitação da demo. Negativo NO_ROUTE da CLI preservado,
causa não estabelecida; R17 histórico igualmente sem causa, sem os confundir.
Guião preliminar: `demo/DEMO.md` (removido) · Matriz: `demo/MATRIX.md` (removido) ·
Retoma e evidência: `memory-bank/demonstrations/DEMO-001-checkpoint-phase04/HANDOFF.md` (removido).
PHASE-01–04 DONE e PHASE-05–07 TODO mantidos.


Data de criação do plano: 26-10-2026. Estado global da implementação: IN PROGRESS. PHASE-01 e TASK-001–004 concluídas por pedido explícito do utilizador; TASK-005 concluída; PHASE-02 DONE, incluindo EXTRA-01 de controlo, após aceitação final explícita do utilizador. PHASE-03 DONE: TASK-010–013 DONE; PHASE-04 DONE, TASK-014 e TASK-015 DONE após Test, revisão final e integração; TASK-016 DONE após Test/manual Luis/revisão Fillmore/integração; TASK-017 DONE em 2026-11-22T17:47:01Z (Test com JAR novo + validador PASS + revisão confirmada pelo utilizador) e TASK-018 DONE em 2026-11-22T17:12:18Z após validação validador-bolt PASS e autorização explícita do utilizador; PHASE-05 IN PROGRESS: TASK-019, TASK-020, TASK-021 e TASK-024 DONE; TASK-022 IN PROGRESS e TASK-023 TODO; PHASE-06 DONE por fecho administrativo: TASK-025 e TASK-028 DONE, TASK-026 e TASK-027 IN PROGRESS; PHASE-07 e TASK-029–031 TODO. TASK-009 DONE após Test, revisão final e integração. TASK-008 DONE após Test, revisão final e integração; TASK-007 DONE; TASK-006 DONE; TASK-032 DONE, após Test aprovado, revisão final por Luis e integração em main. Estados permitidos: TODO, IN PROGRESS, BLOCKED, DONE.

**Utilizador da distribuição histórica:** [Fillmore](team/FILLMORE.md). Nesta revisão de IMP-002, o utilizador/revisor humano é Luis. TASK-006 está concluída após TASK-032, com revisão atribuída a Waheed confirmada pelo utilizador. TASK-007 está DONE após Test/manual humano, revisão final de Denji aprovada e integração local em main (8db7b78). Na TASK-005, Fillmore é o revisor atribuído e Waheed o responsável previsto na distribuição.

**Fechos anteriores e estado reconciliado:**
IMP-013/008-arvores/TASK-016 concluído após integração em main 447ae4b.
Bolt/história complete,implemented=true,TASK-016 DONE. Test1419/0/0/0,20 XML,
V-016/R01–R18,manual humano Luis7etapas/28checks e revisão final Fillmore
aprovados. [Fecho](../memory-bank/bolts/008-arvores/closure-walkthrough.md). Código/JAR/hashes/negativos preservados;
R17 inicial continua sem causa estabelecida e métricas controladas não a
demonstram. Estado reconciliado em 2026-11-22T23:10:04Z: **024-arvores/IMP-014 e 009-arvores/IMP-015 complete; TASK-017/018 DONE**, com V-017/S01–S18 e V-018 executadas. Manual humano e Test aprovados; revisão final de Waheed das duas versões confirmada pelo utilizador. Integração em main comprovada pelos PRs #5 (ce76726) e #6 (1ee8db6). Regressão atual JDK21: **1459/0/0/0, 21 XML**. PHASE-04/unidade004 **DONE/complete**, com coordenação de Fillmore e revisão dos três membros confirmadas pelo utilizador. Total: **17 bolts complete, 0 in-progress, 18 planned**; nenhum novo IMP iniciado. Negativos e hashes preservados. R17 inicial continua sem causa estabelecida; a integração com métricas controladas não demonstra a sua causa. G-ASSESSMENTS mantém a pendência de informação docente sobre data/conteúdo; o marco técnico concluído não prova avaliação ou submissão externa. [Evidência e proveniência das confirmações](../experiments/construction/024-arvores/closure-reconciliation-01/README.md).


**Histórico anterior de fechos:** [TASK-034](tasks/PHASE-02/TASK-034.md), DONE. IMP-035/V-034:1113 testes, manual Luis66 e aceitação final; versão15efdf2/documentaçãoff0ef0b integradas em main antes do fecho. [Fecho](../memory-bank/bolts/035-overlay-extra/closure-walkthrough.md). Último fecho:005-rotas/IMP-007/TASK-010, integração local f990503, Test1176/manual02/revisão final Fillmore cumpridos; Q-C-25 resolvida. Atual:021-rotas/IMP-008 fechado após integração comprovada; TASK-011 DONE.

Histórico anterior à TASK-005 — revisão de prontidão em 27-10-2026: [implementação, build repetido e pendências](../experiments/phase-01-readiness-review.md). Os 131 testes voltaram a passar e não foi identificado bloqueio ao início de TASK-005; PHASE-02 permanece TODO.

Histórico anterior à TASK-005 — correção posterior, por pedido explícito do utilizador: **bootstrap exclusivamente para localização inicial dos vizinhos**. Contrato/código/fixtures e tarefas futuras corrigidos por ADR-013; sem registo vivo, leases, renovações ou avisos de saída no bootstrap. [Evidência atual](../experiments/bootstrap-discovery-correction.md): 131 testes aprovados, 16 tipos ativos, código 3 retirado. PHASE-01 permanece DONE; PHASE-02 não foi iniciada.

Handoff histórico da correção: partir da revisão 4105429a76f67a5acf0579db8719b0ba2460b549 com as notas locais da revisão de prontidão preservadas. Alterados apenas contrato/codec/testes/fixtures e documentação necessária; removido o placeholder vazio NodeRegistry. Build clean package offline com Java 21 passou em 27-10-2026 às 14:34:31 UTC. Sem bloqueios; abrir TASK-005 quando pedida a sua implementação. Os resultados originais das tarefas conservam-se como histórico, com notas apontando para ADR-013.

Distribuição de trabalho: [coordenação e matriz completa](team/00-COORDINATION.md); [Waheed](team/WAHEED.md), [Fillmore](team/FILLMORE.md) e [Denji](team/DENJI.md). A TASK-005 tem Waheed como responsável atribuído e Fillmore como revisor atribuído. TASK-006, atribuída a Fillmore e com Waheed como revisor, está DONE após TASK-032 e confirmação da revisão pelo utilizador. As atribuições não substituem a evidência técnica nem alteram os estados das tarefas. Estados continuam exclusivamente nos TASK e nesta tabela; os documentos pessoais são filas de trabalho, não cópias do progresso.

Handoff da distribuição (27-10-2026, base 2e58ef5): criados quatro Markdown em docs/team/, metadados nas 27 TASK futuras e ligações/regras de revisão nos documentos gerais/fases. Validação documental confirmou cobertura, atribuições sem auto-revisão, dependências sem ciclos e referências válidas; código/CORE preservados. Não foram executados build/testes Java nesta alteração exclusivamente documental. Não há implementação em curso por efeito desta distribuição.

## Fases

Estado atual: PHASE-01–04 DONE, PHASE-05 IN PROGRESS, PHASE-06 DONE por fecho administrativo e PHASE-07 TODO. Os relatos datados seguintes preservam a sequência histórica.

### Histórico dos fechos anteriores

Estado Construction atual — IMP-001: Plan/Implement/Test concluídos e resultados
do checkpoint 4 aprovados pelo utilizador, com registo em 2026-11-03T21:40:56Z.
[Checkpoint 5 aprovado e concluído](../memory-bank/bolts/001-base-validada/closure-walkthrough.md)
em 2026-11-03T21:56:48Z, após integração da versão revista em main por fast-forward
(d65f94740ef95ffc67d312f7fbccac7575c86f7a). IMP-001 DONE; bolt/história/unidade
001-base-validada complete, com implemented=true na história. A verificação
não reimplementou TASK-001–005 nem promove requisitos globais a DONE.
Incremento anterior fechado: IMP-002/019-overlay/TASK-032, DONE em 2026-11-04T10:33:12Z, com cinco
etapas concluídas e Test aprovado explicitamente em 2026-11-04T10:19:06Z (registo).
824 testes completos aprovados; execução pessoal por Luis em 2026-11-04T10:15:14Z,
25 CHECK_PASS/MANUAL_PASS e saída Java 0 confirmados. [Fecho concluído](../memory-bank/bolts/019-overlay/closure-walkthrough.md).
G-REVIEW-032 cumprido: revisão final por Luis, distinta da autoria do agente Codex,
e integração em main do commit 09a068f68eca473451e1e80a045c1cf9cf15a1b2.
Fecho pela cascata specsmd após integração. Nenhum outro IMP iniciado.
Código/JAR/XML/execução do agente preservados; log pessoal de Luis separado.

Último incremento fechado: IMP-003/002-overlay/TASK-006, DONE em 2026-11-04T14:18:23Z, iniciado
em 2026-11-04T10:40:58Z. Model aprovado em 2026-11-04T10:50:52Z, incluindo Q-C-04.
[Design preparado para revisão](../memory-bank/bolts/002-overlay/ddd-02-technical-design.md)
em 2026-11-04T11:04:53Z, aprovado em 2026-11-04T11:25:40Z, incluindo requestClose/close compatível.
[Revisão ADR preparada](../memory-bank/bolts/002-overlay/adr-review.md) em 2026-11-04T11:29:33Z:
conformidade com 013/014/015/017/020, alterações internas justificadas, limites e
M01–M18 preservados; sem inviabilidade/divergência material identificada nesta inspeção.
Revisão ADR aprovada em 2026-11-04T11:37:45Z; Implement autorizado e [preparado](../memory-bank/bolts/002-overlay/implementation-walkthrough.md)
em 2026-11-04T12:08:01Z. Cinco ficheiros +1226/−35; 150 hashes restantes e os 18 testes
anteriores de transporte preservados. Último incremento: 856 testes (740+66+31+19),
zero falhas/erros/skips no incremento. Implement aprovado em 2026-11-04T12:18:01Z.
[Relatório Test para revisão](../memory-bank/bolts/002-overlay/ddd-03-test-report.md): clean verify
em 2026-11-04T12:18:10Z, 856 testes/zero falhas; manual Codex em 2026-11-04T12:22:53Z,
34 CHECK_PASS/MANUAL_PASS/saída 0. M01–M18/V-006 com execução técnica local.
Os 155 hashes estão congelados durante Test; listas target/ geradas separadas.
Test aprovado, com registo em 2026-11-04T14:05:14Z, incluindo execução pessoal por Luis
em 2026-11-04T13:58:36Z–13:58:38Z: 34 CHECK_PASS/MANUAL_PASS/JAVA_EXIT=0, mesmo JAR.
[Log pessoal preservado](../experiments/construction/002-overlay/test-manual-luis.log),
separado do agente. [Fecho concluído](../memory-bank/bolts/002-overlay/closure-walkthrough.md).
Revisão final atribuída a Waheed confirmada pelo utilizador — «fecha o bolt, a revisão esta feita» —
com registo em 2026-11-04T14:18:23Z. Versão revista 03345e9e1ab56ec04302676cca6fce32d168223d integrada em main antes do fecho.
Cascata specsmd: bolt/história complete, implemented=true; TASK-006 DONE.
Unidade mantém in-progress; 003-overlay/IMP-004 continua planned, nenhum outro IMP iniciado.

Histórico do início: IMP-004/003-overlay/TASK-007, IN PROGRESS em Model, iniciado em
2026-11-10T14:01:42Z, base Denji 26aaa4ae6775e9c78e1d7658472ccaca0b376427.
[Modelo concreto](../memory-bank/bolts/003-overlay/ddd-01-domain-model.md) preparado em 2026-11-10T14:11:43Z:
entidades/estados, descoberta inicial, um canal confirmado por par, direção do
iniciador, identidade UDP após handshake, reconexão direta e M01–M22 planeados.
155 hashes de Projeto/ preservados; três ficheiros autorizados vazios. Não há
execução V-007/build/regressão/manual nova. Model ainda não aprovado; parar antes
de Design/ADR/Implement/Test. Revisor final atribuído Denji; revisão e integração
antes de DONE. Nenhum outro IMP iniciado nesta continuação, sem commits/push.

[Resultados de IMP-001](../memory-bank/bolts/001-base-validada/test-walkthrough.md):
149 testes aprovados (65+66+18), 45 fixtures, 16 tipos ativos, V-ADD sem erros
e 22 checks manuais. Execução por Luis: [log original preservado](../experiments/construction/001-base-validada/manual-smoke-luis.log),
22 CHECK_PASS e MANUAL_PASS. Naquele incremento, POM/fontes/configuração/fixtures/testes intactos;
a lista gerada createdFiles.lst mudou apenas localmente em Projeto/target/ e
foi excluída dos commits. Inception e IMP-001 em commits separados, com
[proveniência](../experiments/construction/001-base-validada/inception-commit-provenance.json)
e [integração comprovada](../experiments/construction/001-base-validada/integration-proof.json).
DoD preservada; sem GUI/CORE, deploy ou upload presumidos.

| Fase | Tarefas | Estado | Dependência / gate |
|---|---|---|---|
| [PHASE-01](phases/PHASE-01-FOUNDATION.md) | TASK-001–TASK-004 | DONE | quatro tarefas e critérios da fase concluídos |
| [PHASE-02](phases/PHASE-02-OVERLAY.md) | TASK-005–TASK-009, TASK-032 e EXTRA-01/TASK-033–034 | DONE, incluindo EXTRA-01 de controlo. [Fecho](phases/PHASE-02-CLOSURE-REVIEW.md) | PHASE-01 DONE |
| [PHASE-03](phases/PHASE-03-ROUTING.md) | TASK-010–TASK-013 | DONE | PHASE-02 DONE |
| [PHASE-04](phases/PHASE-04-FLOW-MANAGEMENT.md) | TASK-014–TASK-018 | DONE — TASK-014–018, manual/Test/Waheed, coordenação e integração confirmados; regressão atual 1459/0/0/0 | PHASE-03 DONE |
| [PHASE-05](phases/PHASE-05-STREAMING.md) | TASK-019–TASK-024 | IN PROGRESS — TASK-019/020/021/024 DONE; TASK-022 IN PROGRESS; TASK-023 TODO | PHASE-04 DONE |
| [PHASE-06](phases/PHASE-06-CORE-VALIDATION.md) | TASK-025–TASK-028 | DONE por fecho administrativo | Pendências de V-026-B e V-027 preservadas |
| [PHASE-07](phases/PHASE-07-DELIVERY.md) | TASK-029–TASK-031 | IN PROGRESS | PHASE-06 encerrada administrativamente |

## Tarefas

| ID | Objetivo | Dependências | Estado | Validação / evidência |
|---|---|---|---|---|
| [TASK-001](tasks/PHASE-01/TASK-001.md) | Validar a base Java e configurar testes | nenhuma | DONE | V-001: EXECUTADA; [baseline](../experiments/build-baseline.md); zero testes funcionais |
| [TASK-002](tasks/PHASE-01/TASK-002.md) | Fixar contratos, fixtures e decisões pendentes | TASK-001 | DONE | V-002: EXECUTADA; [contratos, fixtures e recursos](../experiments/task-002-contract-review.md) |
| [TASK-003](tasks/PHASE-01/TASK-003.md) | Carregar e validar configurações de nós, grafo e streams | TASK-001, TASK-002 | DONE | V-003: EXECUTADA; [65 testes, build e controlo negativo](../experiments/task-003-configuration-validation.md) |
| [TASK-004](tasks/PHASE-01/TASK-004.md) | Codificar e descodificar mensagens de controlo v1 | TASK-002, TASK-003 | DONE | V-004: EXECUTADA; [66 casos do codec e 131 no build](../experiments/task-004-codec-validation.md) |
| [TASK-005](tasks/PHASE-02/TASK-005.md) | Estabelecer transporte TCP full-duplex com recursos limitados | TASK-004 | DONE | [V-005: 18 testes TCP, 149 no build](../experiments/task-005-transport-validation.md) |
| [TASK-032](tasks/PHASE-02/TASK-032.md) | Parametrização operacional validada | TASK-003, TASK-005 | DONE | V-032: 824 testes e manual Luis/25 checks; revisão final por Luis e versão revista integrada em main |
| [TASK-006](tasks/PHASE-02/TASK-006.md) | Fornecer localização inicial dos vizinhos configurados | TASK-003, TASK-005, TASK-032 | DONE | V-006: 856 testes; manuais Codex/Luis, 34 checks/saída 0 cada; revisão final confirmada pelo utilizador, versão revista integrada em main e bolt complete |
| [TASK-007](tasks/PHASE-02/TASK-007.md) | Gerir handshake, unicidade e reconexão de vizinhos | TASK-005, TASK-006 | DONE | V-007/Test aprovados; clean verify 903 testes, manual Francisco 49 checks; revisão Denji e integração local 8db7b78; bolt complete |
| [TASK-008](tasks/PHASE-02/TASK-008.md) | Compor o processo overlay e encerrar de forma previsível | TASK-003, TASK-006, TASK-007 | DONE | V-008 e clean verify 981/zero falhas, manual de Luis e verificação complementar, V-ADD aprovado, revisão Waheed confirmada pelo utilizador e integração em main |
| [TASK-009](tasks/PHASE-02/TASK-009.md) | Preparar evidência do primeiro marco intermédio | TASK-008 | DONE | V-009 técnico aceite em Test, dispensa Q-C-15, revisão final confirmada e integração em main. [Evidência](../memory-bank/bolts/004-overlay/test-walkthrough.md) |
| [TASK-033 — Extra A](tasks/PHASE-02/TASK-033.md) | Aprender candidatos através dos vizinhos | TASK-009 | DONE | V-033: 1065 testes; manual Luis/53 checks; Test e revisão técnica aceites; integração em main local f650be0 |
| [TASK-034 — Extra B](tasks/PHASE-02/TASK-034.md) | Reparar ligações com a cache aprendida | TASK-033 | DONE | V-034/1113 testes; manual Luis66/SIGKILL real; Test/aceitação final e integração em main comprovados |
| [TASK-035 — Correção pós-fecho](tasks/PHASE-02/TASK-035.md) | Aprender candidatos após perda de redundância | TASK-034 | DONE | V-035 aprovado, manual 9/9 e integração em `main` local. [Fecho](../memory-bank/bolts/036-overlay/closure-walkthrough.md) |
| [TASK-010](tasks/PHASE-03/TASK-010.md) | Medir RTT e publicar falhas de vizinhança | TASK-007, TASK-008, TASK-009, TASK-034 | DONE | Fechado; Test1176/manual Francisco/revisão Fillmore e integração f990503 cumpridos |
| [TASK-011](tasks/PHASE-03/TASK-011.md) | Modelar candidatos, custos e snapshots por stream | TASK-003, TASK-010 | DONE | [V-011/Test1211,manual Luis43,revisão final e integração3b7aa74](../memory-bank/bolts/021-rotas/closure-walkthrough.md) |
| [TASK-012](tasks/PHASE-03/TASK-012.md) | Difundir anúncios e construir catálogo e rotas | TASK-007, TASK-010, TASK-011 | DONE | [V-012/Test1256,manual Luis53,revisão Denji e integração](../memory-bank/bolts/006-rotas/closure-walkthrough.md) |
| [TASK-013](tasks/PHASE-03/TASK-013.md) | Diagnosticar percursos pela tabela de rotas | TASK-008, TASK-012 | DONE | [V-013/Test1296,manual Luis34,revisão Luis e integração](../memory-bank/bolts/022-rotas/closure-walkthrough.md) |
| [TASK-014](tasks/PHASE-04/TASK-014.md) | Ativar árvores com ACK e procura agregada | TASK-011, TASK-012, TASK-013 | DONE | Test1328/0/0/0, manual Francisco24, revisão final Waheed e integração37fa863; [fecho](../memory-bank/bolts/007-arvores/closure-walkthrough.md) |
| [TASK-015](tasks/PHASE-04/TASK-015.md) | Podar ramos, renovar leases e remover procura abandonada | TASK-010, TASK-014 | DONE | [Fecho IMP-012](../memory-bank/bolts/023-arvores/closure-walkthrough.md):1379/0/0/0,19 XML,Francisco30,Denji,integração4d18d1d |
| [TASK-016](tasks/PHASE-04/TASK-016.md) | Recuperar árvores após falha de upstream | TASK-012, TASK-014, TASK-015 | DONE | V-016/Test1419,Luis7/28,Fillmore,integração447ae4b; [fecho](../memory-bank/bolts/008-arvores/closure-walkthrough.md) |
| [TASK-017](tasks/PHASE-04/TASK-017.md) | Adaptar rota por RTT com histerese e troca confirmada | TASK-010, TASK-016 | DONE em 2026-11-22T17:47:01Z — Test com JAR novo (clean verify 1459/0/0/0, 21 XML, JAR dc192971…ab920f; V-017 S01–S18 34/34 + 6 compat), validador PASS, revisão confirmada pelo utilizador | V-017: EXECUTADA com sucesso — [relatório](../memory-bank/bolts/024-arvores/ddd-03-test-report.md) |
| [TASK-018](tasks/PHASE-04/TASK-018.md) | Preparar o segundo marco com árvores e adaptação | TASK-009, TASK-013, TASK-015, TASK-016, TASK-017 | DONE em 2026-11-22T17:12:18Z — bolt 009-arvores/IMP-015 complete; V-018 run 20261122T164428Z-f6n15e PASS 44/44, mvn test 1459/0/0/0, validador-bolt PASS (reexecução 20261122T165306Z-2hy8eu 44/44); DONE autorizado pelo utilizador | V-018: EXECUTADA com sucesso — [evidência](../memory-bank/bolts/009-arvores/test-walkthrough.md), [fecho](../memory-bank/bolts/009-arvores/closure-walkthrough.md) |
| [TASK-019](tasks/PHASE-05/TASK-019.md) | Definir codec UDP e fragmentação de frames | TASK-002, TASK-004, TASK-011, TASK-018 | DONE | V-019:78 U01–U08;Test1537/0/0/0;Francisco24;Denji;main72c9f92 |
| [TASK-020](tasks/PHASE-05/TASK-020.md) | Ler fontes MJPEG e controlar ritmo de publicação | TASK-002, TASK-003, TASK-019 | DONE | Partes A/B/C; complemento humano do produtor 6/6; aprovação explícita Denji; IMP-023-LOCAL-01 CLOSED |
| [TASK-021](tasks/PHASE-05/TASK-021.md) | Reencaminhar e replicar datagramas pela árvore ativa | TASK-014, TASK-015, TASK-016, TASK-017, TASK-019 | DONE — aceite pelo utilizador em 2026-11-28; suíte 1612/1612, JaCoCo 89,69% | V-021: executada e aceite; sem reprodução manual nem merge em `main` |
| [TASK-022](tasks/PHASE-05/TASK-022.md) | Reconstituir frames com buffers e prazo limitados | TASK-019, TASK-021 | IN PROGRESS | Implement para revisão; F01–F20:40/40; V-022 consolidado pendente |
| [TASK-023](tasks/PHASE-05/TASK-023.md) | Apresentar catálogo e vídeo numa janela Swing | TASK-012, TASK-022 | TODO | V-023: NÃO EXECUTADO |
| [TASK-024](tasks/PHASE-05/TASK-024.md) | Integrar duas origens e quatro streams ponta a ponta | TASK-008, TASK-018, TASK-020, TASK-021, TASK-022, TASK-023 | DONE | V-024/Test global aprovado; I23/G-GUI 9/9; 1721/0/0/0, 33 XML; Waheed; integrada localmente em main 2867c0d |
| [TASK-025](tasks/PHASE-06/TASK-025.md) | Preparar CORE e comprovar replicação no cenário de quatro nós | TASK-024 | DONE | V-025-A e V-025-B aprovados, parecer final de Denji e [integração local](../memory-bank/bolts/029-core/closure-walkthrough.md). |
| [TASK-026](tasks/PHASE-06/TASK-026.md) | Demonstrar alternativas e adaptação no cenário de seis nós | TASK-025 | IN PROGRESS | V-026-A concluído. 030-core fechado por confirmação de Luis. Evidência de V-026-B por arquivar. |
| [TASK-027](tasks/PHASE-06/TASK-027.md) | Validar cenário complexo com duas origens e cinco clientes | TASK-026 | IN PROGRESS (critérios não satisfeitos) | V-027: 3 FAIL, 1 INCONCLUSIVE; bolt fechado administrativamente. [Matriz](../memory-bank/bolts/016-core/test-walkthrough.md) |
| [TASK-028](tasks/PHASE-06/TASK-028.md) | Recolher métricas e avaliar resultados e limites | TASK-025, TASK-026, TASK-027 | DONE | V-028: EXECUTADA E APROVADA — 6/6 oráculos, 8/8 testes offline PASS; [fecho](../memory-bank/bolts/031-core/closure-walkthrough.md) |
| [TASK-029](tasks/PHASE-07/TASK-029.md) | Escrever artigo com protocolos e avaliação crítica | TASK-028 | IN PROGRESS | Implement para revisão. V-029: NÃO EXECUTADO |
| [TASK-030](tasks/PHASE-07/TASK-030.md) | Empacotar código e verificar reprodução da entrega | TASK-029 | TODO | V-030: NÃO EXECUTADO |
| [TASK-031](tasks/PHASE-07/TASK-031.md) | Preparar defesa e checklist de submissão humana | TASK-009, TASK-018, TASK-030 | TODO | V-031: NÃO EXECUTADO |

## Gates e bloqueios

| Informação pendente | Tarefa responsável | Condição de desbloqueio | Estado inicial |
|---|---|---|---|
| Recurso MJPEG e preparação dos quatro conteúdos | TASK-020 / TASK-030 | Perfil/hash docente confirmados; preparar B/C/D e verificar redistribuição | Acesso/formato confirmados em TASK-002; gates futuros de preparação/entrega |
| Instruções docentes adicionais sobre áudio/texto ou compatibilidade de protocolo | H-01/H-10 | Utilizador respondeu sem indicações adicionais conhecidas | Hipóteses mantidas, sem confirmação formal docente |
| Datas/conteúdo das duas avaliações | TASK-009 / TASK-018 | Informação docente e roteiro alinhado | Pendente |
| Runtime/GUI/volumes CORE | TASK-025 | Verificação no ambiente real | Verificado e confirmado por Luis em 014-core; V-025-B continua pendente |
| Turno, grupo e prazo | TASK-030 / TASK-031 | Informação real fornecida pela equipa | Pendente |
| Upload Blackboard | TASK-031 | Confirmação humana depois de artefactos validados | Não realizado |

## Histórico de decisões

| Data | Decisão | Referência |
|---|---|---|
| 26-10-2026 | Planeamento apenas, sem desenvolvimento; Java preparado ainda não funcional | 01 / auditoria |
| 26-10-2026 | Mínimo explícito: dois servidores com dois vídeos cada | H-04 / RF-012–013 |
| 26-10-2026 | Java/Maven, TCP/UDP, bootstrap, path vector/RTT e árvore com ACK/leases | ADR-001–007 em 12 |
| 26-10-2026 | Testes incrementais, CORE na aceitação e sete fases com 31 tarefas | ADR-008 / 08 |
| 27-10-2026 | Por pedido explícito: bootstrap apenas localização inicial; sem membership/renovação, código 3 retirado, NeighborList sem lease | ADR-013 / [correção e 131 testes](../experiments/bootstrap-discovery-correction.md) |

## Evidências da sessão de planeamento

Leitura integral do PDF por extração de texto e inspeção visual da figura 1 e dos cenários na p. 5, comparação SHA-256 das cópias, inspeção de ficheiros do repositório e revisão dos contratos/estrutura documental. A validação documental está em [16](16-PLAN-VALIDATION.md). Não há build, testes Java, experiência CORE, vídeo reproduzido nem submissão realizados por este planeamento.

## Passagem inicial de contexto

- Revisão observada: 3c2c22d5b72e62b73b914c11b08f2cf9714f62db.
- Tarefa atual: nenhuma IN PROGRESS; todas TODO.
- Ficheiros alterados por esta sessão: apenas Markdown em docs/.
- Decisões: ver 12; recursos de vídeo e dados de entrega continuam pendentes.
- Próxima ação: após autorização de construção, abrir TASK-001 e inspecionar novamente o estado real do repositório.
- Preservar: CORE, Projeto e documentação histórica não foram modificados pelo plano.

Acrescentar novos handoffs seguindo [o guia](AI-IMPLEMENTATION-GUIDE.md). Não substituir resultados anteriores por afirmações genéricas de sucesso.

## Execução da TASK-001 — 26-10-2026

- Estado: DONE. PHASE-01 permanece IN PROGRESS; TASK-002–031 continuam TODO.
- Revisão de partida: 04d02fef9f4646266de0fca428ca4d680597ba36; árvore inicialmente limpa.
- Alterações: Projeto/pom.xml, .gitignore, experiments/build-baseline.md e documentação de estado/ambiente. Não se reorganizou Projeto/ nem se alterou Projeto/src.
- Decisões: Java 21 e Maven preservados; Jupiter 5.13.4, Surefire 3.5.4 e versões dos plugins do ciclo clean/package fixadas. failIfNoTests=false é transitório até TASK-003.
- Validação: POM efetivo, clean package e test com sucesso; engine/âmbito de testes conferidos. Zero .class e zero testes funcionais, sem relatórios Surefire de casos de teste.
- Bloqueio resolvido: cache Maven só de leitura no sandbox; execução com permissões alargadas autorizada resolveu os downloads. Sem bloqueios atuais da TASK-001.
- Evidência: [baseline, comandos e resultados reais](../experiments/build-baseline.md).
- Requisito RP-006: IN PROGRESS, com base de testes concluída e restantes comportamentos pendentes. Nenhum requisito funcional é marcado DONE.
- Próxima ação: ler TASK-002 quando a sua execução for pedida; não foi iniciada nesta sessão.
- Preservar: fontes, configurações, testes placeholders e CORE sem alterações. Artefactos target regenerados pelo build não são funcionalidades implementadas.

## Execução da TASK-002 — 26-10-2026

- Estado: DONE; PHASE-01 continua IN PROGRESS e TASK-003–031 em TODO.
- Partida: revisão 04d02fef9f4646266de0fca428ca4d680597ba36 com alterações locais da TASK-001 preservadas.
- Novos artefactos: 45 pares .bin/.hex, manifesto e README em Projeto/src/test/resources/protocol; revisão em experiments/task-002-contract-review.md.
- Decisões: ADR-009; mínimos/limites e identidade TCP/UDP explícitos; serverEpoch comum às streams da mesma origem, com estado por StreamKey; perfil MJPEG confirmado de cinco dígitos ASCII + JPEG.
- Recursos: ZIP obtido em /tmp por curl autorizado, hashes e 500 frames inspecionados; três cópias representam um vídeo. A/B e C/D identificados, HEAD 200 das fontes B/C/D, ainda por preparar em TASK-020.
- Utilizador: sem indicações adicionais conhecidas sobre áudio/texto ou RTP/RTSP; H-01/H-10 continuam explícitas. Não foi contactado docente ou terceiro.
- Validação V-002: inspeção independente de tamanhos/offsets/hex/binário/hash, 22 casos aceites e 23 rejeitados quanto ao formato; nenhum codec, JUnit, build ou streaming executado nesta tarefa.
- RNF-005: IN PROGRESS; especificação/fixtures não concluem implementação nem avaliação crítica final. RP-006 conserva o progresso da TASK-001.
- Bloqueios atuais da TASK-002: nenhum. Gates futuros: preparação dos quatro media e condições de distribuição.
- Próxima ação: ler TASK-003 quando a execução for pedida; não foi iniciada. Preservar as alterações anteriores e fontes Java/config/POM/CORE.
- Evidência: [contratos e recursos](../experiments/task-002-contract-review.md), [fixtures](../Projeto/src/test/resources/protocol/README.md).

## Execução da TASK-003 — 27-10-2026

- Partida: dffb4fc2c45715ef99ebcf7b0a7e948de70b83f4, árvore inicialmente limpa. Revalidados build e 45 fixtures das duas dependências; ambas completas segundo os respetivos critérios.
- Estado: TASK-003 DONE; PHASE-01 continua IN PROGRESS; TASK-004–031 TODO.
- Alterações: loader, modelos/erros imutáveis em config, enum NodeRole, propriedades de exemplo e catálogos separados por origem, testes ConfigurationLoaderTest; POM exige testes.
- Contrato: carga UTF-8 estrita por perfil e por conjunto; sem DNS/sockets/leitura de vídeos; paths relativos ao ficheiro/media.base; ownership e UUID global por conjunto validado. Decisão ADR-010 e docs/07 atualizados.
- Resultado real: clean package com Java 21.0.12.1/Maven 3.6.3 executou 65 testes, zero falhas/erros/skips. Provider JUnit Platform carregado. POM vazio em /tmp falhou com No tests to run!, como esperado.
- Permissões: provider em falta resolvido por descarga autorizada; build final passou offline. Nenhum bloqueio atual.
- Requisitos associados: IN PROGRESS, com configuração/testes locais como evidência parcial; não declarar servidores, overlay ou streaming funcionais.
- Preservar: artefactos da TASK-002, CORE e evidências históricas sem alterações. Os vídeos continuam por preparar na TASK-020.
- Próxima ação: TASK-004 quando solicitada; não foi iniciada. [Evidência detalhada](../experiments/task-003-configuration-validation.md).

## Esclarecimento sobre CORE — 27-10-2026

O utilizador reforçou o uso das topologias existentes. Registada ADR-011: reutilizar CORE/topologies/cenario1.xml, cenario2.xml e cenario3.xml; os perfis loopback da TASK-003 são exemplos locais de validação. Retirada a criação obrigatória de variantes nas TASK-025–027. Verificação apenas estrutural dos XML, sem alterar ficheiros CORE ou iniciar serviços. Nenhuma tarefa nova foi iniciada; TASK-004 permanece a próxima.

## Execução da TASK-004 e fecho da fase 1 — 27-10-2026

- Partida: b67a1a719369746d7ee9a572b5ceda577f2368a8, árvore limpa. Dependências e dados persistidos presentes.
- Estado: TASK-001–004 e PHASE-01 DONE; PHASE-02 e TASK-005 continuam TODO, sem implementação nesta sessão.
- Código: 17 tipos de controlo, modelos imutáveis, encode/decode/read/write com framing, UTF-8, limites e erros; sem sockets/handlers.
- Testes: golden bytes/decoding das 29 fixtures TCP, partial reads/EOF/concatenação e integração de configuração→mensagens em memória. As 45 fixtures e os XML CORE foram preservados.
- Resultado final: Java 21.0.12.1/Maven 3.6.3, clean package com 131 testes (65+66), zero falhas/erros/skips; sem bloqueios.
- Critérios da fase: quatro tarefas com evidência, configuração/codec integrados localmente, suite anterior sem regressão e documentação/rastreabilidade atualizadas.
- Requisitos globais: permanecem IN PROGRESS; rede, rotas, vídeo, testes CORE e artigo/PDF final ainda pendentes.
- Relatório: formatos de controlo e detalhes da base implementada/testes já têm material factual; arquitetura/interações completas e resultados de rede permanecem parciais. [Notas](PHASE-01-REPORT-NOTES.md).
- Próxima ação: TASK-005 quando solicitada, seguindo o guia. Preservar o uso das topologias existentes conforme ADR-011.
- Evidência: [V-004 e fecho](../experiments/task-004-codec-validation.md).

## Execução da TASK-005 — 27-10-2026

- Revisão de partida: ebb825b; árvore inicialmente limpa. TASK-001–005 DONE, PHASE-02 IN PROGRESS; TASK-006–031 TODO. Este estado substitui as recomendações anteriores de início da TASK-005, conservadas como histórico.
- Implementados Transport/Connection, 15 testes de transporte, evidência e documentação. Preservada ADR-013 de bootstrap exclusivamente para descoberta, codec corrigido e fixtures; transporte documentado em ADR-014.
- Java 21.0.13/Maven 3.9.9 e configuração VS Code já estavam instalados. Enunciado Markdown e três figuras presentes e verificados.
- `mvn -B -ntp clean verify`: 146 testes, zero falhas/erros/skips. Sockets loopback executados com permissões alargadas. [Log e limites](../experiments/task-005-transport-validation.md).
- RF-003/RNF-004/RP-006 parcialmente cobertos. Sem bloqueios atuais; todos os critérios TASK-005 verificados. CORE, JVMs separadas e streaming não demonstrados.
- READMEs, setup, estrutura, segurança, notas de relatório, tarefas e rastreabilidade alinhados. Próxima ação: abrir TASK-006 quando solicitada, sem membership/leases no bootstrap.
- Preservar correções documentais e código de descoberta existentes. Sem commits, uploads ou alterações CORE.

## Revisão da TASK-005 — 27-10-2026

Revisão de partida: ebe39f4; árvore inicialmente limpa. Revistos contratos, concorrência, admissão/cancelamento, codec, filas, eventos e shutdown. Não foi identificado defeito funcional confirmado que exigisse alterar Transport/Connection. Acrescentados três testes para erros em callbacks open/closed, timeout perante callback preso e shutdown simultâneo a partir de duas ligações.

`mvn -B -ntp clean verify`: 149 testes aprovados (65 configuração + 66 codec + 18 transporte), sem falhas/erros/skips. [Log da revisão](../experiments/task-005-review-build.log), [conclusões e limites](../experiments/task-005-transport-validation.md#revisão-da-task-005--27-10-2026). Totais documentais e referência ao TransportTest implementado atualizados. TASK-005 continua DONE; TASK-006 TODO. Mantém-se o limite de integração: send só confirma enfileiramento e close imediato pode descartar resposta pendente; o futuro bootstrap tem de confirmar escrita completa antes de fechar. CORE/JVMs separadas/timeout com descarte silencioso de SYN não foram ensaiados.


## Atualização documental — 27-10-2026

Alinhadas as notas da fase 1 com a revisão da TASK-005 (18 testes TCP, 149 no build). Corrigidas orientações de arranque nos documentos da equipa e a indicação da próxima tarefa: TASK-006, atribuída a Fillmore, com revisão atribuída a Waheed. A matriz da distribuição conserva o seu retrato histórico; estados vivos continuam nos TASK e neste documento. Removidas repetições de handoffs históricos. Alteração apenas documental; resultados de testes são os da revisão V-005, sem nova execução Java.


## Preparação de bolts Construction — 02-11-2026

Utilizador pediu revisão/correção de artefactos e bolts faseados com validação;
confirmou Construction como executor. [Auditoria](17-INCEPTION-AUDIT.md) e
[guia](18-CONSTRUCTION-BOLTS.md): sete unidades, 27 histórias e 18 bolts planeados.
TASK-001–005 continuam DONE; TASK-006–031 TODO. Nenhum bolt iniciado, build/teste
Java/CORE ou revisão humana nova presumidos. Os 149 testes são evidência histórica.

Consolidadas ADR-013/014; extensão de escrita planeada em TASK-006/ADR-015;
repetições removidas e cenário S3/indicação de arranque corrigidos. Código,
fixtures, XML e distribuição/revisores preservados. Próxima ação de construção
preparada: 001-base-validada; primeiro código novo continua TASK-006 após a base.


## Consolidação ADD e replaneamento — 02-11-2026

Respostas do utilizador 1A/2A/3B/4A incorporadas em [specs](../specs.md) e
[ADD](../add.md). O ADD é a arquitetura normativa para Construction, com 26 ADR,
40 entradas, sete unidades e 33 tarefas IMP/bolts/histórias; os 18 IDs anteriores
conservam-se. A contagem de 18 na preparação anterior é histórica.

TASK-001–005 continuam DONE. TASK-006–031 e a nova TASK-032 continuam TODO;
nenhum IMP/bolt iniciado. Primeiro: 001-base-validada; primeiro código novo:
019-overlay/TASK-032; depois 002-overlay/TASK-006.
TASK-020/025/026/031 têm partes e só fecham após todas elas. Deteção automática
continua TCP; UDP-only é limitação documentada. Sem ferramentas de qualidade novas.
Código Java, fixtures e XML preservados; build Java/GUI/CORE não executados aqui.

## Ajuste de Model do IMP-004 — ERROR (17)

Preparado em 2026-11-10T14:24:46Z, por pedido explícito de revisão: tratamento de ERROR na
[descoberta/handshake/ACTIVE](../memory-bank/bolts/003-overlay/ddd-01-domain-model.md#8-autorização-error-17-e-entrega-ao-consumidor),
com requestId/relatedType/sessão preservados e sem ERROR de resposta. M02/M07/M11
ampliados. [Q-C-05](construction-duvidas.md#q-c-05--receção-de-error-no-imp-004) pendente de decisão sobre
concretizações de retry e resposta inesperada. TASK-007/bolt/história continuam
em Model para revisão; nenhum Design/Java/build/V-007/commit/push iniciado.

## Continuação do IMP-004 — Model/Q-C-05 aprovados, Design para revisão

Aprovação explícita registada em 2026-11-10T14:48:50Z, incluindo todas as decisões da tabela
Q-C-05. [Design preparado](../memory-bank/bolts/003-overlay/ddd-02-technical-design.md) em 2026-11-10T15:00:14Z:
contratos novos nos três ficheiros autorizados, owner serial reutilizável, limites
concretos de retenção/DNS/dial e D01–D22. As propostas Q-C-05 e a revisão Model
anteriores estão superadas pela aprovação; Design/ADR/Implement/Test não aprovados.
155 ficheiros de Projeto/ preservados, sem build/testes/manuais novos ou outro IMP.
V-007, regressão/manual, revisão final atribuída a Denji e integração pendentes.
Parar antes de ADR/Implement/Test, sem commits/push ou fecho.

## Continuação do IMP-004 — Design/Q-C-06 aprovados, ADR para revisão

Aprovação explícita registada em 2026-11-10T15:13:50Z: prazo próprio resolução/bind igual
a control.connectTimeout, antes da fila e separado do dial TCP. Q-C-06 resolvida.
[Revisão ADR](../memory-bank/bolts/003-overlay/adr-review.md) preparada em 2026-11-10T15:20:09Z:
compatível no desenho, sem decisão aceite inviável/nova ADR necessária identificada.
Owner próprio/emprestado, reservas físicas, B/R, dials e shutdown explícito
revistos; Q-C-05 e D01–D22 mantidos. 155 ficheiros de Projeto/ preservados.
Só Model/Design concluídos; parar antes de Implement/Test. V-007/regressão/manual,
revisão final atribuída a Denji e integração pendentes. Sem Java/build/testes,
commits/push/fecho ou outro IMP nesta etapa.

## IMP-004 — Implement para checkpoint

ADR explicitamente aprovada; Q-C-07 resolvida com reposição externa autorizada
de EventLoop/RealDeadlines. [Implement para checkpoint](../memory-bank/bolts/003-overlay/implementation-walkthrough.md)
preparado em 2026-11-10T16:12:36Z. Regressão incremental: `mvn -B -ntp test`,
903 testes (740 configuração +66 codec +31 TCP +19 bootstrap +47 vizinhança),
zero falhas/erros/ignorados. V-007 tem execução automatizada TCP local;
Q-C-05/Q-C-06 e D01–D22 preservados. Três ficheiros do IMP +1745/−0;
BootstrapServer externo +482/−142 separado, 151 ficheiros restantes preservados.
Implement ainda aguarda aprovação; Test/clean verify/JAR/manual não iniciados,
revisão final atribuída a Denji e integração pendentes. TASK/bolt/história/unidade
continuam em progresso, sem implemented=true, commits/push ou fecho.

Validação documental global desta continuação: falhou com três erros em exemplos
preexistentes de `.specsmd/`, sem alteração desses ficheiros. Q-C-08 regista
a pendência; V-ADD não aprovado. A regressão Java de 903 testes é independente.

## IMP-004 — Test preparado, aceitação pendente

Implement aprovado explicitamente pelo utilizador; [relatório Test](../memory-bank/bolts/003-overlay/ddd-03-test-report.md)
preparado em 2026-11-10T16:26:35Z. Clean verify atual: 903 testes (47 de vizinhança),
zero falhas/erros/ignorados. Manual interativo executado pelo agente Codex no
JAR verificado: 49 CHECK_PASS, MANUAL_PASS/CLEANUP_COMPLETE, saída Java 0.
XML/JAR/hash/perfis/log e instruções de repetição pessoal preservados em
experiments/construction/003-overlay/. Código aprovado e ferramentas intactos
durante Test. V-007/D01–D22 têm consolidação técnica local, com limites explícitos.
Q-C-08 continua aberta: V-ADD reprovado com três erros, sem alteração de ferramentas
ou redução do alcance. Test ainda não aprovado; revisão final humana e integração
pendentes. TASK/bolt/história/unidade permanecem em progresso, sem implemented=true,
commits/push/fecho ou GUI/CORE presumidos.

## Checkpoint Test mantido aberto — 2026-11-10T16:29:38Z

O utilizador confirmou que conferiu a evidência técnica, mas manteve Test
por aprovar até executar o manual humano. Não há execução humana registada
por esta confirmação. Checkpoint aberto, current_stage=test, completed=null;
Test não entra em stages_completed. Q-C-08 continua por resolver e V-ADD
continua reprovado. Sem gates externos adicionais; critérios/validações,
revisão humana final e integração continuam exigidos antes do fecho.
Não fechar o bolt nem fazer commits/push.

## Manual humano aprovado — Test ainda aberto

Registo de conferência em 2026-11-10T16:38:44Z.
Manual humano executado e aprovado por Francisco, confirmado pelo utilizador.
Conferência do log original: 49 CHECK_PASS distintos, zero CHECK_FAIL,
MANUAL_PASS CHECKS=49 e CLEANUP_COMPLETE; hash do JAR coincide com o clean verify
e os cinco hashes de configuração coincidem com os ficheiros da execução.
JAVA_EXIT=0 é confirmação explícita do utilizador; esse marcador não consta
do log original do driver, que foi preservado sem edição.
Test continua por aprovar até tratar V-ADD. Q-C-08 continua aberta; correção
mínima preparada e ensaiada apenas em cópia isolada, não aplicada às ferramentas.
Sem fecho/commits/push; revisão humana final e integração continuam pendentes.

[Log Francisco](../experiments/construction/003-overlay/manual-Francisco-execucao-01/manual.log) · [Conferência](../experiments/construction/003-overlay/manual-Francisco-evidence.json) · [Proposta Q-C-08](../experiments/construction/003-overlay/q-c-08-proposal.md).

## Test para aprovação — Q-C-08 resolvida

Estado registado em 2026-11-10T16:41:30Z. Patch Q-C-08 aplicado exclusivamente
como autorizado: [diff +5/−3](../experiments/construction/003-overlay/q-c-08-applied.diff), três ficheiros, restante conteúdo
local preservado. [V-ADD real](../experiments/construction/003-overlay/q-c-08-v-add-applied.log) passou: saída 0, zero erros;
validador/alcance intactos. Q-C-08 resolvida. As anteriores referências a
V-ADD reprovado são históricas. Código Java/testes/configurações sem alteração;
clean verify de 903 testes e JAR/hash/XML preservados. Manual humano Francisco
cumprido e aprovado, 49 checks/Java 0. [Checkpoint Test atualizado](../memory-bank/bolts/003-overlay/ddd-03-test-report.md).
Test ainda por aprovar, current_stage=test, completed=null; não há fecho,
commits/push ou nova integração. Revisão humana final e integração pendentes.

## IMP-004 — Test aprovado; fecho pendente

Test aprovado explicitamente pelo utilizador, registo em 2026-11-10T16:44:29Z.
903 testes do clean verify aprovados, manual humano de Francisco cumprido
(49 checks/Java 0) e V-ADD aprovado; Q-C-08 resolvida.
[Resumo/diff para revisão humana final](../memory-bank/bolts/003-overlay/final-review-summary.md).
As cinco etapas estão concluídas; bolt in-progress, current_stage=null,
completed=null. TASK/história/unidade continuam em progresso, sem implemented=true
ou DONE. Não há gates externos adicionais; faltam revisão humana final e
integração. Não executar o fecho nem fazer commits/push nesta autorização.

## Revisão Denji pendente — plano de integração

Registo em 2026-11-10T16:50:53Z.
Plano de integração preparado para aprovação, sem staging/commits/push.
Não foi encontrada confirmação registada da revisão humana final atribuída
a Denji; essa revisão mantém-se pendente. Aprovação de Test e manual Francisco
não a substituem. Bolt permanece in-progress/completed=null até revisão e integração.
A lista proposta exclui target/ e alterações locais alheias. Q-C-08 fica
separada como patch/evidência: integrar os três ficheiros de ferramentas completos
importaria conteúdo local anterior alheio (dois não tracked e um substituído
por versão genérica). Essa importação não é proposta nem autorizada.

[Plano/lista exata](../memory-bank/bolts/003-overlay/integration-plan.md).

## Revisão final Denji aprovada — integração por autorizar

O utilizador confirmou explicitamente que Denji realizou e aprovou a revisão
humana final desta versão, sem alterações pendentes. Confirmação registada em
2026-11-10T17:00:44Z; data de execução da revisão não fornecida e não inventada.
Código permanece idêntico ao aprovado em Test; manual humano de Francisco
já cumprido, sem repetição. Q-C-08 resolvida, Test/V-ADD aprovados.
Falta integração autorizada/comprovada para poder tratar DONE. Sem staging,
commits/push, integração ou fecho nesta autorização.

[Registo da confirmação](../experiments/construction/003-overlay/denji-final-review-confirmation.json).

## Estado atual — IMP-004 fechado

Registo documental em 2026-11-10T17:12:15Z.
IMP-004/003-overlay/TASK-007 fechado documentalmente por autorização explícita
do utilizador. Integração local comprovada em main: `8db7b78`
(`8db7b78950e444f3c2917844617be4b9b236ec0f`), com 145 caminhos e hashes conferidos.
Test aprovado: clean verify/903 testes, manual humano Francisco/49 checks/Java 0
confirmado pelo utilizador, V-ADD aprovado; revisão final de Denji aprovada sem
alterações pendentes. Q-C-08 resolvida e limitada a patch/evidência na integração.
Bolt complete; história complete/implemented=true; TASK-007 DONE. A unidade
002-overlay mantém in-progress: 020-overlay e 004-overlay continuam planned,
sem início de outro IMP. Fecho documental sem alteração Java ou repetição do manual.
Sem push ou alegação de integração remota/entrega do projeto.

[Fecho documental](../memory-bank/bolts/003-overlay/closure-walkthrough.md). As referências anteriores a estados
pendentes são históricas; não descrevem o estado atual. Não se promovem
requisitos globais, PHASE-02, unidade ou intent a concluídos por este fecho.

## IMP-005 — checkpoint Model, sem implementação

[Modelo preparado](../memory-bank/bolts/020-overlay/ddd-01-domain-model.md) em 2026-11-10T17:31:12Z. Dependências
001-base-validada/003-overlay/019-overlay complete, presentes na base pedida
2ea748e. Checkout 90cded6 preservado; Projeto/ e ADD iguais à base. O tipo
continua Simple; apenas preparação Model de Plan, current_stage=plan,
stages_completed=[], completed=null. Q-C-09 regista a lacuna NODE_LEAVE
na API pública, sem alargar os três ficheiros do ADD ou alterar fundações.
Plan não concluído; parar no checkpoint Model. V-008/regressão/manual/revisão
Waheed/integração pendentes. Sem Java/build/testes, commits/push ou outro IMP.

## IMP-005 — Model aceite e Plan para aprovação

Registado em 2026-11-10T17:38:56Z por decisão explícita do utilizador. Model aceite como preparação
de Plan Simple; Q-C-09 resolvida quanto ao âmbito: extensão mínima de lifecycle
em NeighborManager e teste próprio, sem mudar send() de aplicação ou reabrir IMP-004.
Base operacional 90cded6; referência histórica 2ea748e. Plan preparado e ainda
por aprovar; current_stage=plan, stages_completed=[], sem Implement/Test iniciados.
V-008 com subprocessos reais, regressão, manual humano antes de aprovar Test,
revisão final de Waheed e integração continuam exigidos; sem gates externos adicionais.
Sem Java, staging, commits/push, DONE ou início de outro IMP.

## IMP-005 — Plan aprovado; Implement limitado ao checkpoint interfaces/testes

Registo em 2026-11-10T17:46:21Z. Plan aprovado explicitamente pelo utilizador, incluindo
Q-C-10 (budget), Q-C-11 (gramática) e Q-C-12 (buffers locais). current_stage=implement;
apenas Plan consta em stages_completed. Interfaces/tipos e testes inicialmente
vermelhos preparados; comportamentos novos continuam pendentes. Test não iniciado.
V-008 completo/L01–L12/M01–M18, regressão completa atual, manual humano antes de
aprovar Test, revisão final Waheed e integração continuam exigidos, sem gates
externos adicionais. Bolt aberto, história não implementada, TASK-008 IN PROGRESS.
Sem commits/push, DONE ou início de outro IMP.

## IMP-005 — Implement preparado para aprovação

Registo em 2026-11-10T18:16:24Z. O utilizador aprovou interfaces/testes vermelhos e autorizou
comportamentos nos cinco ficheiros do Plan. Implement preparado, ainda por aprovar;
current_stage=implement, só Plan em stages_completed. Regressão atual Maven test:
979 testes, zero falhas/erros/ignorados, com 44 CLI e 32 lifecycle novos, TCP e
subprocessos reais. Test não iniciado; clean verify e manual humano antes da sua
aprovação continuam pendentes, tal como revisão final Waheed e integração.
Q-C-09–12 preservadas; send() e testes históricos intactos, sem alteração wire/caps
ou dependências. Não há gates externos adicionais. Bolt aberto, história ainda
não implementada, TASK-008 IN PROGRESS e unidade in-progress. Sem commits/push
ou outro IMP.

## IMP-005 — correção terminal no checkpoint Implement

Registo em 2026-11-10T18:39:44Z. Retirado anúncio prematuro STOPPED/exit: última mensagem
passa a progresso SHUTDOWN/closing-output, sem código final. Resultado terminal
só após conhecer o fecho do writer. Dois testes novos reproduzidos primeiro
vermelhos e depois verdes; regressão Maven test atual: 981 testes, zero falhas,
erros ou ignorados. Budget global, send(), manager, wire/caps e testes históricos
preservados. Implement reapresentado, por aprovar; Test não iniciado. Sem staging,
commits/push ou DONE. clean verify, manual humano, revisão Waheed e integração
continuam pendentes, sem gates externos adicionais.

## Validação interrompida — WIP e ponto de retoma

Registo em 2026-11-10T19:05:26Z, por pedido explícito do utilizador. Pausa da validação;
manual humano parcial, não aprovado, e Test por aprovar. Quatro logs pessoais
iniciais/ficheiros de saída preservados, sem inferir roteiro concluído.
clean verify já executado: 981/zero falhas/erros/ignorados. Ponto de retoma em
experiments/construction/020-overlay/RESUME.md. Guardar WIP local só deste
incremento/evidência; target/ e alterações alheias excluídos; sem push.
Bolt permanece in-progress/current_stage=implement/completed=null; só Plan em
stages_completed. História não implementada, TASK-008 IN PROGRESS. Revisão final
Waheed e integração continuam pendentes; sem gates externos adicionais ou DONE.

## IMP-005 — Implement aprovado; Test para revisão

Aprovação de Implement registada em 2026-11-10T22:05:26Z. O [relatório de Test](../memory-bank/bolts/020-overlay/test-walkthrough.md)
consolida V-008, clean verify (981 testes, zero falhas/erros/ignorados), o manual
de Luis e a verificação complementar do agente, com as sondagens preliminares
preservadas. Test aguarda aprovação. A revisão final de Waheed e a integração
da versão revista continuam pendentes.

V-ADD desta sessão: saída 1 por ligação quebrada para um template local de
`.specsmd/`, reproduzida no estado de entrada. A regressão Java passou.

## IMP-005 — Test aprovado e fecho preparado

Registo em 2026-11-10T22:22:56Z. O utilizador aprovou Test, incluindo V-008,
o manual de Luis, a verificação complementar e V-ADD após Q-C-13.
Waheed tem a revisão final atribuída. A integração e o fecho dependem dessa
revisão. [Pacote para revisão final](../memory-bank/bolts/020-overlay/closure-walkthrough.md).

## IMP-005 — Fecho concluído

Registo de 2026-11-10T22:30:30Z. Revisão final atribuída a Waheed dada como concluída
por confirmação do utilizador. A versão revista `8c30b04` foi integrada
por fast-forward em main. Bolt e história concluídos, TASK-008 DONE.
[Registo de fecho](../memory-bank/bolts/020-overlay/closure-walkthrough.md).

## IMP-006 — Plan para revisão

Registo de 2026-11-10T22:38:06Z. As dependências estão concluídas e integradas
na base `89d0201`. O Plan define o roteiro do marco, a captura e a repetição
por outro elemento. V-009 continua por executar e a informação docente
sobre a primeira avaliação está pendente. [Plan do IMP-006](../memory-bank/bolts/004-overlay/implementation-plan.md).

## IMP-006 — Plan aprovado, Implement para revisão

Registo de 2026-11-10T22:50:50Z. O utilizador aprovou Plan e autorizou Implement.
O roteiro, os perfis e os auxiliares estão preparados. Q-C-14 regista as
permissões da bancada ainda por confirmar para a captura e o corte TCP.
O ensaio da overlay e a repetição de V-009 por outro elemento estão pendentes.
A data e o conteúdo da avaliação aguardam informação docente.
[Implement do IMP-006](../memory-bank/bolts/004-overlay/implementation-walkthrough.md).

## IMP-006 — Implement aprovado, Test em execução

Registo de 2026-11-10T23:09:30Z. O utilizador aprovou Implement incluindo a guarda
do processo de captura. A sondagem inicial do agente falhou. A sondagem
de Luis na bancada Linux local passou para captura e corte.
Test aguarda a evidência de V-009 e a repetição por outro elemento.
[Registo de Test](../memory-bank/bolts/004-overlay/test-walkthrough.md).

## IMP-006 — Fecho concluído

Registo de 2026-11-10T23:27:50Z. Test foi aceite com o ensaio técnico de V-009
e a repetição foi dispensada em Q-C-15. A revisão atribuída a Fillmore
foi dada como concluída por indicação do utilizador. A versão revista
`cc478d1` foi integrada em main. Bolt e história completos,
TASK-009 DONE. A data e o conteúdo da avaliação aguardam informação docente.
[Registo de fecho](../memory-bank/bolts/004-overlay/closure-walkthrough.md).

## PHASE-02 — Fecho após validação da equipa

Em 2026-11-10T23:39:09Z foi registada a confirmação do utilizador sobre a validação
da equipa. PHASE-02 DONE, com as seis tarefas integradas em `223ea6f`.
O ensaio de V-009 e a regressão arquivada de V-008 sustentam o fecho.
G-ASSESSMENTS mantém a data e o conteúdo da avaliação pendentes.
PHASE-03 está TODO, com Model de 005-rotas como ponto de retoma.
[Dossier de fecho](phases/PHASE-02-CLOSURE-REVIEW.md).

## EXTRA-01 — Reconstrução dinâmica antes de 005-rotas

Registo de 2026-11-11T12:11:34Z. Novo [IMP-034 / 034-overlay-extra](../memory-bank/bolts/034-overlay-extra/bolt.md)
em Model. A base fechada de PHASE-02 mantém os resultados; a extensão
TASK-033 está IN PROGRESS. V-033 por executar. Catálogo inicial aprovado
e continuidade real de vídeo adiada para routing/streaming por decisão
do utilizador. 005-rotas aguarda a conclusão e integração deste extra.

## EXTRA-01 — Descoberta entre vizinhos e dois bolts

Registo de 2026-11-11T12:26:03Z. O utilizador substituiu o catálogo inicial por
divulgação limitada dos vizinhos diretos e cache aprendida com prazo.
034-overlay-extra aprende candidatos; 035-overlay-extra repara ligações.
Ambos precedem 005-rotas. ADR-033 e a extensão de protocolo são propostas
para Design. V-033/V-034 por executar.

## IMP-034 — Design para revisão

Registo de 2026-11-11T12:49:29Z. Model aprovado explicitamente; apenas Design autorizado.
[Design](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md):
isolamento TCP/dataPort OTD1, vínculo ao HELLO, geração por sessão, TTL 60 s,
cache limitada e conflitos, recursos comuns e callbacks correlacionados.
[Q-C-17](construction-duvidas.md#q-c-17--design-da-descoberta-extra-proposta)
e ADR-033/contratos estão propostos, G-EXTRA-ADR pendente. IMP-034 continua
IN PROGRESS em Design, sem Java novo, execução V-033/regressão/manual, revisão
final ou integração. IMP-035/V-034 e 005-rotas não foram iniciados.

## IMP-034 — Revisão ADR para aprovação

Registo de 2026-11-11T13:44:19Z. O utilizador aprovou Design e Q-C-17, autorizando apenas
ADR. [Revisão preparada](../memory-bank/bolts/034-overlay-extra/adr-review.md):
coerência de isolamento OTD1, token HELLO como correlação, TTL/retenção e
recursos físicos partilhados; exceção da chave extra explicitada em ADR-033.
ADR-033 permanece Proposta e G-EXTRA-ADR exige aprovação formal da ADR e
contratos afetados antes de Implement. current_stage=adr; só Model/Design
concluídos. V-033/D01–D12, regressão atual, manual, revisão humana final e
integração pendentes. IMP-035 e 005-rotas não iniciados.

## IMP-034 — Implement interrompido; revisão do transporte

Registo de 2026-11-11T14:26:58Z. O utilizador mandou usar o TCP persistente de controlo e
parar OTD1. [Design revisto](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md)
e ADR-034 propostos; G-EXTRA-ADR reaberto. Aprovações anteriores ficam históricas.
163 ficheiros de Projeto/ e 87 evidências anteriores preservados no
[arquivo](../memory-bank/bolts/034-overlay-extra/closure-walkthrough.md#limpeza-autorizada).
Houve execução parcial anterior, não conclusão: 763 testes selecionados aprovados;
última execução de transporte com 58 testes e uma falha num caso novo; compilação
posterior sem testes passou. Isto não valida o novo transporte e não fecha V-033.
Esta revisão só altera documentos; nenhum código/teste/target foi continuado.
IMP-035/005-rotas não iniciados; sem commits, push ou integração.

## IMP-034 — margem e falhas da ADR-034 em revisão

Registo de 2026-11-11T14:51:37Z. [Design ajustado](../memory-bank/bolts/034-overlay-extra/ddd-02-technical-design.md):
margem M=1, quota enfileirada E(Q), Q=1 em base sem descoberta, quatro tickets
globais mantidos. Conteúdo extra completo de sessão atual pode ser rejeitado
atomicamente sem fecho; framing/truncamento/identidade incompatível continuam
terminais. Oráculos D07/D08/D11 ampliados, ainda não executados. ADR-034 permanece
Proposta, G-EXTRA-ADR pendente. Código/evidências congelados, sem outro IMP.

## IMP-034 — extra obrigatório, sem degradação automática

Registo de 2026-11-11T15:15:24Z. O utilizador rejeitou Q=1/incompatibilidade passarem a base.
Design/ADR-034/configuração revistos: normal todos overlay true, Q>=2 offline,
supported=required=1 e seleção obrigatória. Base/API antigos preservam Q=1.
Erro/fase requerida explícitos, sem fallback; margem e rejeição de conteúdo
mantidas. Novo preflight normal e atualização futura de Projeto/README.md no
âmbito. Oráculos reforçados, não executados; G-EXTRA-ADR pendente. Sem Java,
commits/push ou outro IMP.

## IMP-034 — requisito intrínseco em todos os caminhos

Registo de 2026-11-11T15:35:59Z. Utilizador retirou a ativação opcional e ACTIVE_BASE operacional.
Design/ADR-034/REQ-025 aplicam descoberta e Q>=2 a todos os nós overlay, loaders,
construtores e perfis; ausência de chave não desliga, false é erro. Bootstrap
mantém lookup e UDP mantém vídeo. [Migração dos testes justificada](../memory-bank/bolts/034-overlay-extra/test-contract-migration.md)
sem mudanças executadas: preservar bytes/testes v1 usados e invariantes; adaptar
pressupostos opcionais. AppTest incluído no âmbito futuro para o peer artificial.
Gate pendente, sem Java/commits/push; IMP-034 aprende e IMP-035 repara depois.

## IMP-034 — Design/ADR com JAR único e isolamento por peer

Registo de 2026-11-11T17:22:59Z. Utilizador clarificou programa único/mesma versão em todos os
nós. Descoberta obrigatória, sem suporte operacional a versões antigas/base/
fallback. Corrigida a consequência proposta de FAILED global: input inválido
rejeita só a tentativa, com diagnóstico/estado limitado por peer; CLI, sessões
saudáveis e aprendizagem continuam. D02b–d/D11a incluem retry/backoff e distinção
de ausência temporária, com A ACTIVE enquanto B é rejeitado.
Design/ADR-034/contratos revistos para aprovação; ADR-034 Proposta, gate pendente.
Sem novos testes Java/manuais ou retoma de código; fontes e evidência preservadas.
IMP-034 aprende/retém, IMP-035 repara depois. Nenhum outro IMP iniciado.

## IMP-034 — revisão de TCP integralmente v2

Registo de 2026-11-11T17:47:08Z. Decisão explícita: TCP exclusivamente v2 em bootstrap,
handshake, mensagens normais e descoberta; um contrato/codec, 18 tipos explícitos,
código 3 rejeitado, sem runtime v1/fallback. Arquivo v1 e fixtures v2 independentes
preparados; migração dos testes justificada com garantias preservadas. Bootstrap
continua só inicial, UDP OTT1 inalterado, descoberta obrigatória e isolamento por
peer/CLI saudável mantidos; cache/TTL/proveniência/shutdown conservados.
IMP-034 aprende, IMP-035 repara depois. Design/ADR-034/âmbito para aprovação;
Implement suspenso, sem execução Java, commits, push ou outro IMP.

## Aprovação e retoma de Implement — TCP v2

Registo de 2026-11-11T17:55:50Z; instante do registo, não data atribuída à mensagem humana.
O utilizador aprovou explicitamente Design revisto, ADR-034, âmbito dos 29
caminhos e migração justificada dos testes/recursos para TCP exclusivamente v2.
ADR-034 Aceite: substitui o contrato TCP v1 e as propostas OTD1/mista/ativação
opcional afetadas; v1/fixtures ficam arquivados, UDP OTT1 permanece inalterado.
G-EXTRA-ADR satisfeito para IMP-034; formalizada revisão ADR e retoma apenas
Implement. Um contrato/codec v2 no bootstrap e vizinhos, descoberta obrigatória,
com framing/caps/identidade/unicidade/FIFO/flush/isolamento/shutdown e cache/TTL/
proveniência preservados. Testes incrementais com logs reais autorizados.
Parar para revisão de Implement antes de Test/fecho; V-033, regressão atual,
manual, revisão humana e integração continuam exigidos. IMP-035 mantém checkpoint
próprio; sem commits/push ou início de outro IMP.

## IMP-034 — Implement pronto para revisão

Registo de 2026-11-11T18:57:34Z. ADR-034 Aceite e G-EXTRA-ADR satisfeito apenas para IMP-034.
Controlo TCP exclusivamente v2 implementado no bootstrap, handshake, mensagens
normais e descoberta obrigatória; um codec/FIFO/writer, sem canal OTD1/runtime
v1 ou fallback. Cache/TTL/proveniência, isolamento e shutdown preservados.
Conjunto incremental JDK 21: 1062 testes, zero falhas/erros; inclui TCP local e
JVM da CLI. Corrigida a corrida descoberta/shutdown detetada por teste existente,
com novo oráculo controlado; falhas/sondagens anteriores mantidas.
66 fixtures operacionais (50 TCP v2 independentes e 16 UDP intactas); arquivo
v1 de 45 fixtures verificado separadamente. Ver walkthrough do bolt para logs,
XML, hashes, diff e mapa D01–D12; não confundir teste incremental com clean verify.
Pendente aprovação humana de Implement antes de Test. V-033 completo, clean
verify/regressão atual, manual reproduzido, revisão final e integração continuam
necessários para fecho. Sem commits/push ou outro IMP; IMP-035 continua planeado.

## IMP-034 — correção de correlação D07e

Registo de 2026-11-11T19:18:38Z. Corrigidos o descarte de token HELLO antigo
e de geração antiga, preservando a sessão e a consulta corrente. 143 testes
incrementais afetados passaram com JDK 21/TCP local; os 1062 da apresentação
anterior ficam como histórico. [Walkthrough, red/green e evidência](../memory-bank/bolts/034-overlay-extra/implementation-walkthrough.md).
Implement aguarda revisão. Test/clean verify/manual humano/revisão final/integração
continuam pendentes; sem DONE, commits/push ou início de IMP-035.

## Estado atual — IMP-034 em Test para repetição humana

Registo de 2026-11-11T19:31:01Z. Implement aprovado; clean verify JDK 21 executado
com 1065 testes, zero falhas/erros/skips. Manual Codex: 53 CHECK_PASS,
MANUAL_PASS, saída Java 0, incluindo TTL real. [Relatório/evidência](../memory-bank/bolts/034-overlay-extra/ddd-03-test-report.md).
Repetição pessoal de Luis, aprovação de Test, revisão final e integração
pendentes. Bolt/história/unidade in-progress, sem DONE/commits/push/IMP-035.

## IMP-034 — Test aceite e revisão final

2026-11-11T19:42:24Z: manual humano Luis/53 checks, MANUAL_PASS e saída 0, mesmo JAR. Test aceite pelo pedido explícito de revisão/integração/fecho. Revisão técnica final do agente validador concluída; nenhuma revisão atribuída a Fillmore/Waheed. Q-C-19 autoriza retirar os arquivos TCP v1; TCP v2/UDP OTT1 e evidências finais preservados. Integração local pendente. [Fecho](../memory-bank/bolts/034-overlay-extra/closure-walkthrough.md).

## IMP-034 — fecho atual

2026-11-11T19:45:51Z: TASK-033 DONE, bolt/história complete após integração local f650be02f2af10b95328f5b50c3d6941e2e75c15. [Prova](../experiments/construction/034-overlay-extra/closure-integration.json). Test/manual humano e revisão técnica concluídos, Q-C-19 aplicada; sem push. Sete bolts completos no projeto, 28 planned. IMP-035 não iniciado, unidade/PHASE-02/REQ-025 continuam em curso.

## IMP-035 — Model para revisão

Registo de 2026-11-11T22:22:21Z. Apenas Model iniciado por autorização do utilizador.
Pré-requisito IMP-034 complete e integrado localmente na base 22622c1.
Q-C-20: reparação autónoma só ao ficar isolado (zero ACTIVE), atendimento
possível por peer saudável. Descoberta obrigatória/TCP v2, sem modo opcional.
[Model e M01–M18 propostos](../memory-bank/bolts/035-overlay-extra/ddd-01-domain-model.md). G-EXTRA-ADR próprio pendente: contrato
de intenção/admissão e eventual âmbito adicional exigem revisão antes de código.
Model não aprovado; V-034 não executado, sem Java/Maven/manual/commits/push.
Parar antes de Design. Unidade/REQ-025/extra continuam em curso; 005-rotas não iniciado.

## IMP-035 — Model aprovado; Design para revisão

Registo de 2026-11-11T22:41:27Z. O utilizador aprovou Model e clarificou que o destino
pode estabelecer a ligação pedida pelo isolado, conservando sessões saudáveis.
[Design proposto/Q-C-21](../memory-bank/bolts/035-overlay-extra/ddd-02-technical-design.md) concretiza intenção/admissão unilateral,
permissões anteriores às falhas, promoção/retorno pelo menor ID, limites e
D01–D24. Âmbito8→30 e minuta para futuraADR-035 ainda propostos; o contrato
integrado/206 hashes de Projeto/JAR continuam intactos.
Só Model concluído, current_stage=design. Gate próprio, Design/ADR/Implement/
V-034/manual/revisão final/integração pendentes. Sem Java/Maven/commits/push.

## IMP-035 — Design direto simplificado para revisão

Registo de 2026-11-11T23:17:55Z. Revisão pedida pelo utilizador: isolado inicia e completa
na mesma ligação mesmo com ID maior, sem retorno. [Design/Q-C-22](../memory-bank/bolts/035-overlay-extra/ddd-02-technical-design.md)
propõe um tipo20/ACK6, admissão cooperativa sem permissões/registry e eleição
do menor originator só entre saídas pendentes; ACTIVE nunca substituída.
Âmbito8→21/ADR-035/contratos ainda propostos; versão anterior preservada nas
evidências. Só Model concluído; nenhum Java/Maven/V-034/Implement/Test/commit/push.

## IMP-035 — revisão ADR para aprovação antes de Implement

Registo de 2026-11-11T23:28:20Z. Model/Design concluídos; Design revisto, Q-C-22/
política cooperativa e21 caminhos aprovados explicitamente. [RevisãoADR](../memory-bank/bolts/035-overlay-extra/adr-review.md)
formaliza ADR-035 Proposta e substituição parcial019/033/034, mesma ligação e
ACTIVE preservada. APIs reais conferidas sem alteração de fontes.
Só revisão ADR autorizada; aprovação formalADR/G-EXTRA-ADR ainda pendentes.
V-034/regressão/manual humano com mortes reais/revisão final/integração obrigatórios.
Sem Implement/Test/fecho/commits/push/outro IMP.

## IMP-035 — Implement para revisão antes de Test

Registo de 2026-11-12T00:04:01Z. Revisão ADR/ADR-035/substituição parcial019/033/034 aprovadas
explicitamente; ADR-035 Aceite e G-EXTRA-ADR satisfeito para IMP-035.
[Walkthrough, mapa D01–D20 e evidência incremental](../memory-bank/bolts/035-overlay-extra/implementation-walkthrough.md).
Reparação20/6 no mesmo TCP v2, candidatos aprendidos, menor originator só pendente,
ACTIVE preservada e quotas existentes. 78 fixtures operacionais, snapshots/UDP intactos.
Sem clean verify ou manual humano de mortes reais nesta etapa; V-034 completo,
regressão, revisão final e integração pendentes. Não marcar DONE nem iniciar Test.
Sem commits, push ou outro IMP; 005-rotas continua bloqueado.

## IMP-035 — confirmação concorrente do grau corrigida

Registo 2026-11-12T00:23:42Z. [Complemento Implement/D13](../experiments/construction/035-overlay-extra/implement-degree-walkthrough.md):
ACTIVE≤min(C,63) validado na confirmação comum de HELLO5/20, sem Up do excedente
ou remoção dos saudáveis. Oito ordens de flush/ACK e retenção física com64 sockets;
175 testes incrementais afetados passaram. Evidências anteriores preservadas.
Sem passagem a Test, commits/push ou fecho. V-034 completo/regressão/manual humano
com mortes reais/revisão final/integração permanecem pendentes.

## IMP-035 — Test à espera de repetição humana

Registo 2026-11-12T00:39:35Z. Implement aprovado; [Test](<../memory-bank/bolts/035-overlay-extra/ddd-03-test-report.md>) executou clean verify
JDK21/1113 testes sem falhas e preservou11 XML/JAR novo. Manual Codex68
CHECK_PASS/MANUAL_PASS: JVM por nó, mortes SIGKILL sequenciais, bootstrap
parado, S–C/R1–C únicos, sobreviventes originais e S–R1 preservada. Duas tentativas
incompletas mantidas. Execução pessoal de Luis/aprovação de Test/revisão final/
integração pendentes. Sem DONE/commits/push ou início de outro IMP.

## IMP-035 — Test aprovado; integração autorizada

Registo 2026-11-12T10:35:23Z. Luis aprovou Test/1113 e o manual humano20261112T102931Z-pr_nynth:
66 CHECK_PASS/MANUAL_PASS, passed=true/no_processes_pending=true. Execução
humana anterior preservada; nenhuma repetição. Cinco etapas concluídas.
[Resumo para revisão humana final](<../memory-bank/bolts/035-overlay-extra/final-review-summary.md>). Commit/main autorizados;
revisão humana final da implementação e fecho pendentes. Bolt/história/unidade
continuam in-progress, sem implemented=true/DONE ou início de005-rotas.

## IMP-035 — versão aprovada integrada em main

Registo 2026-11-12T10:39:28Z. Commit 15efdf280b97327cfdc73e9040b9dfed4d4a5658 integrado por fast-forward
a partir de22622c1, sem conflitos. [Prova](<../experiments/construction/035-overlay-extra/integration-proof.json>). Test aprovado1113/Luis66;
execução humana anterior preservada. Nenhum target incluído, push ou outro IMP.
Bolt/TASK-034/história/unidade continuam em progresso até à revisão humana final.

## IMP-035 e PHASE-02 concluídos

Registo 2026-11-12T10:46:24Z. Aceitação explícita de fecho pelo utilizador após Test1113/
manual Luis66 e versão integrada em mainff0ef0b. [Fecho e evidência](<../memory-bank/bolts/035-overlay-extra/closure-walkthrough.md>).
Bolt/história/unidade002-overlay complete; TASK-034 e PHASE-02 DONE no âmbito
de controlo incluindo EXTRA-01. Oito bolts complete no projeto;27 planned.
005-rotas desimpedido e planned, sem início. Continuidade de vídeo nas novas
arestas fica para routing/streaming; projeto/intent não concluídos.

## IMP-007 — Model v2 preparado para aprovação

Registo em 2026-11-12T14:27:02Z. Base 3dedf007f52f43f53eaf254bef7c25e35f986e5a, main,
entrada limpa. Dependências IMP-006/004-overlay e IMP-035/035-overlay-extra
complete; unidade002-overlay complete. Apenas Model iniciado; current_stage=model,
stages_completed=[], completed=null. Modelo preparado com TCP v2/19 tipos/3 rejeitado,
identidades, sondas, RTT/EWMA, falhas, limites, ownership e shutdown. Q-C-23/24
registam composição e concretizações pendentes; nenhuma aprovação da retoma
cancelada foi reutilizada. V-010/regressão/manual/revisão Fillmore/integração
continuam futuros, sem gates externos adicionais. Sem Java, serviços, Maven,
staging, commits/push ou avanço Design/ADR/Implement/Test.


## IMP-007 — Model aprovado; Design para aprovação

Model e Q-C-23 opção 1/Q-C-24 aprovados explicitamente pelo utilizador nesta
retoma. current_stage=design; só Model concluído; Design/ADR/Implement/Test não
aprovados. Design preparado com allowlist futura de cinco ficheiros, APIs,
limites físicos, admissão/PONG, falhas locais, composição e budget global.
Decisões registadas em ADD e contratos; nenhum Java alterado ou teste executado.
V-010, regressão atual, manual humano antes de aprovar Test, revisão de Fillmore e
integração continuam pendentes. Sem gates externos adicionais. Parar antes de
ADR/Implement; sem staging, commits, push ou fecho. Os registos Model acima são
históricos e não substituem este estado atual.


## IMP-007 — Design aprovado; checkpoint ADR

Registo 2026-11-12T14:48:27Z: utilizador aprovou Design e allowlist exata dos cinco ficheiros.
Confirmou revisão de Fillmore do Design atual; não constitui revisão final do
código ainda não implementado. Q-C-23/24 preservadas. Análise ADR preparada para
aprovação, sem divergência/inviabilidade concreta identificada documentalmente;
reutiliza decisões aceites, sem ADR nova ou alteração de estado das existentes.
current_stage=adr; só Model/Design concluídos. Implement/Test não iniciados.
V-010, regressão atual, manual humano antes de aprovar Test, revisão final do
código e integração pendentes; sem gates externos adicionais. Sem Java, staging,
commits, push ou fecho. Relatório: memory-bank/bolts/005-rotas/adr-review.md.


## IMP-007 — ADR aprovada; primeiro checkpoint Implement (vermelho)

Registo 2026-11-12T14:56:34Z: ADR/reutilização aprovadas pelo utilizador; apenas interfaces/tipos
e primeiros testes autorizados nos cinco ficheiros. current_stage=implement;
Model/Design/ADR concluídos, Implement/Test por aprovar. 16 testes selecionados:
1 passou,15 falharam por asserção,0 erros/ignorados. Não é V-010 concluído nem
regressão. Dependências entre pré-condições e asserções explicadas no walkthrough.
Revisão de Fillmore continua limitada ao Design. Sem comportamentos de sondagem,
composição ou cleanup implementados. Parar antes desses comportamentos.
V-010, regressão atual, manual humano, revisão final do código e integração
pendentes; sem gates externos adicionais. Sem staging, commits, push ou Test.


## IMP-007 — comportamentos Implement para aprovação

Registo 2026-11-12T15:56:53.776762+00:00. Comportamentos do Design implementados nos cinco caminhos aprovados,
mais exceção de teste Q-C-25 exclusivamente pelos dois patches autorizados.
Q-C-23/24 preservadas; Q-C-25 resolvida após regressão04:1176 testes,
0falhas/0erros/0ignorados,exit0 (52monitoring+11integração própria). Testes reais TCP,
reparação20 e JVM da CLI com término comprovado; não substituem manual humano.
current_stage=implement; só Model/Design/ADR concluídos. Implement para aprovação,
Test não iniciado, história não implementada/bolt não complete. M22/clean verify,
manual humano, revisão final do código e integração pendentes. Fillmore confirmou
revisão de Design, não de código final. Target separado; sem staging/commits/push,
fecho ou outro IMP; sem gates externos adicionais. Ver implementation-walkthrough
no bolt e experiments/construction/005-rotas/implement-results.json.


## IMP-007 — Implement aprovado; Test técnico executado, manual humano pendente

Registo 2026-11-12T16:16:45Z. Utilizador aprovou Implement e autorizou Test. Novo clean verify:
1176 testes,0falhas/0erros/0ignorados,exit0;52monitoring+11integração própria.
JAR novo 330491 bytes,SHA256 3f39cab445ca05360525691b15c8f7193b7e0186b8033ef8cbd86d50690cfb15; cópia de evidência fora de target.
V-010/M01–M21/D01–D16 exercitados e mapeados nos XML; M22 conserva manual humano,
aprovação de Test, revisão final do código e integração pendentes. Ensaio técnico
02:24checks e cleanup confirmado; não conta como humano. Manual reproduzível em
experiments/construction/005-rotas/manual-instructions.md, sem logs pessoais criados.
current_stage=test; Model/Design/ADR/Implement concluídos, Test por aprovar;
bolt/história/TASK/unidade ainda em progresso, sem fecho. Código aprovado intacto
por SHA256; Q-C-25 só os patches autorizados. Revisão Fillmore continua só Design.
Sem gates externos adicionais, staging, commits, push ou outro IMP.


## IMP-007 — manual humano02 conferido; Test para aprovação

Registo 2026-11-12T22:03:45Z. Utilizador confirmou manual humano de Francisco em
experiments/construction/005-rotas/manual-humano-execucao-02/. Conferência:
quatro saídas normais JAVA_EXIT0 e R2-01 por SIGKILL intencional9/estado137;
cinco processos registados terminados,logger_error=null,cinco portas disponíveis
no bind final. Sondas bidirecionais correlacionadas; mesma instanceId/nova
connectionId na reconexão e nova instanceId/conexão no reinício.
STOP/CONT/sem-bootstrap/EOF são contexto confirmado pelo operador; CLI apresenta
Down TRANSPORT sem registo de sinais/timestamps/PEER_EOF literal. Limites e
contagens/diagnósticos preservados em manual-human-02-review.json/.md, sem
medições ou resultados humanos inventados. Código/JAR e Q-C-25 intactos.
Test para aprovação; só Model/Design/ADR/Implement concluídos. Clean verify
1176/0/0/0 permanece válido; não repetido sem mudança de código. Revisão final do
código e integração pendentes; Fillmore confirmado apenas para Design. Bolt,
história,TASK e unidade continuam em progresso. Sem commits/push/fecho ou gates
externos adicionais.


## IMP-007 — Test aprovado; pacote para revisão final e integração

Registo 2026-11-12T22:07:58Z. Utilizador aprovou Test: clean verify1176/0falhas/0erros/0ignorados,
V-ADD e manual humano de Francisco execução02 cumprido com os limites documentados.
Cinco etapas concluídas; current_stage=test/status=in-progress/completed=null.
Bolt aberto, história/unidade em progresso e TASK-010 IN PROGRESS até revisão
final do código e integração comprovadas. A revisão anterior de Fillmore abrange
só Design; não há revisão final do código confirmada. Pacote em final-review-summary
no bolt, allowlist exata e hashes em experiments/construction/005-rotas.
Código aprovado e logs preservados; Q-C-25 só os dois patches autorizados;
target/ e alterações alheias excluídos. Sem staging, commits, push, fecho ou outro
IMP; sem gates externos adicionais. Faltam revisão final do código e integração.


## IMP-007 — revisão final da implementação aprovada por Fillmore

Registo 2026-11-12T22:19:48Z. Utilizador confirmou revisão final por Fillmore do código e
evidência atuais, incluindo Q-C-25, aprovada sem alterações pendentes. Confirmação
associada aos seis hashes de código, JAR e manifesto da versão revista em
experiments/construction/005-rotas/fillmore-final-review-confirmation.json.
Não se confunde esta revisão com a revisão anterior de Design. Test/manual já
aprovados. Resta integrar a versão revista; bolt/história/TASK/unidade continuam
em progresso/completed=null. Plano/allowlist/manifesto atualizados e simulação
exata preparados para autorização de integração. Nenhum staging/commit/push ou
fecho autorizado; nenhum novo gate externo ou IMP. Código/JAR/logs intactos.


## IMP-007 / 005-rotas / TASK-010 — fecho documental autorizado

Registo 2026-11-12T22:37:24Z. Integração local comprovada em main: f9905038c614612b6f2798d4eca46dd72934743f;
348 caminhos/hashes conferidos e V-ADD0 na cópia extraída do commit. Evidência
posterior incluída neste fecho em experiments/construction/005-rotas/integration-proof/,
integration-proof.json e integration-proof.md, preservada byte a byte.
Clean verify1176/0falhas/0erros/0ignorados, manual humano Francisco execução02
com limites documentados, revisão final Fillmore incluindo Q-C-25 e integração
cumpridos. Fecho explicitamente autorizado pelo utilizador: bolt/história
complete, implemented=true, TASK-010 DONE. Unidade003-rotas e PHASE-03 mantêm
in-progress;26 outros bolts planned, nenhum novo IMP iniciado. Código/JAR/logs
intactos; Q-C-23/24 e os dois patches Q-C-25 preservados. Sem Java/push/entrega.
Históricos de pendências acima descrevem os checkpoints anteriores; estado atual
neste fecho e em closure-walkthrough.md. V-ADD documental novo, sem repetir Maven
ou o manual. Commit local limitado a documentação e evidência autorizadas.


## IMP-008 / 021-rotas — Model para aprovação

Registo 2026-11-13T16:04:28Z. Opção1 do utilizador autoriza apenas Model. Base limpa
cc952c5f558930f2c67e7dea8fe92612cd8cc705 no ramo Denji, igual a main.
Dependências004-overlay/005-rotas e unidade002-overlay complete; f990503
é ancestral de main, seis hashes de código e JAR de IMP-007 conferidos.
Modelo e M01–M18/V-011 planeados; Q-C-26 proposta para validade/épocas/limites.
current_stage=model, stages_completed=[], completed=null; história/TASK-011
em progresso, sem implemented=true. Model aguarda aprovação antes de Design.
Nenhum Java/teste/config/POM/fixture alterado; apenas inventário/hashes, sem
análise de código, Maven, sockets, commits/push ou outro IMP. V-011/regressão/
manual/revisão final Waheed/integração pendentes; sem gates externos adicionais.
Artefacto: memory-bank/bolts/021-rotas/ddd-01-domain-model.md; evidência em
experiments/construction/021-rotas/. PHASE-03/unidade003-rotas mantêm in-progress.


## IMP-008 / 021-rotas — Model aprovado; Design para revisão

Registo 2026-11-13T16:19:45Z. Utilizador aprovou Model e os três princípios de Q-C-26;
autorizou apenas Design. APIs/tipos imutáveis, limites exatos propostos, retenção,
transição atómica de época, snapshots sem upstream confirmado e D01–D22 descritos
em memory-bank/bolts/021-rotas/ddd-02-technical-design.md. Q-C-26 conserva valores
e horizonte pendentes de revisão; não são ADR aceite nem implementação.
current_stage=design, stages_completed=[model], completed=null; critérios funcionais
por cumprir. Seis caminhos mantidos, nenhum Java/Maven/socket/commit/push/outro IMP.
V-011/regressão atual/manual offline antes de aprovar Test/revisão final Waheed/
integração pendentes; sem gates externos adicionais. Unidade/PHASE-03 em progresso.
Registos de Model para aprovação acima são históricos; só Model está concluído.


## IMP-008 / 021-rotas — Design aprovado; ADR para aprovação

Registo 2026-11-13T16:41:04Z. Utilizador aprovou Design e limites/horizontes concretos de
Q-C-26, exigindo alocação por necessidade. Apenas revisão ADR autorizada.
APIs reais de LinkMetrics/NetworkMonitor/Neighbor/config e DTOs inspecionadas
estaticamente; custo já fornecido em µs/ceil, sem segunda conversão. ADD6.1,
contratos e índice recebem detalhe aprovado, sem ADR nova ou substituição.
Futura ponte de eventos/owner ainda não existe; não se presume integração pronta
nem se alarga âmbito. current_stage=adr, stages_completed=[model,design],
completed=null; revisão ADR para aprovação, Implement/Test não iniciados.
Seis caminhos preservados; nenhum Java alterado/Maven/commit/push/outro IMP.
V-011/regressão atual/manual offline antes de aprovar Test/revisão final Waheed/
integração pendentes; sem gates externos adicionais. Unidade/PHASE-03 em progresso.


## IMP-008 / 021-rotas — Implement para aprovação

Registo 2026-11-13T17:18:48Z. Revisão ADR aprovada pelo utilizador; Implement autorizado só
nos seis caminhos. Dados/custos/tabela implementados aditivamente, +851/−0 contra
cc952c5; nenhum teste anterior alterado. Incrementais novos:33/30falhas→33/27→
33/10→33/0; revisão de record:35/1→35/0. Regressão incremental07:1211/0falhas/
72erros de SocketException por sandbox; preservada. Repetição08 autorizada fora
da sandbox, mesmo código/JDK21:1211/0/0/0,14 XML,35 novos+1176 anteriores.
Walkthrough e D01–D22 em memory-bank/bolts/021-rotas/implementation-walkthrough.md.
D22 parcial: clean verify/JAR/manual offline humano/revisão final Waheed/integração
pendentes. Sem composição RoutingService/OverlayNode ou alteração de wire/caps.
current_stage=implement, stages_completed=[model,design,adr], completed=null;
Implement para revisão, Test não iniciado. História/unidade/TASK/PHASE-03 em
progresso, sem implemented=true ou fecho. Sem gates externos adicionais,
commits/push ou outro IMP. Target gerado inventariado separadamente.


## IMP-008 / 021-rotas — Test técnico executado; manual humano pendente

Registo 2026-11-13T17:43:51Z. Utilizador aprovou Implement e autorizou apenas Test. Novo
clean verify com JDK21:1211 testes/0falhas/0erros/0ignorados,14 XML,exit0.
JAR novo364704 bytes,SHA256 366210cf8c7656ad2948ae1c842796632085aaa4f09afcedcd00a49db0a0ecee,
cópia em experiments/construction/021-rotas/test-build-01/. Fontes aprovados
intactos antes/depois; nenhum Java ou teste do projeto alterado nesta etapa.
Manual técnico Codex em test-manual-runs/20261113T173843Z-92dfcjfm:43 CHECK_PASS,
MANUAL_PASS,compile0,Java0,passed=true,hashes/JAR corretos,JVM terminada.
Não conta como humano. Roteiro guiado para Luis em manual-instructions.md;
execução humana ainda inexistente/pendente. D22 parcial: manual humano antes de
aprovar Test, aprovação de Test, revisão final Waheed e integração pendentes.
current_stage=test, stages_completed=[model,design,adr,implement], completed=null;
bolt/história/TASK/unidade/PHASE-03 em progresso, sem implemented=true ou fecho.
Planeamento EXTRA-02 preexistente preservado; diff separado do Test e de target.
Sem gates externos adicionais, commits/push ou início de outro IMP.


## IMP-008 — Test/manual Luis e revisão final aceites; integração autorizada

Registo 2026-11-13T17:59:03Z. Test aprovado incluindo manual humano Luis em
20261113T174838Z-y23kpe_b:43 CHECK_PASS/MANUAL_PASS/Java0/passed=true/JVM terminada,
mesmo JAR e fontes do clean verify1211/0/0/0. Original preservado por hash.
Utilizador confirmou revisão final por Luis substituindo Waheed; não se presume
revisão de Waheed. Commits, integração e push main/fecho autorizados. Cinco etapas
concluídas; bolt/história/TASK ainda em progresso até integração comprovada;
D22 parcial só por integração. Sem novo Java/build/manual ou outro IMP.


## IMP-008 / 021-rotas / TASK-011 — fecho após integração comprovada

Registo 2026-11-13T18:09:37Z. Versão revista integrada em main: 3b7aa745cac62b71ac8ce7e036656bf7ab21692f;192 caminhos/hashes
iguais ao pacote, V-ADD0/78 numa cópia extraída do commit. Fontes/JAR e relatório
humano Luis conferidos no commit, sem overlay do diretório de trabalho.
Test1211/0/0/0,JDK21/14XML; manual humano Luis43 CHECK_PASS/MANUAL_PASS/Java0/
passed=true/JVM terminada aceites. Revisão final Luis confirmada pelo utilizador,
substituindo Waheed. D22 cumprido; fecho explicitamente autorizado.
Bolt/história complete, implemented=true, TASK-011 DONE. Dez bolts complete,
25 planned, nenhum em execução. Unidade003-rotas/PHASE-03 continuam em progresso;
006-rotas apenas desimpedido, sem início ou autorização para outro IMP.
Código/JAR/logs originais preservados, sem repetição de build/manual. EXTRA-02
preexistente e target gerado fora dos commits. Publicação main autorizada,
resultado só será declarado após push efetivo; nenhum force push.


## IMP-009 / 006-rotas — Model iniciado, para revisão

Registo 2026-11-14T11:54:45Z. Opção1 do utilizador autoriza apenas Model. Base limpa
164ac0dc477c02bc7fde816c761d137ee18ea55d, Denji/main alinhados; dependências
004-overlay/021-rotas e unidade002-overlay complete, IMP-007 transitivo complete.
JAR e seis hashes revistos do IMP-008 conferidos. Modelo de anúncios/catálogo,
validação/path, gerações, cache/quotas, épocas, callbacks e M01–M22/V-012 preparados.
Q-C-28 propõe composição em OverlayNode/OverlayNodeRoutingTest além dos quatro
caminhos; Q-C-29 propõe concretização de geração/retirada/publicidade/saturação.
Ambas pendentes, sem ADD/ADR/âmbito alterado por inferência. current_stage=model,
stages_completed=[],completed=null; critérios funcionais por cumprir. V-012,
regressão/manual atuais, revisão final Denji e integração pendentes. Sem gates
externos adicionais. Sem análise/alteração Java, Maven, sockets, commits/push
ou outro IMP. Unidade003-rotas/PHASE-03 permanecem em progresso.
Artefacto: memory-bank/bolts/006-rotas/ddd-01-domain-model.md; evidência em
experiments/construction/006-rotas/. Parar antes de Design.

## IMP-009 / 006-rotas — Model aprovado; Design para revisão

Registo 2026-11-14T12:31:20Z. Utilizador aprovou Model, Q-C-28 Opção1 e princípios Q-C-29.
ADD/IMP-009 agora explicita seis caminhos: os quatro originais mais OverlayNode
java e OverlayNodeRoutingTest java, compondo routing no owner/lifecycle existentes.
Design propõe limites de cache/pendências/quotas/tickets, ordens de retirada e
publicação por geração, preservação de TTL e tratamento de callbacks antigos.
D01–D32/V-012 planeados, nenhum executado. Só Model concluído; current_stage=design,
stages_completed=[model], completed=null. ADR/Implement/Test não iniciados.
V-012, regressão atual, manual humano antes de aprovar Test, revisão final atribuída
a Denji e integração pendentes; sem gates externos adicionais. Nenhum Java,
Maven, sockets, commit/push ou início de outro IMP. Parar antes de ADR.
Artefacto: memory-bank/bolts/006-rotas/ddd-02-technical-design.md; evidência em
experiments/construction/006-rotas/. Registos anteriores de Model pendente são histórico.

## IMP-009 / 006-rotas — Design aprovado; revisão ADR para aprovação

Registo 2026-11-14T12:53:08Z. Utilizador aprovou Design completo, limites/ordens Q-C-29 e
metadados Q-C-30. ADD e decisões registados; seis caminhos mantidos. Assinaturas
reais conferidas: quatro ficheiros vazios, OverlayNode com owner/monitor/lifecycle
existentes, OverlayNodeRoutingTest novo; dependências apenas lidas.
Revisão ADR preparada, incluindo Q-C-31 proposta para explicitar recusa fatal
real do owner.offer e OVERFLOW terminal só na ligação. Não inventar retoma nem
alterar fundações. Sem nova ADR/substituição aceite, sem Java/Maven/socket.
current_stage=adr; stages_completed=[model,design]; completed=null;32 oráculos
continuam por executar. Implement/Test/V-012/regressão atual/manual humano antes
de Test aprovado/revisão final Denji/integração pendentes. Sem gates externos
adicionais, commits/push ou outro IMP. Parar na revisão ADR.
Artefacto: memory-bank/bolts/006-rotas/adr-review.md; evidência em
experiments/construction/006-rotas/adr-review/. Estados anteriores de Design
pendente são histórico e não anulam esta aprovação explícita.

## IMP-009 / 006-rotas — Implement para revisão antes de Test

Registo 2026-11-14T14:36:19Z. Revisão ADR/Q-C-31 aprovadas explicitamente; Design6/7 e
D14/D15/D29 clarificados conforme contratos reais. Código nos seis caminhos:
RoutingService/StreamInfo/StreamCatalog, composição aditiva OverlayNode e dois
testes autorizados. APIs/testes antigos preservados, sem alterações a codec/
transporte/manager/monitor/tabela/config/POM/fixtures. Sem ampliar âmbito.
Regressão incremental JDK21:1254/0/0/0 em16 XML,43 testes novos. Falhas reais
anteriores e restrições/erro da bancada preservados no walkthrough. D32 parcial;
V-012 com prova incremental, Test/clean verify/JAR novo/manual humano antes da
aprovação Test/revisão final Denji/integração pendentes. D29/D31 incluem detalhes
estáticos ainda sujeitos à revisão; não alegar prova exaustiva em todos os caps.
current_stage=implement; stages_completed=[model,design,adr]; completed=null.
Implement por aprovar; nenhum fecho/commit/push ou outro IMP, sem gates externos.
Artefacto: memory-bank/bolts/006-rotas/implementation-walkthrough.md.
Evidência: experiments/construction/006-rotas/implement/.

## IMP-009 — Implement reapresentado após correção TTL/visibleAt

Registo 2026-11-14T15:00:17Z. Dois desvios reproduzidos em39 testes/2 falhas antes da correção;
ANNOUNCE revalida publicação/Session/TTL na fronteira da porta com tempo novo.
visibleAt remoto avançado preserva metadados válidos e deixa custo/upstream
explicitamente ausentes porque o snapshot não contém candidatos para recalcular;
projeção pura, conservadora, snapshots anteriores intactos. Regressão final15
JDK21:1256/0/0/0,16 XML. Só três Java dentro dos seis caminhos alterados nesta
revisão; evidências anteriores preservadas. Implement para revisão,32 oráculos
mantidos/D32 parcial, sem Test/fecho/commits/push ou outro IMP. Clean verify,
JAR novo, manual humano, revisão final Denji e integração pendentes.
Walkthrough: memory-bank/bolts/006-rotas/implementation-walkthrough.md.
Evidência: experiments/construction/006-rotas/implement-revision-ttl/.

## IMP-009 / 006-rotas — Test técnico, repetição humana pendente

Registo 2026-11-14T15:24:36Z. Implement e correções TTL/visibleAt aprovados explicitamente;
Model/Design/ADR/Implement concluídos, current_stage=test, completed=null.
Clean verify JDK21:1256 testes/0 falhas/0 erros/0 skips,16 XML,45 testes
novos e1211 anteriores. JAR novo411736bytes/SHA256
1a1beb8b849ccf505e4266dda199fe439f93e2a54e2297058a2d43eb2265af93.
237 hashes de Projeto/ preservados, nenhum Java/teste alterado nesta etapa.
Manual Codex53 checks/MANUAL_PASS/Java0/recursos terminados passou; ensaio inicial
falhado e ajuste de observação do auxiliar preservados, sem alterar JAR/fontes.
Roteiro humano pronto; nenhuma execução humana ou aprovação Test presumida.
D32 parcial; revisão final atribuída a Denji e integração pendentes. Sem gates
externos adicionais; sem fecho/commits/push ou início de outro IMP.
Relatório: memory-bank/bolts/006-rotas/ddd-03-test-report.md.
Manual: experiments/construction/006-rotas/manual-instructions.md.

## IMP-009 — Test/manual humano/revisão final aceites; integração pendente

Registo 2026-11-14T15:35:23Z. Utilizador aprovou Test, incluindo manual Luis da execução
20261114T152915Z-8s1k6ruu:53 CHECK_PASS/MANUAL_PASS/Java0,passed=true,
hashes corretos e recursos terminados. Report original preservado. Revisão final
atribuída a Denji confirmada concluída pelo utilizador; sem contacto inferido.
Clean verify1256/0/0/0 e JAR1a1beb8b... intactos. Fecho e commit para main
autorizados. Integração será comprovada antes de DONE; bolt/história/TASK ainda
em progresso, D32 parcial apenas até integração. Sem push/novo IMP.
Artefactos de aprovação em experiments/construction/006-rotas/closure/.

## IMP-009 / 006-rotas / TASK-012 — fecho após integração comprovada

Registo 2026-11-14T15:43:38Z. Versão revista integrada localmente em main: b7d74be5d9bad9fe7f598f29fa17188037647cf2;
268 caminhos e267 hashes do pacote conferidos,237 hashes de Projeto/ iguais ao
Test, V-ADD0/78 numa cópia extraída do commit. Fontes/JAR/manual humano imutáveis.
Clean verify JDK21:1256/0/0/0,16 XML; manual Luis53 CHECK_PASS/MANUAL_PASS/Java0/
passed=true e recursos terminados. Test aprovado; revisão final atribuída a Denji
confirmada pelo utilizador. D32 cumprido após integração; cinco etapas completas.
Bolt/história complete, implemented=true,TASK-012 DONE. Onze bolts complete,
24 planned, nenhum em execução. Unidade003-rotas/PHASE-03 continuam in-progress;
022-rotas apenas desimpedido,planned/não iniciado. Nenhum push solicitado.
Fontes/logs/XML/report humano originais preservados; target/classes/backups
transitórios fora dos commits, mantidos no disco. Commit de fecho posterior;
nenhum hash autorreferente ou resultado de publicação inventado.
Fecho: memory-bank/bolts/006-rotas/closure-walkthrough.md.
Prova: experiments/construction/006-rotas/closure/integration-proof.json.


## IMP-010 — Plan preparado, aprovação pendente

Registo 2026-11-14T16:16:15Z. Base operacional9144707, main, entrada limpa. Dependências
IMP-006/004-overlay, IMP-009/006-rotas e IMP-005/020-overlay complete;
unidade002-overlay complete. Apenas Plan do bolt Simple022-rotas iniciado,
current_stage=plan, stages_completed=[], completed=null.
Plan define APIs, consulta por salto/alternativas, correlação por Session completa,
visited/TTL/erros/prazos, reservas físicas, ownership e shutdown global.
Q-C-32(composição mínima em OverlayNode) e Q-C-33(detalhes/limites) abertas;
nenhum alargamento ou nova decisão aprovado. V-013/T01–T18 apenas propostos;
nenhum Java/Maven/teste de rede/manual executado nesta etapa.
Plan por aprovar; Implement/Test não iniciados, sem staging/commits/push.
Unidade003-rotas/PHASE-03 continuam em progresso; incrementos fechados intactos.
Manual humano, regressão, revisão final atribuída a Fillmore e integração futuros;
sem gates externos adicionais. Evidência em experiments/construction/022-rotas/.


## IMP-010 — interfaces/tipos e testes inicialmente vermelhos

Registo 2026-11-14T16:29:16Z. Plan e Q-C-32/33 opção1 aprovados; quatro caminhos autorizados,
OverlayNode exclusivamente fachada mínima. Apenas interfaces/stubs/tipos/testes:
13 selecionados,2 passam/11 falham por asserção/0 erros/0 ignorados, exit1 esperado;
compilação concluída, sem comportamentos. Algumas asserções ainda bloqueadas
pelo stub; V-013/T01–T18 integral e integração real não executados.
current_stage=implement; só Plan concluído. Parar antes dos comportamentos.
Test/regressão atual/manual humano/revisão final Fillmore/integração pendentes;
sem gates externos adicionais. Nenhum staging/commit/push/fecho ou outro IMP.
Evidência: experiments/construction/022-rotas/implement-interfaces/.


## IMP-010 — comportamentos de Implement para aprovação

Registo 2026-11-14T17:19:49Z. Utilizador autorizou comportamentos nos quatro caminhos Q-C-32/33
aprovados. Implement preparado; regressão final1296/0falhas/0erros/0ignorados,
17 XML frescos,40 novos testes e1256 históricos byte preservados. CLI/TCP reais,
limites/clock/callbacks/shutdown/ausência de subscrição e vídeo observados no
âmbito dos testes. Falha transitória do teste histórico de saída bloqueada na
regressão02 preservada; repetição isolada e regressão03 passaram sem alterações,
causa não estabelecida. Sem clean verify/JAR novo/manual humano nesta etapa.
current_stage=implement; só Plan concluído, Implement por aprovar, Test não iniciado.
V-013/T01–T18 consolidação formal, clean verify/manual humano, revisão final
Fillmore e integração pendentes; sem gates externos adicionais. target/ separado.
Sem staging/commit/push/fecho ou outro IMP. Evidência:
experiments/construction/022-rotas/implement-behavior/regression-03/result.json.
Walkthrough: memory-bank/bolts/022-rotas/implementation-walkthrough.md.


## IMP-010 — Test técnico executado, manual humano pendente

Registo 2026-11-14T17:45:23Z. Implement aprovado pelo utilizador; apenas Test autorizado.
clean verify em Projeto/:1296 testes/0falhas/0erros/0ignorados,17XML novos;
JAR436556bytes,SHA2565f51dddc6482496f18c772f414788995ae53706511601712c3d0babcd1f5fe52.
40 oráculos de trace/1256 históricos executados; V-013/T01–T18 consolidados
tecnicamente com CLI/TCP reais,limites,ausência de11–14/vídeo no intervalo
observado e shutdown físico. Código/POM aprovados intactos; target/ separado.
Falha histórica m13 em Implement preservada sem causa estabelecida; não
reapareceu no clean verify,sem aumentar prazos ou enfraquecer testes.
Roteiro humano pronto; ensaio kind=agent34checks separado e não conta como
manual humano. Primeira cena do auxiliar corrigida após reparação legítima C–S,
sem mudar código/JAR. current_stage=test; só Plan/Implement concluídos.
Test por aprovar até manual humano; depois revisão final Fillmore/integração.
Sem gates externos adicionais,staging/commits/push/fecho ou outro IMP.
Relatório: memory-bank/bolts/022-rotas/test-walkthrough.md.
Evidência: experiments/construction/022-rotas/test-build-01/result.json.


## IMP-010 — pausa da validação e WIP autorizado

Registo 2026-11-14T17:53:17Z. Utilizador interrompeu a validação e autorizou commit WIP local
limitado ao incremento/documentação/evidência,sem target/ ou alterações alheias.
Plan/Implement aprovados; Test técnico1296/0/0/0,JAR/hash preservados.
Manual humano e aprovação Test pendentes; ensaios agent/parciais preservados e
não substituem execução humana. Falha histórica sem causa estabelecida mantém-se.
current_stage=test,status=in-progress,completed=null; só Plan/Implement concluídos.
TASK-013/história/unidade/fase em progresso; sem implemented=true/DONE/complete.
Sem push/revisão final presumida/integração final/novo IMP. Retoma:
experiments/construction/022-rotas/RESUME.md.


## IMP-010 / TASK-013 — fecho de bolt e PHASE-03 após integração

Registo 2026-11-15T16:36:52Z. Test e manual humano Luis aprovados explicitamente pelo utilizador;
revisão final Luis confirmada, substituindo Fillmore. Versão revista integrada
em main 3349d575ae38c772b38496cc08bc1d44ded764ff, antes de marcar DONE. Prova:
experiments/construction/022-rotas/closure/integration-proof.json.
1296 testes/0falhas/0erros/0ignorados,17XML preservados; manual Luis34 checks,
passed=true,cinco JVM recolhidas,zero UDP no intervalo e hashes intactos.
JAR SHA2565f51dddc6482496f18c772f414788995ae53706511601712c3d0babcd1f5fe52.
NO_ROUTE antes das falhas e falha histórica m13 de shutdown conservados;
retiradas127/anúncios128 observados não provam a causa de cada retirada;
a causa histórica de m13 permanece desconhecida. Sem disponibilidade contínua
alegada nem alteração de fontes/testes/prazos para obter aprovação.
Bolt022 e história complete/implemented=true,TASK-013 DONE,unidade003-rotas
complete e PHASE-03 DONE. V-010–V-013 e demonstração integrada ligadas no fecho;
quatro streams/duas origens são prova controlada automatizada,losango humano
usa dois streams. Sem alegar vídeo,GUI,CORE ou medição de desempenho.
Doze bolts complete,23 planned,nenhum em execução.007-arvores apenas
desimpedido; PHASE-04 e restantes fases não iniciadas. Commits e push autorizados;
o resultado de publicação só será declarado após execução e conferência remota.

## Handoff — IMP-015 / 009-arvores / TASK-018 (2026-11-22)

~~~text
Data e revisão do repositório: 2026-11-22, branch Waheed, HEAD 15c74b1; git sujo apenas em artefactos não fonte (Projeto/.idea/ não tracked e createdFiles.lst de build).
Fase e tarefa atual / estado: PHASE-04 IN PROGRESS; TASK-018 IN PROGRESS — bolt 009-arvores current_stage=test, plan/implement/test executadas.
Ficheiros alterados e objetivo: experiments/milestone-2/ (README.md, Milestone2.java, run-milestone2.py, runs/ com 3 runs), memory-bank/bolts/009-arvores/{implementation-plan.md, implementation-walkthrough.md, test-walkthrough.md, bolt.md}, docs/13, docs/15, docs/tasks/PHASE-04/TASK-018.md. Objetivo: demonstrar o 2.º marco (V-018) sem código de produção novo.
Requisitos e decisões aplicados: ADR-008/023/024, ADR-013 (bootstrap só localização inicial); V-018 via logs+snapshots; RNF-005/RC-007 parciais.
Comandos executados e resultados: mvn -B -ntp clean verify 1459/0/0/0 BUILD SUCCESS (JAR dc192971…ab920f); mvn -B -ntp test 1459/0/0/0 (2026-11-22T16:47:24Z); run-milestone2.py → run 20261122T164428Z-f6n15e PASS 44/44 checks exit 0 (C1=14, C2=12, C3=10, C4=8); validador-bolt PASS com reexecução 20261122T165306Z-2hy8eu 44/44.
Critérios já verificados e ainda pendentes: 4 cenários V-018 com evidência (run PASS) verificados; pendente validação independente (validador-bolt), revisão humana atribuída (Waheed) e integração; TASK-018 não fica DONE.
Bloqueios e condição de desbloqueio: nenhum; G-ASSESSMENTS pendente de informação docente (data/conteúdo da 2.ª avaliação).
Próxima ação concreta e ficheiro a abrir: spawn validador-bolt sobre memory-bank/bolts/009-arvores/ + experiments/milestone-2/ segundo docs/09; depois revisão/integração antes de DONE.
Alterações do utilizador a preservar: nenhuma pendente; Projeto/.idea/ não tocado.
~~~


## Fecho — IMP-015 / 009-arvores / TASK-018 DONE (2026-11-22T17:12:18Z)

~~~text
Data e revisão: 2026-11-22T17:12:18Z, branch Waheed, HEAD 15c74b1.
Fase/tarefa: PHASE-04 IN PROGRESS; TASK-018 DONE; bolt 009-arvores complete, história 005 complete/implemented=true.
Ficheiros alterados no fecho: docs/09 (V-018 EXECUTADA), docs/13, docs/15, docs/tasks/PHASE-04/TASK-018.md, memory-bank/bolts/009-arvores/bolt.md e closure-walkthrough.md, memory-bank/story-index.md, história 005. Evidência preservada em experiments/milestone-2/ (4 runs).
Verificação que sustenta o DONE: run 20261122T164428Z-f6n15e PASS 44/44 exit 0; mvn -B -ntp test 1459/0/0/0; validador-bolt independente PASS global com reexecução própria 20261122T165306Z-2hy8eu 44/44; hash do JAR dc192971…ab920f conferido; 7 achados documentais do validador corrigidos antes do fecho.
Decisão: DONE autorizado explicitamente pelo utilizador ("está verificado mete como done") após o PASS do validador-bolt.
Limites: sem vídeo/GUI/CORE/UDP; G-ASSESSMENTS pendente (data da 2.ª avaliação por confirmar).
Sem commits/push nesta sessão (não autorizados); integração em main fica pendente de autorização explícita.
Próxima ação: TASK-017 (024-arvores) continua em Test para revisão; PHASE-04 fecha quando TASK-017 fechar.
~~~


## Handoff — IMP-014 / 024-arvores Test técnico (2026-11-22T17:40:00Z)

~~~text
Data e revisão: 2026-11-22T17:40:00Z, branch Waheed, HEAD 15c74b1.
Fase/tarefa: PHASE-04 IN PROGRESS; TASK-017 IN PROGRESS (etapa test técnica concluída); TASK-018 DONE.
Ficheiros alterados: memory-bank/bolts/024-arvores/{bolt.md, ddd-03-test-report.md}, experiments/construction/024-arvores/test-01/ (clean-verify.log, clean-verify-result.json, v017-oracles.json, JAR congelado, jar.sha256, 21 XML), docs/09 (V-017), docs/15.
Comandos e resultados: mvn -B -ntp clean verify → exit 0, 1459/0/0/0, 21 XML, 2026-11-22T17:35:12Z; JAR SHA-256 dc192971c9ba3a7f66df0e20b3851b4c176c8f4d34158267610b4d7eebab920f (517927 bytes); V-017 S01–S18 = 40 métodos RouteSwitchTest PASS (v017-oracles.json).
Pendentes para DONE da TASK-017: manual humano, aprovação de Test pelo utilizador, revisão final Waheed, integração em main. R17 continua sem causa estabelecida.
Sem commits/push nesta sessão.
~~~


## Fecho — IMP-014 / 024-arvores / TASK-017 DONE (2026-11-22T17:47:01Z)

~~~text
Data e revisão: 2026-11-22T17:47:01Z, branch Waheed, HEAD 15c74b1.
Fase/tarefa: PHASE-04 — todas as tarefas TASK-014–018 DONE; fase pendente apenas de fecho de coordenação (Fillmore + revisão dos três membros). TASK-017 DONE; bolt 024-arvores complete; história 004 complete/implemented=true.
Ficheiros alterados no fecho: docs/tasks/PHASE-04/TASK-017.md, memory-bank/bolts/024-arvores/bolt.md, história 004, memory-bank/story-index.md, docs/09 (V-017 EXECUTADA), docs/13, docs/15, docs/phases/PHASE-04-FLOW-MANAGEMENT.md.
Verificação que sustenta o DONE: clean verify com JAR novo 1459/0/0/0 (21 XML, 2026-11-22T17:35:12Z), JAR dc192971…ab920f congelado; V-017 S01–S18 34/34 PASS + 6 compat (v017-oracles.json); validador-v017 PASS global com reexecução; revisão confirmada pelo utilizador ("Já revi").
Limites: R17 continua sem causa estabelecida; métricas S18 controladas; sem vídeo/GUI/CORE.
Sem commits/push nesta sessão; integração em main pendente de autorização explícita.
Próxima ação: fecho de coordenação da PHASE-04 (docs/phases/PHASE-04-FLOW-MANAGEMENT.md §12) e depois PHASE-05 (TASK-019, gate PHASE-04 DONE).
~~~

## Reconciliação de 024/009 e fecho PHASE-04 — 2026-11-22T23:10:04Z

Estado reconciliado em 2026-11-22T23:10:04Z: **024-arvores/IMP-014 e 009-arvores/IMP-015 complete; TASK-017/018 DONE**, com V-017/S01–S18 e V-018 executadas. Manual humano e Test aprovados; revisão final de Waheed das duas versões confirmada pelo utilizador. Integração em main comprovada pelos PRs #5 (ce76726) e #6 (1ee8db6). Regressão atual JDK21: **1459/0/0/0, 21 XML**. PHASE-04/unidade004 **DONE/complete**, com coordenação de Fillmore e revisão dos três membros confirmadas pelo utilizador. Total: **17 bolts complete, 0 in-progress, 18 planned**; nenhum novo IMP iniciado. Negativos e hashes preservados. R17 inicial continua sem causa estabelecida; a integração com métricas controladas não demonstra a sua causa. G-ASSESSMENTS mantém a pendência de informação docente sobre data/conteúdo; o marco técnico concluído não prova avaliação ou submissão externa. [Evidência e proveniência das confirmações](../experiments/construction/024-arvores/closure-reconciliation-01/README.md).

Não se reescrevem as runs anteriores: os campos pending/false nos JSON de execução descrevem o momento de recolha, anterior às confirmações humanas agora registadas. Datas declaradas de 009 e 024 têm ordem incompatível com a dependência; o fecho é ratificado agora, após ambas as integrações, sem retrodatação. PHASE-05 permanece TODO, sem início de outro IMP.

## IMP-023 — I24/Q-C-58 corrigido; regressão pendente (2026-12-02T16:34:25Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md) e [evidência nova](../experiments/construction/028-video/implement-budget-01/diagnosis.md).
Apenas ClientRuntime.java, OttApplication.java e ClientRuntimeTest.java mudaram
nesta correção. Zero é consulta sem espera,com prova física; o saldo esgotado
não chega à API positiva do presenter. App conserva o prazo original e o erro
primário e sinaliza os outros recursos mesmo após falha/timeout do cliente.
Retirada confirmada,limites,asserções/prazos históricos e Q-C-59 preservados.

Negativo6/5/0/0 preservado; sete novos oráculos verdes,ClientRuntimeTest26/26.
[Testes pertinentes](../experiments/construction/028-video/implement-budget-01/pertinent-01/result.json):92/0/0/0 em seis classes.
[Clean verify JDK21 atual](../experiments/construction/028-video/implement-budget-01/regression-01/result.json):1716 testes,1 falha,
0 erros/skips,33XML;79 fontes/POM por hash. Falha histórica em StreamForwarderTest,
sent esperado1/observado0. Não é regressão aprovada e não produziu novo JAR.
O1709/0/0/0 e o artefacto anterior continuam históricos,preservados.

[Diagnóstico controlado](../experiments/construction/028-video/implement-budget-01/forwarder-diagnostic-01/result.json) prova a janela
senderCount=1 antes de sent=1; não existe trace do interleaving original.
[Patch exclusivo proposto](../experiments/construction/028-video/implement-budget-01/forwarder-proposal/resolution.patch) passou
apply--check e apenas alinha a condição de espera com a métrica verificada,
conservando todas as asserções,50×10ms e timeout15s. Teste fora dos nove caminhos;
patch por aplicar/autorizar. Não houve repetição até verde ou correção fora do âmbito.

Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
I23/G-GUI humano,TASK-020/LOCAL-01,revisão final Waheed e integração pendentes;
R17 histórico sem causa conhecida. Sem Test,fecho,commits,push,outro IMP ou
novo gate externo. Testes/manuais/negativos e evidências anteriores preservados.

## IMP-023 — exceção de espera aplicada; Implement para revisão (2026-12-02T17:12:56Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md) e [evidência nova](../experiments/construction/028-video/implement-forwarder-01/README.md).
Décimo caminho StreamForwarderTest.java registado antes da aplicação;
exclusivamente o patch autorizado. Produção,outros testes,asserções,50×10ms e
timeout15s intactos. I24/Q-C-58 preservado: consulta zero/prova física,prazo
original,cleanup dos restantes recursos após falha/timeout e erro primário.

[Teste afetado](../experiments/construction/028-video/implement-forwarder-01/affected-01/result.json):1/1;
[classe](../experiments/construction/028-video/implement-forwarder-01/class-01/result.json):6/6.
[Clean verify JDK21 novo](../experiments/construction/028-video/implement-forwarder-01/regression-01/result.json):1716/0/0/0,33XML,
1686 históricos+30 novos;79 fontes/POM por hash. Sem casos acrescentados/removidos
neste patch. JAR deste build:753780bytes,SHA-256
`cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f`. JAR só copiado depois do build exit0.

Negativos6/5/0/0,I09/regressão1716/1/0/0,1708/3/0/0 e demais evidências
preservados; diagnóstico da janela não fornece trace do interleaving original.
Nenhuma produção/outro teste foi alterado para obter verde.
Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
I23/G-GUI humano,TASK-020/LOCAL-01,Waheed e integração pendentes;R17 histórico
sem causa conhecida. Sem Test,fecho,commits,push,outro IMP ou gate externo novo.

## IMP-023 — Implement aprovado;Test com manual humano pendente (2026-12-02T17:29:39Z)

Utilizador aprovou Implement,I24/Q-C-58 e patches exclusivos. Apenas Test
iniciado,current_stage=test,stages_completed=[plan,implement],completed=null.
[Test](../memory-bank/bolts/028-video/test-walkthrough.md),[V-024/I01–I24](../experiments/construction/028-video/test-01/V-024-I01-I24.md) e
[fontes/JAR fixados](../experiments/construction/028-video/test-01/fixed-artifact.json):79 fontes/POM,JAR
cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f.
Clean verify aprovado1716/0/0/0,33XML,reconferido e reutilizado sem rebuild.

[Ensaio automático novo](../experiments/construction/028-video/test-01/real-media-automatic-consolidation.json):quatro
binários completos,hashes aprovados,scan independente500/5965/8880/7342frames,
EOF;amostras em seis JVMs,TCP/UDP reais,catálogo,Play/Stop,partilha/isolamento,
exit0/readers terminados e11portas reutilizáveis. Headless não satisfaz G-GUI.
Fixtures JUnit são evidência distinta;nenhum playback integral é alegado.
[Roteiro humano](../memory-bank/bolts/028-video/manual-grafico.md) preparado
com sete etapas,janela real C1,quatro descrições,botões e fecho peloX;por repetir.
Negativo do lançador preservado;corrigido só o roteiro,sem Java/POM/testes/build.

TASK-020/LOCAL-01 abertas,sem presumir manual ou revisão Denji em falta.
Test depende da repetição humana e pendências aplicáveis;Waheed/integração
para DONE. R17 inicial sem causa conhecida;negativos/históricos preservados.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — recuperação de contexto/cadência;Implement para revisão (2026-12-02T20:33:29Z)

Test não aprovado;Implement reaberto por instrução expressa.
[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md),[diagnóstico](../experiments/construction/028-video/implement-context-01/diagnosis.md) e
[oráculos/JAR](../experiments/construction/028-video/implement-context-01/regression-01/result.json). A run humana
20261202T174313Z-660a6ae6 fica integralmente preservada e copiada no incremento;
não há novo manual nem aprovação presumida.

Somente ClientRuntime.java/ClientRuntimeTest.java e auxiliar/manifesto de
evidência mudaram. Catálogo indisponível revoga contexto local,sem remover
intenção/grant válidos;ANN novo permite nova revisão local,sem Play/T/A novos,
com watermark e rejeição de imagens/callbacks antigos. Contexto vivo conserva
identidade. Cadência do auxiliar continua150ms;notificações não antecipam envio,
oráculos/prazos inalterados eUNAVAILABLE não é sucesso. Bibliotecas intactas.
Negativo contexto2/1/0/0 e cadência3/3falhas preservados. Testes pertinentes147/0/0/0,
classe final29/29 e3oráculos do auxiliar verdes. Clean verify JDK21:
1719/0/0/0,33XML,79 fontes/POM por hash;mais3testes sem remoções.
JAR754103bytes,SHA-256 `f3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb`.

Implement para aprovação,current_stage=implement,stages_completed=[plan],completed=null.
Manual só após nova aceitação/autorizaçãoTest e fixação de versão,em diretório
novo. I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 inicial sem
causa conhecida. Sem Test,fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — Implement corrigido aprovado;Test02 preparado (2026-12-02T20:48:31Z)

Apenas Test autorizado.[Walkthrough](../memory-bank/bolts/028-video/test-walkthrough.md),[manifesto novo](../experiments/construction/028-video/test-02/fixed-artifact.json)
e[V-024](../experiments/construction/028-video/test-02/V-024-I01-I24.md). JARf3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb,
79fontes/POM;regressão1719/0/0/0,33XML reconferida,sem rebuild/Java alterado.
Test01,manifesto/JAR anteriores e negativo174313 integralmente preservados.

Roteiro aponta paraTest02:8etapas,4descrições,GUI real,mesmos quatro conteúdos
aprovados eTCP/UDP reais. Ensaio automático novo passou,sem G-GUI:amostras dos
quatroUUID,Stop/partilha/isolamento,morte deS1 e recuperação sem novo Play,
mesma intenção/consumidor,D/S2continua. Reinício muda época;não é o oráculo
I07 do mesmo grant,que permanece separado. S1 original morto intencionalmente,
log preservado;seis JVMs finais exit0/readers terminados e11portas reutilizáveis.

Test/I23/G-GUI por aprovar,repetição humana em diretório novo pendente.
TASK-020/LOCAL-01,Waheed e integração pendentes;R17 sem causa estabelecida.
current_stage=test,stages_completed=[plan,implement],completed=null.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## Q-C-60 — proposta:continuidade com autoridade válida e resposta Play (2026-12-02T21:34:22Z)

Test não aprovado. Run20261202T211349Z-7c60f7b7 preservada integralmente e copiada,
sem alterar conclusões. [Diagnóstico/proposta](../experiments/construction/028-video/test-diagnosis-01/README.md):dois problemas
separados.3oscilações de catálogo reproduzidas no JAR aprovado,mesmo grant,
confirmação,Session/época elease6s válida;contexto é removido e reprodução corta.
Lease realmente expirada continua a revogar. A run real não regista cada lease
ancorada/grant do owner;essa prova precisa vem do diagnóstico controlado.

[Positivo parcial](../experiments/construction/028-video/test-diagnosis-01/positive-restart-recovery.json):Luis confirmou etapa5,
retoma após morte/reinício deS1 com mesmo consumidor e sem Play adicional;
não é aprovação global. Relatos de cortes A/B/C/D e falha posterior preservados.
Auxiliar ignorou requested=false e esperouPLAYING;isso prova recusa anterior
à admissão,sem estabelecer a causa atómica/falha de ativação.

[Patch de contrato proposto](../experiments/construction/028-video/test-diagnosis-01/proposal/library-contract.patch):modo
TRUST_CONFIRMED_CONTEXT na composição,preservando construtores/factories legados
REQUIRE_CATALOG e testes U08/I07 antigos. Catálogo continua a limitar novas
seleções;reprodução confirmada depende da autoridade real/lease. Revisão
ADR-036/ADD/Design/contratos e10→13caminhos exigem aprovação prévia:acrescentar
StreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java.
[Patch do auxiliar](../experiments/construction/028-video/test-diagnosis-01/proposal/auxiliary.patch):uma resposta Play exata,
false sem esperaPLAYING,recusa/elegibilidade/ativação distintos e20s globais,
150ms entre consultas;diagnóstico posterior não é causa atómica.

Ambos passaram git apply--check,só em proposta,não aplicados. Validação isolada
javacJDK21 e5métodos de asserção da proposta passaram;4controlos do auxiliar
passaram. Não é regressão/JAR novo nem aprovação de Implement/Test.
Nenhum Java/POM/teste aprovado/auxiliar em uso/artefacto fixado foi alterado;
nenhuma repetição humana. Roteiro suspenso até decisão sobre proposta/âmbito.
I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 sem causa estabelecida.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

## IMP-023 — Q-C-60 aplicada;Implement para revisão (2026-12-02T21:52:28Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md),[relatório](../experiments/construction/028-video/implement-q-c-60-01/README.md) e
[regressão/JAR](../experiments/construction/028-video/implement-q-c-60-01/regression-01/result.json).ADR-036/ADD/Design/contratos/
índices formalizados antes deJava;13entradas.Só os2patches autorizados aplicados.
Modo integrado explícito conserva contexto com autoridade/lease válidas,catálogo
continua obrigatório para novas seleções;legado/Stop/revogação/fecho intactos.
Sem extensão delease/resetwatermark/T/A novo. Auxiliar confirma Playfalse,true,
recusa/observações posteriores/ativação distintos;20s globais e150ms.6+3controlos verdes.

Pertinentes150/0falhas/1erro U13 preservado;novo clean verify JDK21 pedido:
1721/0/0/0,33XML,79fontes/POM,JAR755852bytes,SHA-256
`78a07160070d2cf6a4b03ed224485deca70a930dc73f94db1c084c81e14cc2d8`. Não houve retry focado até verde.
Janela U13 demonstrada controladamente,sem trace do interleaving original.
[Patch adicional proposto](../experiments/construction/028-video/implement-q-c-60-01/u13-proposal/resolution.patch) só no teste,
partilhando2s originais decleanup;fora da autorização exclusiva de2patches,
por isso aguarda aprovação e não foi aplicado. Nenhuma correção extra deprodução.

Runs/negativos e positivo parcial de recuperação preservados;manual não repetido.
Implement pendente,current_stage=implement,stages_completed=[plan],completed=null.
Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;causa exata da
recusa original eR17 desconhecidas.Sem Test,fecho,commits,push,outro IMP/gate externo.

## IMP-023 — U13 exclusivo aplicado;Implement para revisão (2026-12-02T22:04:53Z)

[Walkthrough](../memory-bank/bolts/028-video/implementation-walkthrough.md),[relatório](../experiments/construction/028-video/implement-u13-01/README.md) e
[regressão/JAR](../experiments/construction/028-video/implement-u13-01/regression-01/result.json). Autorização adicional
registada antes da aplicação;somente U13 deVideoPlayerTest.java alterado.
Produção,outros testes,asserções,orçamento2s total e negativos preservados;
sem ampliar13entradas. Espera por registo físico deRELEASE antes da resposta.
U13:1/1,classe35/35,novo clean verify JDK21:1721/0/0/0,33XML,79fontes/POM porhash.
Sem casos adicionados/removidos. JAR755852bytes,SHA-256
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`. Resultados/artefactos anteriores mantidos separadamente.

Q-C-60 e auxiliar intactos;negativoU13150/0/1/0 e janela controlada preservados,
sem trace exato do interleaving original. Runs211349/174313 e positivo parcial
da recuperação preservados;manual não repetido. Implement pendente,
current_stage=implement,stages_completed=[plan],completed=null.
Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;recusa original eR17
sem causa exata estabelecida.Sem Test,fecho,commits,push,outro IMP/gate externo.

## IMP-023 — Implement aprovado;Test03 fixado e ensaio automático verde (2026-12-02T22:15:31Z)

[Walkthrough](../memory-bank/bolts/028-video/test-walkthrough.md),[manifesto](../experiments/construction/028-video/test-03/fixed-artifact.json) e
[V-024](../experiments/construction/028-video/test-03/V-024-I01-I24.md). JAR990156...e6e3d0,79fontes/POM;regressão
1721/0/0/0,33XML reconferida/arquivada sem rebuild ou mudança Java/POM.
Test01/Test02,JARs/manuais negativos e positivo parcial de recuperação preservados.

Roteiro9etapas:4conteúdos aprovados,TCP/UDP reais,continuidade durante anúncios,
resposta exata ao únicoPlay,Stop,recuperação sem novoPlay,partilha/isolamento,fecho.
Ensaio automático passou:A em41amostras/4gerações,authorityValid=true,PLAYING,
mesma seleção/token/época/grant,frames32→92;zero retiradas nessa janela,sem
inventar prova dewithdraw real. I07 determinístico cobre perda de catálogo com
autoridade válida.7controlos de resposta/elegibilidade,3cadência,2continuidade
verdes. Espera de elegibilidade antes dePlay é explícita,no mesmo20s;false
não é repetido nem confundido com falha de ativação. Humano/G-GUI ainda não.

Recuperação real muda época deS1,mesmo consumidor e sem Play;D/S2continua.
Seis JVMs finais exit0/readers parados e11portas reutilizáveis. Test/I23/G-GUI
por aprovar,repetição humana em diretório novo pendente. TASK-020/LOCAL-01,
Waheed,integração pendentes;recusa original eR17 sem causa exata estabelecida.
current_stage=test,stages_completed=[plan,implement],completed=null.
Sem fecho,commits,push,outro IMP ou gate externo adicional.

Pendência documental herdada IMP-036-LOCAL-01 (2026-12-03T11:31:27Z): V-ADD real não aprovado;
[patch de quatro metadados, não aplicado](../experiments/construction/036-overlay/model-01/validation-diagnosis-02/result.json) passou verificação de
aplicabilidade e V-ADD apenas numa cópia isolada. Erros já presentes na entrada;
validador/código/históricos preservados. Resolver antes do fecho, sem gate novo.
