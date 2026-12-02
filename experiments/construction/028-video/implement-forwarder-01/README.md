# IMP-023 — aplicação exclusiva de StreamForwarderTest

Implement pendente. Autorização expressa do utilizador para aplicar somente
[resolution.patch](../implement-budget-01/forwarder-proposal/resolution.patch).
Décimo caminho registado no ADD/índices em [scope-before-application.json](scope-before-application.json)
antes da aplicação; conteúdos desse registo preservados em scope-records.
Apenas StreamForwarderTest.java muda nesta correção: a espera observa também
metrics.sent antes da asserção. Produção,outros testes,asserções,50×10ms e
timeout15s intactos, conferidos contra entry-state.json e original-inputs.
Nenhum teste removido; contagem mantém1716.

## Resultados novos separados

- [Teste afetado](affected-01/result.json):1/1,sem falhas/erros/skips.
- [Classe completa](class-01/result.json):6/6,sem falhas/erros/skips.
- [Clean verify JDK21](regression-01/result.json):1716/0/0/0,33XML,
  1686 históricos+30 novos; fontes/POM79 identificados por hash.
- [JAR](regression-01/ott-streaming-1.0-SNAPSHOT.jar):753780bytes,
  SHA-256 `cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f`. Copiado exclusivamente depois do clean verify com exit0.
- [Matriz atual I01–I24](I01-I24-matrix.md) e [oráculos/XML](I01-I24-results.json).

JDK21.0.13.1/Maven3.6.3; versões e comando exato em cada diretório de execução.
run-verification.py conserva o runner usado; cada diretório é exclusivo e a
criação falha se existir. Relatórios anteriores nunca são sobrescritos.
O JAR identifica estas fontes e este build; não é aprovação de Implement/Test.
Os metadados target versionados gerados foram preservados e repostos no HEAD,
sem alterar fontes ou o JAR arquivado.

## Preservação e limites

Negativo6/5/0/0 de I24,regressão1716/1/0/0,diagnóstico controlado da janela,
regressões1708/3/0/0 e anteriores e fontes originais permanecem preservados.
A janela senderCount=1/sent=0 antes do retorno do callback foi demonstrada;
o trace do interleaving original continua indisponível. O patch alinha a
espera com a métrica, sem adiantar o incremento de produção nem enfraquecer
asserções. Não foi feita repetição da suite sem a correção autorizada.

I24 conserva a correção de zero: consulta sem espera,prova física,nenhum zero
passado ao presenter positivo,nenhum reinício do prazo; App sinaliza os restantes
recursos após falha/timeout e conserva a falha primária. Os26 testes de
ClientRuntimeTest e os oráculos históricos passaram na nova regressão.

I23/G-GUI humano pela integração TCP/UDP real com os quatro conteúdos completos,
TASK-020/LOCAL-01,revisão final Waheed e integração continuam pendentes.
Fixtures pequenas de integração não satisfazem esse manual nem uma execução CORE.
R17 histórico continua sem causa conhecida. Sem avanço a Test,fecho,commits,push
ou outro IMP; nenhum gate externo adicional.
