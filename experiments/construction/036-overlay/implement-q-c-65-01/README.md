# IMP-036 — Implement/Q-C-65

Patch exclusivo autorizado e registado antes da alteração. Produção/outros testes,
asserções/prazos e negativos preservados. Implement reapresentado, não aprovado.

| Verificação JDK21 | Testes/falhas/erros/ignorados | Evidência |
| --- | --- | --- |
| D11a |1/0/0/0| [focused-d11a-01](focused-d11a-01/result.json) |
| OttApplicationTest |54/0/0/0| [class-01](class-01/result.json) |
| clean verify |1736/0/0/0| [regression-01](regression-01/result.json),33XML |

JAR SHA-256: `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81` (760988bytes).
[Artefacto](regression-01/artifacts/ott-streaming-1.0-SNAPSHOT.jar),[79hashes fonte/POM](source-POM-sha256.json),
[fontes arquivados](regression-01/inputs),[JDK21](java-version.log).

[Registo antes de Java](pre-apply-registration.json),[patch exato](applied-patch.json),
[mesmos casos de teste](test-preservation.json). Os snapshots CLI incrementais
podem incluir diretórios de execução já existentes em target, mantidos como
contexto; só o XML/log do respetivo comando conta para os totais. clean verify
limpou target:todos os33XML finais são novos. As JVMs TCP/UDP da composição usam
fixtures JPEG pequenas, não os quatro conteúdos completos nem manual/G-GUI/CORE.
[Logs de composição e hashes](process-run-manifest.json), originais mantidos.

O [negativo anterior](../implement-01/regression-01/result.json) não foi alterado.
Este diagnóstico não estabelece causas das falhas históricas D11a/R17 ou da
recusa Play. V-035 consolidado, manual humano antes de aprovar Test, revisão
final/integração pendentes. Sem Test/manual/fecho/commits/push/outroIMP nesta run.
