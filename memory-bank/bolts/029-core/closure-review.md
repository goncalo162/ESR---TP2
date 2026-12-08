---
bolt: "029-core"
created: "2026-12-08T00:23:28Z"
status: archived-after-closure
---
# IMP-025 — pacote para revisão final de Denji

O parecer final favorável de Denji foi confirmado por Luis e a versão
revista foi integrada em `main` local. [Registo de fecho](closure-walkthrough.md)

Luis aprovou Implement, Test, V-025-B e G-CORE. A série técnica W1/W2/W3 passou 3/3. O ensaio pessoal `imp025-manual-20261208T001420120634Z` passou com o mesmo JAR, sete confirmações registadas, capturas válidas e remoção confirmada da sessão. V-025-A está aprovado no 014-core. [Relatório de Test](test-walkthrough.md) · [Fecho do 014-core](../014-core/closure-walkthrough.md)

## Versão para revisão

- Base Git `fd66e8b4a4d11ffa92ee1f0e2c88acc7fe4016dd`, branch `Denji`. O delta a rever tem SHA-256 `cbe6b28dcddb8dc20c110bbc328ec70caa9e4ccbd68a79b029ae5e5baa1f195b` e cobre os dois ficheiros Java autorizados, a recolha e os controlos de cenário e o auxiliar do ensaio pessoal. A aplicação inversa do delta foi conferida na árvore de trabalho. [Delta](../../../experiments/construction/029-core/final-review-01/review-delta.patch) · [Manifesto da versão](../../../experiments/construction/029-core/final-review-01/review-version.json)
- JAR normal de 762492 bytes com SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`. Conferiram os 254 inputs do build na árvore atual, incluindo 79 Java/POM. `clean verify` em JDK21 passou com 1740 testes e 33 XML. [JAR](../../../experiments/construction/029-core/cache-refresh-correction-01/verify/ott-streaming.jar) · [Inputs](../../../experiments/construction/029-core/cache-refresh-correction-01/build-inputs-sha256.json) · [Regressão](../../../experiments/construction/029-core/cache-refresh-correction-01/verify/maven.log)
- Foram verificados os hashes de 92 ficheiros da recolha pessoal e de 888 ficheiros de dez execuções anteriores. O registo de aprovação referencia por hash o relatório pessoal, a análise e o registo de remoção, mantendo os originais. [Aceitação e hashes](../../../experiments/construction/029-core/final-review-01/manual-acceptance.json)

## Pontos para revisão

1. Conferir a publicação conjunta dos endereços e do prazo da cache. A renovação começa um segundo antes do TTL dos hosts ativos. Um atraso ou falha da resolução conserva o prazo original. A origem continua sujeita a validação de IP e porto do upstream. Conferir o negativo no instante exato do TTL e os controlos de mesma fronteira, falha e remoção em voo. [Correção, negativo e controlos](../../../experiments/construction/029-core/cache-refresh-correction-01/README.md)
2. Conferir os pontos SR, RC1 e RC2, o alinhamento das três janelas de 60 s e a comparação de chaves, multiplicidade e bytes. Em W2 do manual, os três pontos registaram 4634 datagramas alinhados cada. Após Stop de C1, C2 apresentou mais 600 frames e RC1 ficou sem tráfego em W3. O silêncio após Stop de C2 foi verificado no intervalo previsto nos três pontos. [Série técnica](../../../experiments/construction/029-core/verify-cache-core-01/README.md) · [Análise pessoal original](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/run/analysis.json) · [Reanálise offline](../../../experiments/construction/029-core/final-review-01/manual-replay/analysis.json)
3. Conferir o relatório com as sete respostas, o cleanup das cinco JVMs e dos três capturadores e a remoção posterior da sessão. A sexta nota de Luis regista a observação visual da ausência de vídeo. A prova de limites e silêncio está na análise. [Relatório pessoal](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/run/manual-report.json) · [Cleanup](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/run/cleanup.json) · [Sessão removida](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/close-observed.json)
4. Preservar a distinção entre o descarte observado na ocorrência instrumentada em R e as faltas históricas. A lacuna canónica de 601 e as faltas anteriores W2/W3 continuam sem causa confirmada. [Diagnóstico em R](../../../experiments/construction/029-core/diagnosis-relay-jfr-01/README.md) · [Negativo canónico](../../../experiments/scenario-1/runs/imp025-technical-04/analysis.json)

## Condições para DONE

- [x] Implement e Test aprovados, com V-025-B e G-CORE aceites por Luis.
- [x] Parecer final de Denji registado para a versão identificada neste pacote.
- [x] Integração em `main` local e hashes da versão revista conferidos.
