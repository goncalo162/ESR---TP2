# IMP-023 — I23/G-GUI humano aprovado; Test global pendente

Registo documental em 2026-12-02T22:36:05Z. A aprovação do utilizador é separada do relatório
original de Luis, executado entre 2026-12-02T22:23:18.500575+00:00 e 2026-12-02T22:28:04.997583+00:00.
[Original](../../test-manual-runs/20261202T222318Z-c1901cef/report.json),
SHA-256 `2684016ca8f0ea7a1c006eb222bb8d814ee48bcc94cf852fa1deef6ad53b2f79`.
[Registo de aprovação e dados](acceptance.json).
`wrapper_exit=0`, `technical_complete=true`, `manual_human_complete=true`,
`G_GUI_human_evidence_complete=true`; nove confirmações humanas verdadeiras.
O campo original `Test_approval=pending` permanece intacto e continua correto.

## Nove etapas observadas e aprovadas

1. **Confirmada — 2026-12-02T22:23:21.861003+00:00.** JDK21, JAR/fontes e quatro binários completos: hashes, 500/5965/8880/7342 frames e EOF no scan independente.
2. **Confirmada — 2026-12-02T22:23:37.100963+00:00.** Seis JVMs reais, TCP v2/UDP localhost; C1 gráfico com catálogo A/B/C/D e C2 headless.
3. **Confirmada — 2026-12-02T22:24:17.809458+00:00.** A/B/C/D em PLAYING, autoridade válida e C1 gráfico; quatro declarações verbatim abaixo, sem inventar descrição de cenas.
4. **Confirmada — 2026-12-02T22:24:35.438290+00:00.** 41 amostras, 6 s, anúncios 28/29/30 e duas retiradas na mesma Session/época; frames401→459 e Play5→5.
5. **Confirmada — 2026-12-02T22:26:49.890392+00:00.** Stop e Play pelos botões reais; retirada observável e reprodução posterior confirmadas.
6. **Confirmada — 2026-12-02T22:27:05.281748+00:00.** SIGKILL/reinício real de S1; A recupera, mesmo consumidor e Play6→6, época nova; D/S2 continua.
7. **Confirmada — 2026-12-02T22:27:34.206738+00:00.** A partilhada com dois tokens distintos na mesma época; Stop C1 preserva C2.
8. **Confirmada — 2026-12-02T22:27:46.529349+00:00.** B/S1 e C/S2 em simultâneo; Stop C2 preserva B, frames1640→1645.
9. **Confirmada — 2026-12-02T22:28:04.986106+00:00.** X/quit: seis JVMs finais exit0, readers terminados, 11 portas reutilizáveis; S1 original exit-9 esperado.

As quatro respostas ao pedido de descrição foram, em cada alias A/B/C/D,
«o video esta a ser reproduzido corretamente». Preservam-se literalmente;
não se acrescentam nomes de cenas ou descrições visuais ausentes do original.
A aprovação explícita do utilizador qualifica I23/G-GUI. O scan de todos os
ficheiros não equivale a reprodução integral nem a nova passagem integral
através de VideoSource. Não se converte o positivo parcial de recuperação
antigo em aprovação global e não se reescrevem os negativos.

## Continuidade observada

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

## Reconciliação pendente

[Inventário concreto e manual em falta](local-01-reconciliation.md) e
[fontes/hashes da inspeção](local-01-reconciliation.json).
Não se executaram aplicações, Maven, Java ou nova repetição humana para
produzir este registo; apenas leitura de evidência e atualização documental.
