---
stage: test
bolt: "028-video"
status: in-progress
created: "2026-12-02T22:15:31Z"
---
# IMP-023 — Test03 fixado; I23/G-GUI humano pendente

## Summary

Implement aprovado, incluindo Q-C-60/U13; apenas Test autorizado.
[Manifesto novo](../../../experiments/construction/028-video/test-03/fixed-artifact.json):
JAR de 755852 bytes, SHA-256
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`, 79 fontes/POM.
[Clean verify aprovado arquivado](../../../experiments/construction/028-video/test-03/accepted-build-reference/result.json):
1721/0/0/0, 33 XML, reconferido sem rebuild. Test01/Test02, JARs/manuais/negativos e
positivo parcial da recuperação anterior preservados, sem alterar conclusões.

## Test Files

- [x] [V-024/I01–I24](../../../experiments/construction/028-video/test-03/V-024-I01-I24.md), 23 famílias com evidência automatizada, I23 humano pendente.
- [x] [Roteiro Test03](manual-grafico.md):9 etapas, 4 descrições, TTY, GUI real, continuidade durante anúncios, Play/Stop, recuperação, partilha/isolamento e fecho.
- [x] [Ensaio automático novo](../../../experiments/construction/028-video/test-03/automated-consolidation.json):quatro binários completos, scan independente 500/5965/8880/7342 frames e EOF; playback de amostras, TCP/UDP reais.
- [x] [Auxiliar](../../../experiments/construction/028-video/test-03/helper-response-result.json):7 controlos de resposta/elegibilidade, 3 de cadência, 2 de guardas de continuidade verdes. Um Play, resposta exata, false preservado, uma data-limite de 20 s, consultas a cada 150 ms.
- [x] [LOCAL-01](../../../experiments/construction/028-video/test-03/local-01-reconciliation.json):OPEN, sem confirmar manual aplicável/Denji em falta.

## Acceptance Criteria Validation

- [x] Artefacto/fontes fixados; anteriores não sobrescritos. Nenhum Java/POM/teste
  aprovado foi alterado nesta preparação.
- [x] Quatro UUID/contents, seleção, Stop, partilha/isolamento na App real.
- [x] Continuidade A em41 amostras, 4 gerações de anúncios, mesmo token/época/grant,
  authorityValid=true e PLAYING, frames 32→92. Zero retiradas nessa janela; não é
  nova prova real de withdraw. I07 determinístico cobre essa fronteira separada.
- [x] Espera de elegibilidade anterior ao único Play é explícita, dentro de 20 s;
  recusa não é ativação falhada. Causa atómica original não inferida.
- [x] Recuperação real após matar/reiniciarS1, sem novo Play, mesma intenção/consumidor;
  D/S2 continua. Época muda; não alegar mesmo grant nesse ensaio.
- [x] S1 inicial termina por falha injetada esperada(-9), log preservado;
  seis JVMs finais exit 0/readers terminados e11 portas reutilizáveis.
- [ ] Nove etapas humanas, 4 descrições visuais, observação sem cortes com autoridade
  válida, botões GUI e fecho pelo X. Headless/CLI não satisfazem I23/G-GUI.
- [ ] Test aprovado após repetição humana e pendências aplicáveis.
- [ ] TASK-020/LOCAL-01:manual aplicável da parte C/revisão Denji com evidência real.
- [ ] Revisão final Waheed e integração da versão antes de DONE.

## Issues Found

Nenhum negativo novo no ensaio automático Test03. Os negativos 211349/174313,
U13 150/0/1/0, os cortes observados no JAR anterior, os diagnósticos e o positivo
parcial de recuperação continuam intactos. Não se apresenta esse positivo como
aprovação global.7 controlos asseguram resposta ao Play; falta de elegibilidade
antes do pedido tem categoria própria e não envia Play. A corrida entre observar
rota e Play permanece possível: um false subsequente é preservado, não repetido.

## Notes

Não se alega playback integral dos 22687 frames, leitura/descodificação completa
por VideoSource neste ensaio, perceção humana no automático ou execução no CORE.
Fixtures JUnit, ficheiros completos, amostras da App e prova humana são distintos.
[Comando e nove etapas](manual-grafico.md). Test/I23/G-GUI, TASK-020/LOCAL-01, Waheed,
integração pendentes; recusa original e R17 sem causa exata estabelecida.
Sem fecho, commits, push, outro IMP/gate novo.
status=in-progress, current_stage=test, stages_completed=[plan, implement], completed=null.
