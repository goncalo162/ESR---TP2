# IMP-021 — aceitação de Test e preparação de fecho

O utilizador aprovou Test/V-022 e indicou o relatório pessoal de Luis.
[Aceitação registada](acceptance.json), [entrada e hashes](entry-state.json),
[preparação para revisão](../../../../memory-bank/bolts/027-video/closure-review.md).
Não se declara o bolt fechado: Waheed e integração continuam pendentes.

Manual original: [20261201T122137Z-7f66fd5f](../test-manual-runs/20261201T122137Z-7f66fd5f/report.json),
operador Luis, kind=human, exit0, technical_complete/manual_human_complete=true.
SHA-256: `d1c14fd527a070f5e23cddcf741fe9ad25582e4fdd4a2c3dfd46ce66397a7103`.

1. JDK21, fontes e JAR fixados — positivo e `sim`.
2. Reordenação e bytes imutáveis — positivo e `sim`.
3. Expiração sem novos datagramas/accept — positivo e `sim`.
4. Ordenação e prazo próprio de READY — positivo e `sim`.
5. Overflow e manutenção antes da expulsão — positivo e `sim`.
6. Contexto antigo inerte e nova época confiada — positivo e `sim`.
7. 512/MAX, recusa, reentrância e fecho — positivo e `sim`.

Conferidos os hashes dos seis logs e roteiros, marcadores de sucesso, exit0,
origem da classe no JAR, manifesto fixado, ferramentas e73 fontes/POM. Nenhum
build ou teste foi repetido nesta atualização documental.

Os campos `pending` dos reports de test-01 e da run humana são históricos,
anteriores à aprovação. Conservam-se os bytes originais; a decisão posterior
está em acceptance.json. O relatório documental Test e o roteiro anteriores à
aceitação estão copiados integralmente em [original-documents](original-documents/ddd-03-test-report.md).
Todos os285 ficheiros de evidência anteriores foram congelados por hash na
entrada; a [verificação final](verification.json) compara-os sem os reescrever.

JAR fixado: `76c61122deef69387e4fcd111d33957ed1139146d0212a7295b48afd71620b96`.
V-022/F01–F20 aceites,40/40 testes; regressão JDK21 preservada1652/0/0/0.
Sem integração App/player/scheduler alegada. R17 inicial continua sem causa
estabelecida; regressão ou métricas controladas não a demonstram. Negativos,
históricos, LOCAL-01 e remoções da demo preservados. Sem fecho/commits/push/outro IMP.
