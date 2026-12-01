# IMP-022 — Implement para revisão

Plan/Q-C-55 A/Q-C-56 aprovados. [Walkthrough](../../../../memory-bank/bolts/013-video/implementation-walkthrough.md).
Só StreamingClient.java, VideoPlayer.java e VideoPlayerTest.java. Portas
explícitas; UNWIRED recusado. Sem App/UDP/assembler/tick integrado.

- [Entrada/hash/autorizações](entry-state.json).
- [Fixtures independentes](fixture-provenance.json), copiadas de vetores Pillow
  anteriormente aprovados, sem alterar testes históricos.
- [Foco inicial negativo23/1](focused-01/result.json), [foco30/30](focused-02/result.json)
  e [foco31/31](focused-03/result.json), com fontes/logs/XML próprios.
- [Primeira regressão verde1682/0/0/0](regression-01/result.json) preservada.
- [Negativo de fecho da vista](negative-view-close-01/diagnosis.json):
  um teste determinístico prova falta da confirmação de disposal no predicado.
- [Regressão final JDK21](regression-02/result.json):1683/0/0/0,29XML;
  [ambiente](regression-02/environment.txt), [inputs](regression-02/inputs.json),
  [log](regression-02/maven.log). Repetida por falha concreta/correção nova.
- [U01–U20 atuais](U01-U20-results.json), nomes e XML reais. U01–U19:31 testes;
  U20/G-GUI/manual pessoal NÃO EXECUTADOS. Headless/EDT não provam janela.
- [Reposição de metadados Maven](tracked-build-restoration.json).

O negativo inicial U10 é do oráculo novo:37 esperado indevidamente,0 na fixture
independente e no resultado. Corrigido para0 exato, sem relaxar tolerância ou
testes históricos. O segundo negativo é de produção dentro do âmbito, corrigido
com confirmação da vista para cleanup físico; fontes anteriores mantidas.

JAR final incidental de Implement:
`303960e6b3ae77ebd08031efd195d443887f9bd5e9ce33deb129d6b0bbfb8d50`.
Não é release/aceitação Test. R17 inicial continua sem causa estabelecida;
regressão verde não a demonstra. IMP-021/originais/negativos/remoções da demo
preservados. Nenhum teste histórico, asserção ou prazo apagado/enfraquecido.

Implement não aprovado; Test/fecho não iniciados. Sem commits/push/outro IMP.
G-GUI/manual gráfico pessoal antes de aprovar Test; Fillmore/integração para DONE.
