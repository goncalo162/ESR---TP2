# V-025-B — três repetições técnicas com o JAR revisto

Luis aprovou a correção da cache UDP e o JAR normal com SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5` para repetir V-025-B. A série técnica passou **3/3** no CORE 9.2.1, com cinco JVMs por repetição, em três sessões novas de quatro nós e três épocas distintas. O 029-core fica em **Implement** para revisão do resultado. [Autorização e hashes](authorization-and-inputs.json) · [Resumo verificável](series-summary.json)

## Resultados

Cada janela durou 60 s. A tabela mostra datagramas alinhados na ordem `SR / RC1 / RC2`. O analisador comparou chaves e bytes, incluindo continuidade e multiplicidade no tronco e nos ramos ativos.

| Repetição | W1 | W2 | W3 | Frames apresentados por C2 em W3 | Resultado |
| --- | --- | --- | --- | ---: | --- |
| [01](imp025-cache-core-01/analysis.json) | 4654 / 4654 / 0 | 4885 / 4885 / 4885 | 4635 / 0 / 4635 | 601 | PASS, 0 erros |
| [02](imp025-cache-core-02/analysis.json) | 4654 / 4654 / 0 | 4858 / 4858 / 4858 | 4533 / 0 / 4533 | 588 | PASS, 0 erros |
| [03](imp025-cache-core-03/analysis.json) | 4654 / 4654 / 0 | 4697 / 4697 / 4697 | 4624 / 0 / 4624 | 600 | PASS, 0 erros |

Em W2, cada fragmento apareceu uma vez em SR e uma vez em cada ramo. Após o Stop de C1, C2 continuou a apresentar vídeo e o ramo de C1 ficou sem tráfego em W3. O maior limite superior observado para tráfego residual em RC1 após o primeiro Stop foi 11,33 ms, dentro da janela aprovada de 7 s. Após o último Stop, SR, RC1 e RC2 satisfizeram o critério de silêncio até ao fim coberto pela captura. Os contadores das capturas indicaram zero drops de kernel e interface. [Janelas, deltas e Stop](series-summary.json)

## Proveniência e preservação

Os originais do cenário e as ferramentas na árvore de trabalho conservaram os hashes. No diretório novo do volume CORE, o manifesto aponta para o JAR revisto. A cópia do coletor recebeu apenas o hash desse manifesto. O analisador, os oráculos, as janelas e os prazos conservaram os valores anteriores. A primeira consulta de arranque ao daemon ocorreu antes de a porta gRPC estar disponível. A saída foi preservada e a recolha só começou depois de o daemon responder com a lista de sessões vazia. [Delta do manifesto](runtime-manifest.diff) · [Delta da cópia do coletor](collector-pin.diff) · [Pré-verificação do daemon](preflight-before-daemon-ready/initial-core-sessions.json)

Os cinco processos OTT e os três capturadores de cada repetição terminaram. As três sessões foram removidas e o contentor previamente parado regressou a `exited`. Foram conferidos os hashes de 276 ficheiros das três repetições e, antes e depois da série, os de 612 ficheiros de sete execuções anteriores. [Fecho 01](session-01/close-observed.json) · [Fecho 02](session-02/close-observed.json) · [Fecho 03](session-03/close-observed.json) · [Preservação](pre-series-evidence-preservation.json)

A correção cobre o descarte observado na ocorrência instrumentada em R. A sequência 601 de cada nova época chegou completa a SR e RC1 em W1. A lacuna canónica de 601 e as faltas anteriores de W2/W3 continuam sem causa confirmada. O negativo canónico mantém o resultado original. [Diagnóstico em R](../diagnosis-relay-jfr-01/README.md) · [Negativo canónico](../../../scenario-1/runs/imp025-technical-04/analysis.json)

O resultado técnico é reapresentado em Implement. G-CORE e Test continuam pendentes da confirmação aplicável. Luis fará o manual antes de aprovar Test. O fecho exige revisão de Denji e integração. [Roteiro do manual](../../../scenario-1/manual-instructions.md)
