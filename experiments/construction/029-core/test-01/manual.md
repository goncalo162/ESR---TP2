# V-025-B — ensaio pessoal de Luis no CORE

Executa a partir de um terminal gráfico X11 no desktop Linux e da raiz do repositório. Reserva cerca de 6 a 10 minutos e espaço para manter a evidência. O coletor tem um orçamento global de 600 s que inclui as respostas. O cenário usa o CORE 9.2.1, o JDK21 gráfico já no volume, cinco JVMs em quatro nós e os media A/B aprovados. O ensaio usa o mesmo JAR normal das três repetições técnicas, com SHA-256 `e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5`. [Série técnica e versão](../verify-cache-core-01/README.md)

```bash
python3 -B experiments/construction/029-core/test-manual-tools/run-core.py --operator Luis
```

O auxiliar prepara um diretório novo, confere os hashes, abre a sessão e o canvas, e imprime a localização dos ficheiros de trabalho. Mantém o canvas e as duas janelas visíveis e deixa o coletor controlar Play e Stop nos pontos do guião. O auxiliar usa os mesmos oráculos, janelas e prazos da série técnica. [Protocolo de medição](../../../scenario-1/measurement-plan.md)

## Sete observações

Responde a cada prompt `OPERATOR` com uma linha a descrever o que observaste. Se a observação falhar, escreve `FAIL` seguido da razão. Os nomes abaixo aparecem na ordem do coletor.

| Etapa | O que confirmar |
| --- | --- |
| `1-preflight-version-canvas` | Confirma no terminal o SHA-256 acima e no canvas `Servidor`, `Router1`, `Cliente1` e `Cliente2`. BOOT e S partilham o nó Servidor. Esta etapa é antes de as JVMs arrancarem. |
| `2-C1-alone` | Em W1, só C1 apresentou A em movimento. Usa essa primeira janela em reprodução para identificar C1 e distinguir as duas janelas. |
| `3-same-stream-two-clients` | Em W2, ambas as janelas apresentaram o mesmo conteúdo A. Na etapa 6, confirma com as capturas que houve um exemplar por chave no tronco e um por ramo, com bytes iguais. |
| `4-partial-stop-C2-continues` | Observa a paragem de C1 assim que confirmas a etapa 3. C2 continua a apresentar A durante W3. Na etapa 6, confirma RC1 sem tráfego alinhado em W3 e a igualdade entre SR e RC2. |
| `5-last-stop-quiet` | Após o Stop de C2, confirma que o vídeo no último cliente parou. O coletor espera 7 s para a meta de poda e mais 10 s de observação. Confere o silêncio nos três pontos na etapa 6. |
| `6-capture-analysis-and-limits` | Confere `PASS` no `analysis.json` e os valores em `windows` e `stops`. W1 tem SR=RC1, RC2=0. W2 tem SR=RC1=RC2 com bytes iguais e sem cópias extra. W3 tem SR=RC2, RC1=0. Confirma `late_packets=0` e o silêncio de SR/RC1/RC2 até ao fim coberto pela captura. Confere em `manifest.json` os drops de kernel e interface a zero. |
| `7-own-process-cleanup-and-remove-session` | Após `quit`, confirma que fecharam as duas janelas de vídeo. Em `cleanup.json`, confere `java_exit=0`, `wrapper_exit=0` e `pid_gone=true` em BOOT, S, R, C1 e C2, e `application_ports_free` verdadeiro. As capturas já terminaram. Depois de responderes, o auxiliar remove a sessão própria e arquiva a verificação. |

Nas etapas 6 e 7, abre os JSON num segundo terminal, usando o diretório de trabalho que o auxiliar imprimiu. Podes usar `python3 -m json.tool` para os ler. Se houver recusa de Play ou falha nos critérios, guarda o resultado dessa tentativa.

## Evidência a indicar depois do ensaio

No fim, o auxiliar imprime `EVIDENCIA=` com um diretório novo em `experiments/construction/029-core/test-manual-runs/`. Indica o caminho de `run/manual-report.json` e a tua observação do fecho. `close-observed.json` guarda a lista de sessões após a remoção e possíveis processos residuais. O `run/cleanup.json` regista o cleanup executado pelo coletor antes da remoção externa da sessão. O auxiliar confere `run/checksums.sha256` quando o relatório é completo.

G-CORE e Test aguardam as confirmações aplicáveis. A revisão de Denji e a integração continuam necessárias para o fecho.
