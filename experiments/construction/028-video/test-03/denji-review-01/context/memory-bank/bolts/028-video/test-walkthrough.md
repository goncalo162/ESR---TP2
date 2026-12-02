---
stage: test
bolt: "028-video"
status: in-progress
created: "2026-12-02T22:15:31Z"
---
# IMP-023 — I23/G-GUI aprovado; Test pendente de TASK-020/LOCAL-01

## Summary

Implement aprovado, incluindo Q-C-60/U13; apenas Test autorizado.
[Manifesto novo](../../../experiments/construction/028-video/test-03/fixed-artifact.json):
JAR de 755852 bytes, SHA-256
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`, 79 fontes/POM.
[Clean verify aprovado arquivado](../../../experiments/construction/028-video/test-03/accepted-build-reference/result.json):
1721/0/0/0, 33 XML, reconferido sem rebuild. Test01/Test02, JARs/manuais/negativos e
positivo parcial da recuperação anterior preservados, sem alterar conclusões.

## Test Files

- [x] [V-024/I01–I24](../../../experiments/construction/028-video/test-03/V-024-I01-I24.md), 23 famílias com evidência automatizada; I23/G-GUI humano aprovado separadamente, Test global pendente.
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
- [x] Nove etapas humanas de Luis aprovadas, quatro respostas visuais registadas,
  continuidade com autoridade válida, botões GUI e fecho pelo X. Relatório original preservado.
- [ ] Aprovação global de Test após reconciliação de TASK-020/LOCAL-01; I23 já aprovado.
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
[Roteiro e nove etapas cumpridas](manual-grafico.md). Test global, TASK-020/LOCAL-01, Waheed,
integração pendentes; recusa original e R17 sem causa exata estabelecida.
Sem fecho, commits, push, outro IMP/gate novo.
status=in-progress, current_stage=test, stages_completed=[plan, implement], completed=null.

## I23/G-GUI aprovado pelo utilizador — 2026-12-02T22:36:05Z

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

[Registo das nove etapas](../../../experiments/construction/028-video/test-03/human-acceptance-01/README.md) e
[reconciliação concreta](../../../experiments/construction/028-video/test-03/human-acceptance-01/local-01-reconciliation.md).
