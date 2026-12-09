# Tabela reproduzível de condições e resultados — V-028

Data: 2026-12-09
Fonte: `experiments/metrics/consolidated.csv` (55072 linhas, 3 cenários)

## Cenário 1 — Quatro nós (V-025-A / V-025-B)

| Condição | Métrica | Valor | Unidade | Estado |
|---|---|---|---|---|
| baseline (4 nós, sem perda) | Cópias no tronco | 1 por chave | cópias | PASS (V-025-A) |
| baseline | Bytes vídeo/tronco | não multiplicado por N | bytes | PASS |
| falha de S1 (V-025-B) | Recuperação | W1/W2/W3 | — | PASS (3/3, 029-core) |
| falha de relay (D22) | Socket e sessão noutro relay | mantidos | — | PASS (3/3) |

Runs: `imp025-technical-01..04` em `experiments/scenario-1/runs/`
Eventos: 50 eventos de rota registados em 4 ficheiros events.csv

## Cenário 2 — Seis nós (V-026-A / V-026-B)

| Condição | Métrica | Valor | Unidade | Estado |
|---|---|---|---|---|
| A1–A4, A6, D22 (V-026-A) | Reconvergência | 3/3 por perfil | — | PASS (015-core) |
| A5 (V-026-A) | Reconvergência IP + reconexão R1↔R2 | 3 execuções | — | FAIL (oráculo) |
| B1 inversão sustentada de atraso | Adaptação | 3 repetições | — | registado (030-core) |
| B2 ruído junto do limiar | Adaptação | 3 repetições | — | registado (030-core) |
| B3 falha TCP ignora histerese | Adaptação | 3 repetições | — | registado (030-core) |

## Cenário 3 — Duas origens, cinco clientes (V-027)

| Condição | Métrica | Resultado | Estado |
|---|---|---|---|
| C3.1 — 5 clientes, estabilidade de autoridade | 5 clientes ativos | FAIL | V-027 |
| C3.2 — partilha no tronco | 436 chaves únicas | PASS (parcial) | V-027 |
| C3.3 — recuperação por R3 | após corte guardado | INCONCLUSIVE | V-027 |
| C3.4 — perda de A/B após paragem S1 | separado de perda transitória | FAIL | V-027 |

Fonte: `experiments/scenario-3/test-correlation-01/report.md`

## Resumo agregado

- 55072 linhas consolidadas de métricas brutas
- 54932 lacunas marcadas (não preenchidas com zero)
- 6 oráculos offline PASS (O1–O6)
- 8 testes de oráculos PASS
- V-027: 3 FAIL, 1 INCONCLUSIVE (fecho administrativo, não aprovado)
