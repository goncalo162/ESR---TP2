# A5 em CORE real — perfil isolado

Luis aceitou A1, A2, A3, A4, A6 e D22 como 3/3 e aprovou este perfil de A5. Foram executados três cortes R1–R2 em sessões novas com o XML original, OSPF, o JAR aprovado e o oráculo original. Os três veredictos ficaram `FAIL`. V-026-A continua pendente. [Perfil aprovado](../test-completion-01/a5-profile-proposal.md) · [Matriz atual](matrix.json)

## Resultados por repetição

Tempos em milissegundos após a conclusão do corte. A coluna de vídeo do oráculo é o primeiro avanço amostrado de `presented` com a identidade esperada. A coluna de frame conta só uma sequência nova, da mesma época e recebida de R2 depois de observadas as rotas revistas nos dois sentidos.

| Repetição | Primeiro avanço de `presented` | Duas rotas revistas observadas | Primeiro frame novo de R2 | Primeira amostra diferente do TCP original R1↔R2 | Veredicto |
| --- | ---: | ---: | ---: | ---: | --- |
| [A5-r01](A5-r01/run/analysis.json) | 10,43 | 1 012,64 | 1 013,97 | 4 072,55 | FAIL |
| [A5-r02](A5-r02/run/analysis.json) | 5,80 | 1 012,60 | 1 064,96 | 4 090,37 | FAIL |
| [A5-r03](A5-r03/run/analysis.json) | 4,57 | 1 040,44 | 1 108,65 | 4 088,29 | FAIL |

- **IP e vídeo.** A rota R1→R2 mudou para R1/`eth2` via `10.0.3.2`. A rota R2→R1 mudou para R2/`eth0` via `10.0.1.1`. C1 recebeu frames completos apenas de R2. A sequência `733` foi a primeira sequência nova confirmada depois dos dois desvios observados nas três repetições, com a época original de cada execução. O contador de apresentação avançou novamente depois dessa sequência.
- **TCP C1↔R2.** Os dois observadores preservaram os `connectionId` e o mesmo tuplo TCP nas 30 amostras da falha e nas 30 do restauro, em cada repetição. Os logs mantêm a prova de ambas as direções.
- **TCP R1↔R2.** Os dois lados registaram `NeighborDown` da sessão original com `reason=TRANSPORT`. As quatro primeiras amostras da falha ainda mostravam os tuplos e as sessões originais. A partir da quinta houve mudança. Os sockets originais tinham origem R1 `10.0.2.2` e destino R2 `10.0.4.1:5200`. Os sockets de substituição tiveram origem `10.0.3.1` e outro porto efémero, com novos `connectionId`. A terceira repetição registou uma amostra sem sessão nem socket antes da substituição. O endereço original de R1 pertence à interface do enlace cortado. As consultas que provaram o desvio IP usaram os endereços anunciados `10.0.0.1` e `10.0.4.1`. A prova do desvio desses endereços é distinta da continuidade do tuplo efetivamente estabelecido.
- **Oráculo.** Nas três repetições, o primeiro avanço de `presented` que o oráculo seleciona antecedeu a primeira observação da rota IP revista. A ordem exigida continuou por provar. A confirmação de frames posteriores, a sessão C1↔R2 estável e a reconexão R1↔R2 ficaram registadas como evidência separada.

Os três conjuntos de hashes conferiram. Enlaces restaurados, processos e capturas terminados, sessões removidas e contentor parado. Os negativos originais e os três resultados deste perfil ficam arquivados. O manual decorre após a consolidação de V-026-A. Test, G-CORE, Waheed e integração continuam pendentes. [Fecho](staging-cleanup.json) · [Hashes dos inputs](inputs.sha256)
