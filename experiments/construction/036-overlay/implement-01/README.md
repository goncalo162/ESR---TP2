# IMP-036 / Implement-01

Implement pendente, sem Test/manual/fecho/commits/push. Entrada e formalização
antes de Java em entry-state.json e pre-Java-formalization.json.

- negative-01:2 testes/2 falhas antes das correções; preservado.
- focused-01:os mesmos2 testes passam.
- pertinent-01:114 testes/3 erros de preparação dos rigs/vetores; preservado e explicado no walkthrough.
- pertinent-02:168 testes/0 falhas (6classes); pertinent-03:117/0 (3classes + novos controlos).
- regression-01:clean verify JDK21,1736/1/0/0,33XML; único D11a App fora do âmbito, sem JAR produzido.
- q-c-65-proposal:diagnóstico, fonte original, patch exclusivo e apply--check; **não aplicado**.
- oracle-map.md:prova de implementação parcial por cenário; não consolidação Test.
- process-runs:copias novas das4 execuções das composições JVM/TCP/UDP, com fixtures pequenas identificadas; originais mantidos na pasta028.
- final-checks.json:hashes/âmbito/HEAD/validador/históricos. V-ADD final0erros; git diff--check0.

Os snapshots surefire-reports das execuções **incrementais** arquivam a pasta
verbatim, incluindo XML legados que o Maven não limpa. Só as classes enumeradas
nos result.json e os totais do respetivo maven.log contam para essa execução.
regression-01 foi clean:todos os33XML são desta execução; é a prova final atual.

Não há novo artefacto aprovado; conservar o JAR990156…e6e3d0 histórico e os seus
manifestos. Q-C-65 precisa de autorização antes da alteração do nono caminho.
R17/recusa original sem causa exata estabelecida; diagnóstico da falha atual de
D11a não estabelece a causa das falhas antigas. Gates finais mantidos.
