---
stage: test
bolt: "029-core"
status: approved
created: "2026-12-08T00:11:45Z"
updated: "2026-12-08T00:23:28Z"
---
# IMP-025 — Test do 029-core

Luis aprovou **Test, V-025-B e G-CORE** após o ensaio pessoal `imp025-manual-20261208T001420120634Z`. As três repetições técnicas CORE passaram W1/W2/W3 com o mesmo JAR normal, de SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`. A regressão correspondente em JDK21 registou 1740 testes sem falhas, erros ou ignorados. [Aprovação posterior](../../../experiments/construction/029-core/final-review-01/manual-acceptance.json) · [Série técnica](../../../experiments/construction/029-core/verify-cache-core-01/README.md) · [JAR e regressão](../../../experiments/construction/029-core/cache-refresh-correction-01/README.md)

| Critério | Série técnica | Ensaio pessoal de Luis |
| --- | --- | --- |
| V-025-B — cópia única no tronco e igualdade nos ramos | 3/3 PASS, com chaves e bytes verificados em SR, RC1 e RC2 e zero drops de captura. | Luis viu só C1 em W1 e ambos com a mesma stream em W2. A análise deu PASS, com 4634 datagramas alinhados em cada um dos três pontos em W2, bytes iguais e zero cópias extra. |
| V-025-B — continuidade e poda | C2 continuou em W3, RC1 ficou sem tráfego e o silêncio após o último Stop foi medido nos três pontos. | Luis viu C1 parar e C2 continuar. Os contadores confirmaram 600 frames apresentados por C2 em W3 e a captura mostrou RC1 a zero. Após o último Stop, Luis viu os dois clientes sem vídeo. O limite superior observado no tronco foi 18,38 ms, dentro dos 7 s aprovados, e os três pontos cumpriram o silêncio. |
| G-CORE e cleanup | As três sessões técnicas foram encerradas. Os 13 hashes e a remoção da sessão de preparação foram verificados. | Luis observou o canvas e o fecho de C1 e C2. Os cinco processos registaram `java_exit=0` e `wrapper_exit=0`, com portas livres. As três capturas terminaram. O registo posterior confirma a remoção da sessão CORE 1 e zero processos residuais. |

O relatório pessoal conserva as sete respostas originais. Na sexta, Luis voltou a registar a ausência de vídeo nos clientes. A igualdade por chave, os drops e o silêncio são demonstrados pela análise de captura, reproduzida offline com resultados idênticos byte a byte. O relatório do coletor conserva o estado anterior à aprovação e à remoção externa. Os dois acontecimentos ficaram registados separadamente. [Relatório pessoal original](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/run/manual-report.json) · [Análise original](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/run/analysis.json) · [Fecho dos processos](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/run/cleanup.json) · [Remoção posterior](../../../experiments/construction/029-core/test-manual-runs/imp025-manual-20261208T001420120634Z/close-observed.json)

O resultado anterior reprovado permanece arquivado. Foram reconferidos os hashes de 888 ficheiros de dez execuções anteriores. A correção da cache cobre o descarte observado na ocorrência instrumentada em R. A lacuna canónica de 601 e as faltas anteriores W2/W3 continuam sem causa confirmada. [Negativo canónico](../../../experiments/scenario-1/runs/imp025-technical-04/analysis.json) · [Diagnóstico em R](../../../experiments/construction/029-core/diagnosis-relay-jfr-01/README.md) · [Auditoria de preservação](../../../experiments/construction/029-core/test-01/preservation.json)

O fecho foi registado após a confirmação do parecer final de Denji e a integração da versão revista em `main` local. [Pacote revisto](closure-review.md) · [Fecho](closure-walkthrough.md)
