# IMP-021 / 027-video — Revisão ADR A01–A06

Design aprovado; revisão para aceitação. [Revisão](../../../../memory-bank/bolts/027-video/adr-review.md)
confere APIs reais, sem impedimento para biblioteca nos dois caminhos. Nenhuma
integração/scheduler/player presumidos, nenhum Java/POM/teste alterado.

- [Entrada/hashes](entry-state.json).
- [APIs reais](project-api-inspection.json), [excertos numerados](source-excerpts.md).
- [Assinaturas JDK21](jdk21-public-apis.txt) e [comando](jdk21-command.json).
- [Oito originais completos](local-01/original-documents.json), [patch exato](local-01/authorized-resolution.patch), [aplicação/hashes](local-01/application.json).
- [V-ADD real após aplicar](local-01/v-add-real-after-patch.md), saída0/zero erros, sem substituição de inputs; [resolução posterior de LOCAL-01](local-01/resolution.json).
- [Conferência final](verification.json).

LOCAL-01 só foi resolvido depois da execução real. Negativos e ensaios de
Model/Design continuam intactos; duas skills .specsmd são locais ignoradas
e o template DDD já é versionado, sem force-add. Validador inalterado. A correção documental não é prova de Java.

F01–F20/V-022 não executados; sem Maven/aplicação/Implement/commits/push/outro
IMP. javap apenas inspeciona assinaturas. Cópias, contexto/tempo, reentrância
e memória estão conferidos estaticamente, não por execução de assembler ainda
inexistente. Regressão JDK21/manual aplicável antes de Test/Waheed/integração
mantidos; nenhum gate externo adicional. Remoção da demo/TASK-020/R17 causa
inicial desconhecida preservados.

Conferência Git corrige a indicação de proveniência do README histórico da
proposta: são duas skills ignoradas e um template já versionado, não três
ficheiros ignorados. O README/ensaio histórico foi preservado sem reescrita.
