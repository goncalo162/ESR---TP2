# IMP-022 — Test técnico e repetição gráfica preparada

Implement aprovado; Test em curso. [Relatório](../../../../memory-bank/bolts/013-video/test-walkthrough.md)
e [manual gráfico](../../../../memory-bank/bolts/013-video/manual-grafico.md).

- [Entrada e hashes protegidos](entry-state.json), [JAR/fontes/media fixados](fixed-artifact.json),
  [SHA-256 do JAR](SHA256SUMS). Mesmos74 inputs e JAR da regressão aceite1686;
  sem rebuild/repetição de Maven ou alterações Java/POM nesta etapa.
- [V-023 consolidado no estado atual](V-023-consolidated.json), [U01–U20](U01-U20-matrix.md):
  U01–U19/34 oráculos PASS; U20/G-GUI/manual pessoal pendentes.
- [Ensaio automático do roteiro](../test-manual-runs/20261201T144536Z-4f2172cc/report.json):
  sete etapas técnicas, amostras A/B/C/D, quatro fontes abertas/fechadas,
  quatro admissões/retiradas controladas, worker/feeder terminados e exit0.
  Não houve janela nem observação humana, e G-GUI permanece false.
- [Recusa headless e human sem terminal](headless-control.json), logs e runs
  negativos novos separados. Nenhuma falha foi convertida em sucesso gráfico.

O roteiro é uma fixture de controlo local e de oferta de frames completos.
Usa VideoPlayer/StreamingClient/VideoSource reais do JAR; usa o assembler
somente como builder público de valores Frame de fixture, sem ingress/tick.
Não inicia App, overlay, routing, servidor ou UDP; não prova streaming integrado.
UNWIRED real permanece recusa. Há uma janela real apenas no modo human, com
seleção/Play/Stop/X pessoais e descrição do conteúdo dos quatro vídeos.

Todos os hashes dos quatro binários completos foram conferidos agora; a amostra
não é leitura integral de22687frames nem novo EOF de todos os ficheiros. Os
originais/negativos e a limitação de R17 permanecem preservados.

Test não aprovado; Fillmore e integração para DONE. Sem fecho/commits/push/outro IMP.
