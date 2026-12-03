---
bolt: 014-core
implementation: IMP-024
status: complete
completed: "2026-12-03T17:20:25Z"
---
# Fecho do 014-core e do IMP-024

Luis confirmou o teste pessoal em CORE com resultado positivo e revisto e
autorizou o fecho. A confirmação abrange V-025-A, G-CORE e G-GUI. O parecer
registado é o que Luis comunicou. O nome de um revisor independente ficou
por indicar. Os cinco terminais registaram `java_exit=0 awk_exit=0` e a
inspeção posterior encontrou a sessão CORE 1 removida e zero processos da
aplicação no contentor.
[Test](test-walkthrough.md) ·
[Confirmação e excertos](../../../experiments/construction/014-core/test-01/human-acceptance-01/report.json)

A versão revista `bb5e68486bedab5d17d3d5c3bafdbc9114594aea` foi integrada
por fast-forward em `main` local. A leitura dessa base confirmou os SHA-256
de 69 ficheiros, incluindo o JAR, a topologia, os perfis e o relatório pessoal.
Os hashes dos cinco excertos pessoais conferiram com o relatório. Os quatro
preflights e a nova verificação do volume confirmaram as 13 entradas do
manifesto, incluindo os dois conteúdos completos A e B.
[Verificação da integração](../../../experiments/construction/014-core/closure-01/integration.json)

Os negativos e as limitações de Test ficam preservados, incluindo a primeira
recusa de Play em C1, com causa desconhecida, e o requisito de um JDK 21
gráfico compatível com a imagem. As contagens de frames apresentadas no
relatório vieram do ensaio automático em duas janelas X11. A confirmação
pessoal é a evidência da observação visual na segunda execução.

IMP-024 fica DONE e a história 001 do CORE fica `complete` com
`implemented: true`. A TASK-025 continua em curso até V-025-B, no 029-core,
comprovar a partilha no tronco, os ramos e o efeito do último Stop.
[Saída do fecho](../../../experiments/construction/014-core/closure-01/bolt-complete.log) ·
[V-ADD de fecho](../../../experiments/construction/014-core/closure-01/v-add.md)

A validação documental posterior confirmou zero erros e atualizou o estado de
bloqueio de 029-core, agora sem dependências incompletas.
