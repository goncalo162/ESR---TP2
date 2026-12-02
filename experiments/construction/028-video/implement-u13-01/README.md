# IMP-023 — aplicação exclusiva U13,Implement para revisão

Autorização adicional expressa registada em ADD/decisões/bolt/TASK antes de
aplicar.[Registo](authorization-before-application.json),[snapshots](authorization-before-application/add.md)
e[aplicação](application.json). Âmbito permanece13entradas. Só U13 de
VideoPlayerTest.java mudou;produção,POM,auxiliar e todos os outros testes são
iguais à entrada desta iteração. O prefixo e sufixo do método foram comparados.

O patch aguarda o registo físico do callbackRELEASE antes de reply(1). A barreira
CountDownLatch publica também as escritas na fixture. As asserções de decode
fora doEDT,render noEDT,imagem apresentada e terminação física ficam preservadas.
A espera pelo callback e a espera de terminação partilham os2s originais de
cleanup,ancorados antes de close(),com remaining>0;sem prazo adicional ou
passagem de zero à API positiva. Nenhum outro comportamento foi alterado.

## Resultados novos separados

- [U13](affected-01/result.json):1/1,0falhas/erros/skips.
- [VideoPlayerTest](class-01/result.json):35/35,0falhas/erros/skips.
- [Novo clean verify JDK21](regression-01/result.json):1721/0/0/0,33XML,
  1686históricos+35novos. Contagem sem alteração;nenhum caso removido/adicionado.
- [JAR](regression-01/ott-streaming-1.0-SNAPSHOT.jar):755852bytes,
  SHA-256 `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`. Copiado só depois do build completo exit0.
- JDK21.0.13.1/Maven3.6.3,79fontes/POM por hash em cada execução,
  imutáveis durante os comandos. Logs,XML e artefactos têm diretórios próprios.
- [Matriz de oráculos atual](I01-I24-results.json). Não é aprovação Implement/Test.

## Histórico e limites

Negativo pertinente150/0/1/0 de U13 continua intacto emimplement-q-c-60-01,
juntamente com a janela de registo demonstrada,patch proposto original e o
clean verify anterior1721/0/0/0. O trace exato do escalonamento original não
existe. A nova sincronização observa o estado físico requerido pelo teste;
não se atribui a corrida aQ-C-60,R17 ou à recusa original.

A revisãoQ-C-60,modo integrado explícito,contratos/construtores legados,Play
com resposta,prazo20s e consultas150ms permanecem inalterados. Os6controlos de
resposta e3de cadência anteriores são evidência preservada,não uma nova execução
nesta iteração. Runs211349/174313,positivo parcial da recuperação real após
reinício,relatos de cortes,JARs/manuais/capturas/hashes anteriores preservados.
Nenhum manual humano foi repetido,nenhum manifesto/JAR histórico Test substituído.

Implement reapresentado e por aprovar. Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,
integração pendentes. Recusa original eR17 sem causa exata estabelecida.
Sem Test,fecho,commits,push,outro IMP ou gate externo adicional.
