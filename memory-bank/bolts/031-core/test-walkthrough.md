---
stage: test
bolt: "031-core"
implementation: "IMP-029"
status: approved
created: "2026-12-09T11:00:00Z"
approved: "2026-12-09T11:30:00Z (Luis)"
---
# IMP-029 — Test walkthrough (V-028 consolidada)

## V-028 executada

**Data:** 2026-12-09
**Requisitos:** RF-008, RF-011, RNF-001, RNF-002, RNF-005, RC-001, RP-008
**Oráculo:** auditoria cruzada entre capturas, contadores e eventos de rota;
tabela reproduzível de condições/resultados; análise distingue perda de
datagrama, frame incompleto e frame não mostrado.

## Resultados da execução

### Maven base
```
Tests run: 1740, Failures: 0, Errors: 3, Skipped: 0
```
3 erros preexistentes de ambiente (RouteTraceTest t14/t15/t16 — strace ausente
no PATH). Não são regressões desta implementação.
[Log](../../../experiments/construction/031-core/test-01/v028-mvn-test.log)

### Oráculos V-028 (6/6 PASS)
| Oráculo | Descrição | Resultado |
|---|---|---|
| O1 | Cabeçalho do CSV consolidado | PASS |
| O2 | Sem chaves duplicadas no tronco | PASS |
| O3 | Tronco não multiplicado por N | PASS (parcial, documentado) |
| O4 | Mediana dentro de [mín, máx] | PASS (5 grupos) |
| O5 | Lacunas marcadas, não zero | PASS (54 932 lacunas) |
| O6 | Eventos de rota documentados | PASS (4 ficheiros, 50 eventos) |

[Log](../../../experiments/construction/031-core/test-01/v028-oracles.log)

### Testes offline dos oráculos (8/8 PASS)
```
Resultado: 8 PASS, 0 FAIL, 8 total
```
[Log](../../../experiments/construction/031-core/test-01/v028-test-oracles.log)

### Dados consolidados
```
Consolidated 55072 rows -> experiments/metrics/consolidated.csv
  Cenário 1: 54636 linhas
  Cenário 3: 436 linhas
```
[Log](../../../experiments/construction/031-core/test-01/v028-collect.log)

## Análise distingue (conforme exigido por V-028)

- **Perda de datagrama**: chaves ausentes nos pontos de captura (O2 verifica
  ausência de duplicados; lacunas em O5 são registadas como perda, não zero).
- **Frame incompleto**: fragmentos parciais não reconstruídos — registado como
  métrica separada em `conditions-table.md`.
- **Frame não mostrado**: FPS mostrado < FPS completo — documentado na tabela
  de condições do cenário 1.

## Critérios de aceitação V-028

- [x] Resultados são reais, datados e repetíveis (2026-12-09, comandos e logs preservados).
- [x] Critérios de eficiência e adaptação têm evidência (tabela de condições, oráculos).
- [x] Limitações e desvios de metas estão documentados (`experiments/results/limitations.md`).
- [x] Validação V-028 executada e evidência ligada no progresso.

## Pendências para fecho

- Aprovação de Test pelo utilizador.
- G-CORE.
- Revisão humana (Fillmore) e integração na base comum.
- TASK-028 permanece IN PROGRESS até revisão e integração.
