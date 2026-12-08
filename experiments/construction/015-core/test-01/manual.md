# V-026-A — ensaio pessoal de Luis

Usa um terminal interativo no desktop Linux com X11, a partir da raiz do repositório, e deixa o contentor CORE disponível para uma sessão nova por condição. O auxiliar verifica o JAR aprovado com SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`, o `cenario2.xml`, os dois vídeos completos e o runtime gráfico JDK21 antes de iniciar cada sessão. Guarda o caminho impresso em `EVIDENCIA=`. [Protocolo A1–A6](../../../scenario-2/failures/README.md) · [Subensaio D22](../../../scenario-2/failures/d22.md)

V-026-A está tecnicamente consolidado. A1–A6 e D22 têm três resultados positivos cada e os negativos ficam arquivados. Luis fará o manual completo antes da aprovação de Test. O roteiro conserva os critérios das repetições pessoais. [Relatório de Test](../../../../memory-bank/bolts/015-core/test-walkthrough.md) · [Matriz consolidada](../test-a5-oracle-01/matrix.json)

Corre uma condição de cada vez. O comando de A1 é o seguinte. Para as restantes, troca `A1` pelo ID da condição que queres observar.

```bash
python3 -B experiments/scenario-2/failures/prepare-core.py --case A1 --kind human --operator Luis
```

O coletor envia Play e Stop e aplica a falha no instante registado. Mantém o canvas e as janelas de vídeo à vista. Quando aparecer um prompt `OPERATOR`, descreve o que observaste. Escreve `FAIL` com o motivo se a observação falhar. O orçamento é de 600 s por repetição, incluindo confirmações e cleanup.

| Caso | O que observar |
| --- | --- |
| A1 | A move-se em C1 antes do corte. Observa a interrupção e a eventual retoma pelo outro ramo com a mesma stream, sem repetir Play. O log identifica a JVM terminada e a nova sessão após o regresso do relay. |
| A2 | Observa C1 antes e depois do corte TCP seletivo. Confere a perda da sessão antiga, a receção pelo outro relay e a nova sessão depois de a regra ser retirada. |
| A3 | Confirma que C1 fica em `UNAVAILABLE`. A partir desse estado, o número de frames apresentados deve manter-se fixo até ao fim da partição. Verifica C2 em movimento e regista o que acontece depois de repor a ligação. |
| A4 | Observa a paragem de C1 e a continuidade de C2. No resultado, confere os descartes UDP, os contadores de vídeo e a sessão e sondas TCP saudáveis. Regista separadamente a observação após a reposição do UDP. |
| A5 | Seleciona o perfil aprovado `a5-single-parent`. Observa o vídeo de C1 quando o enlace R1–R2 é cortado. Confere o desvio por R3 nos dois sentidos, o tuplo e as sessões de R1↔R2 da classificação obtida, e a sequência completa de R2 correlacionada através de R3 até C1. Regista à parte o primeiro avanço de `presented`. |
| A6 | Observa o Stop de C1 e confirma que C2 continua a apresentar A. Confere os contadores de C2 e o registo de Stop. |

Em **D22**, usa `--case D22`. O perfil tem uma janela de vídeo, em C1. Confirma o vídeo antes de BOOT parar e após a reparação. Confere três provas distintas no registo. A aprendizagem de S e C1 aparece em `learning-evidence.json`. A ligação TCP direta e a retoma do vídeo com o mesmo consumidor aparecem separadamente em `analysis.json` quando demonstradas. A barreira protege o segundo relay quando a prova de aprendizagem está incompleta.

Para **A5**, usa o manifesto aprovado com o oráculo revisto. Em CORE, as
três repetições técnicas mostraram desvio IP seguido de reconexão
R1↔R2, e o relatório guarda o tuplo e os tempos de cada transição.

```bash
python3 -B experiments/scenario-2/failures/prepare-core.py --case A5 --profile a5-single-parent --kind human --operator Luis
```

No fecho, confirma que as janelas fecharam e consulta `run/cleanup.json` para os processos e portos. `close-observed.json` regista a remoção da sessão e os processos residuais. Em A1 e D22, distingue a saída 137 dos relays mortos intencionalmente das saídas normais. Se o auxiliar interromper o caso numa precondição, guarda o caminho e indica o passo que ficou por observar. Para cada condição, envia o caminho `EVIDENCIA=`, o resultado de `run/analysis.json` e as tuas observações antes de aprovar Test.
