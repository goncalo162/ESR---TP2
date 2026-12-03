---
bolt: 036-overlay
status: complete
completed: "2026-12-03T16:13:38Z"
---
# Fecho do IMP-036 e da TASK-035

O utilizador conferiu o delta, os 79 hashes Java/POM, o hash do relatório pessoal
e o V-ADD. Confirmou que a versão estava validada e autorizou explicitamente o
fecho. Essa é a aceitação técnica final registada. O registo não atribui um
parecer independente a Waheed ou a outro membro da equipa.
[Pacote revisto](closure-review.md) · [Registo de fecho](../../../experiments/construction/036-overlay/closure-01/closure.json)

Integração por fast-forward em `main` local da versão `9336b391be717752c59a5ab09e5d8c188511d4b3`, a partir de
`126fa2f71bb879f507c5096b4ed5c09e4df9dcb5`. A verificação a partir de um arquivo Git de `main` confirmou
os 79 hashes Java/POM, os 2001 ficheiros preservados, o delta dos nove ficheiros
Java e o V-ADD com zero erros. O JAR tem SHA-256 `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81` e o
relatório manual tem SHA-256 `42ce419e71aba6b7a1b7fa81ea2f90b7375c2ca862b20ba1239563b4dcff76ee`. O registo
de Git remoto observado no fecho aponta para a base anterior.
[Manifesto fixado](../../../experiments/construction/036-overlay/test-01/fixed-artifact.json) · [Verificação](../../../experiments/construction/036-overlay/closure-01/closure.json)

V-035/D01–D24 e Test aprovados. A regressão JDK21 teve 1736 testes, zero falhas,
erros ou ignorados e 33 XML. Luis confirmou as nove etapas dos dois grafos,
incluindo aprendizagem entre mortes e preservação de S–R1 no assimétrico.
[Relatório Test](ddd-03-test-report.md)

A TASK-035 e o IMP-036 ficam DONE, o bolt `complete` e a história 008
`complete` com `implemented: true`. G-EXTRA-ADR satisfeito e LOCAL-01 resolvida.
Os limites da evidência e os negativos foram preservados. As causas históricas
de D11a, R17 e da recusa original de Play continuam por estabelecer.
