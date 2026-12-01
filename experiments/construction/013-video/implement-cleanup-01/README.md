# IMP-022 — correção Q-C-56/U12/U17, Implement pendente

[Entrada protegida](entry-state.json), [causa e correção](diagnosis-and-fix.json),
[patch de produção](production-change.patch), [walkthrough atualizado](../../../../memory-bank/bolts/013-video/implementation-walkthrough.md).

- [Negativo antes da correção](negative-01/result.json):3 testes,2 falhas.
  IOException de leitura seguida de RuntimeException/Error em dispose mantinha
  WAITING, sem falhas consultáveis e com próxima oferta/decode permitidos.
  Controlo com cleanup bem-sucedido passou no mesmo ensaio. Logs/XML/fontes
  anteriores estão preservados, sem alterar a expectativa.
- [Foco após correção](focused-01/result.json):34/34, sem falhas/erros/skips.
  Ambos os negativos agora entram FAILED, preservam a causa IOException na
  primária e expõem a exceção original em secondaryFailure/supressão. Nova
  oferta/decode recusados; dispose uma vez. Controlo positivo permanece recuperável.
- [Regressão JDK21 atual](regression-01/result.json): clean verify1686/0/0/0,
  29XML; [inputs](regression-01/inputs.json), [ambiente](regression-01/environment.txt)
  e [log](regression-01/maven.log). São1652 históricos+34 atuais; aumento+3
  sobre o checkpoint anterior1683. Os31 corpos de testes anteriores são idênticos.
- [U01–U20 atuais](U01-U20-results.json):34 oráculos automáticos U01–U19;
  U20/G-GUI/manual pessoal gráfico e V-023 consolidado continuam pendentes.
- [Metadados Maven gerados/originais preservados](tracked-build-restoration.json).

Só StreamingClient.java e VideoPlayerTest.java alterados nesta revisão.
VideoPlayer.java, configuração, protocolo, quotas, portas e dependências mantidos.
Um canal limitado por decode distingue falha de cleanup de erro checked
recuperável, sem substituir a primária por RuntimeException/Error. Sem novas
threads/filas ou inferência a partir de supressões alheias ao cleanup atual.

Originais/negativos/resultados anteriores preservados; nenhuma remoção de teste,
asserção ou prazo. JAR guardado é artefacto incidental de Implement, não release
Test. Sem aprovação Implement, avanço a Test, fecho, commits, push ou outro IMP.
App/UDP/assembler/tick continua reservado a IMP-023. G-GUI exige janela real e
manual humano antes da aprovação Test; Fillmore/integração pendentes para DONE.
R17 histórico continua sem causa estabelecida; regressão verde não a demonstra.
