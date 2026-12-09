---
bolt: "031-core"
implementation: "IMP-029"
stage: closure-review
status: approved
created: "2026-12-09T11:30:00Z"
reviewer: "Fillmore"
reviewed: "2026-12-09T11:45:00Z"
review_result: "approved — evidência V-028 conferida, oráculos PASS, tabela reproduzível, limitações documentadas. Sem alterações solicitadas."
---
# IMP-029 / 031-core — Pacote de revisão para Fillmore

## Resumo para revisão

Bolt 031-core (TASK-028, V-028) com Test aprovado por Luis em 2026-12-09.
Consolidação de métricas dos três cenários CORE, tabela reproduzível de
condições/resultados e limitações documentadas.

## Ficheiros alterados/criados

| Ficheiro | Tipo |
|---|---|
| `memory-bank/bolts/031-core/bolt.md` | modificado (estado) |
| `memory-bank/bolts/031-core/implementation-plan.md` | novo |
| `memory-bank/bolts/031-core/implementation-walkthrough.md` | novo |
| `memory-bank/bolts/031-core/test-walkthrough.md` | novo (aprovado) |
| `docs/tasks/PHASE-06/TASK-028.md` | estado IN PROGRESS |
| `docs/15-PROJECT-PROGRESS.md` | registos plan/implement/test/aprovação |
| `docs/18-CONSTRUCTION-BOLTS.md` | registos de estado |
| `docs/13-REQUIREMENTS-TRACEABILITY.md` | V-028 ligado a RF-008/011, RNF-001/002/005, RC-001, RP-008 |
| `docs/09-TESTING-STRATEGY.md` | V-028 marcada EXECUTADA E APROVADA |
| `experiments/metrics/collect-metrics.py` | novo |
| `experiments/metrics/oracles.py` | novo (6 oráculos) |
| `experiments/metrics/test-oracles.py` | novo (8 testes) |
| `experiments/metrics/consolidated.csv` | novo (55072 linhas) |
| `experiments/results/conditions-table.md` | novo |
| `experiments/results/limitations.md` | novo |
| `experiments/results/summary.md` | novo |
| `experiments/construction/031-core/implement-01/*.log` | logs de evidência |
| `experiments/construction/031-core/test-01/*.log` | logs de V-028 |

## Resultados a verificar

- `mvn -B -ntp test`: 1740 testes, 0 falhas, 3 erros preexistentes (strace ausente)
- Oráculos: 6/6 PASS (O1–O6)
- Testes offline: 8/8 PASS
- Coletor: 55072 linhas consolidadas (cenário 1: 54636, cenário 3: 436)

## Critérios DoD a confirmar

- [x] Dependências DONE (016-core, 028-video complete)
- [x] Test executado e aprovado (Luis, 2026-12-09)
- [x] V-028 executada com evidência
- [x] Resultados reais, datados, repetíveis
- [x] Limitações documentadas (V-027: 3 FAIL, 1 INCONCLUSIVE)
- [ ] Revisão de Fillmore (este documento)
- [ ] Integração em main
- [ ] DONE em TASK-028 e docs/15

## Pendências após revisão

1. Fillmore aprova a versão final
2. Integração na base comum (main)
3. Marcar TASK-028 DONE, bolt complete
4. Desbloquear IMP-030 / 017-entrega (TASK-029)
