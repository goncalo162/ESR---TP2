---
stage: implement
bolt: "031-core"
implementation: "IMP-029"
status: proposed
created: "2026-12-09T10:30:00Z"
---
# IMP-029 — Walkthrough de implementação (V-028)

## Âmbito implementado

Apenas ficheiros de análise e documentação em `experiments/metrics/` e
`experiments/results/`. Nenhum código Java alterado. Nenhuma topologia
XML alterada. Nenhum cenário CORE novo executado.

## Ficheiros criados

| Ficheiro | Descrição |
|---|---|
| `experiments/metrics/collect-metrics.py` | Agrega CSV dos 3 cenários em consolidado |
| `experiments/metrics/oracles.py` | 6 oráculos de coerência (O1–O6) |
| `experiments/metrics/test-oracles.py` | 8 testes offline dos oráculos |
| `experiments/metrics/consolidated.csv` | 55072 linhas consolidadas |
| `experiments/results/conditions-table.md` | Tabela reproduzível de condições/resultados |
| `experiments/results/limitations.md` | Limitações e desvios de metas |
| `experiments/results/summary.md` | Resumo executivo V-028 |

## Comandos executados e resultados

```bash
# Base do projeto
cd Projeto && mvn -B -ntp test
# Resultado: 1740 testes, 0 falhas, 3 erros (strace ausente, preexistente), 0 skipped

# Agregação de métricas
python3 experiments/metrics/collect-metrics.py
# Resultado: 55072 linhas -> consolidated.csv (Cenário 1: 54636, Cenário 3: 436)

# Oráculos
python3 experiments/metrics/oracles.py
# Resultado: 6/6 PASS (O1–O6)

# Testes dos oráculos
python3 experiments/metrics/test-oracles.py
# Resultado: 8/8 PASS
```

## Oráculos executados

- O1: Cabeçalho do CSV consolidado — PASS
- O2: Sem chaves duplicadas no tronco — PASS
- O3: Tronco não multiplicado por N — PASS (parcial, documentado)
- O4: Mediana dentro de [mín, máx] — PASS (5 grupos)
- O5: Lacunas marcadas, não zero — PASS (54932 lacunas)
- O6: Eventos de rota documentados — PASS (4 ficheiros, 50 eventos)

## Verificações

- Nenhum ficheiro Java alterado (`git diff --name-only` confirma apenas
  ficheiros em `experiments/` e `memory-bank/bolts/031-core/`).
- Base Maven: 1740 testes com 3 erros preexistentes de ambiente (strace).
- V-028: oráculos executados, tabela reproduzível produzida, limitações
  documentadas.

## Pendências

- Aprovação de Implement.
- Etapa Test (V-028 consolidada).
- G-CORE.
- Revisão humana (Fillmore) e integração.
