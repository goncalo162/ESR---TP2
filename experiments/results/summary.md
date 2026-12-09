# Resumo executivo — V-028 (IMP-029 / 031-core)

Data: 2026-12-09
Bolt: 031-core · Tarefa: TASK-028 · Validação: V-028

## O que foi feito

- Consolidadas 55072 linhas de métricas brutas dos três cenários CORE
  em `experiments/metrics/consolidated.csv`.
- Implementados 6 oráculos de coerência (O1–O6), todos PASS.
- 8 controlos offline dos oráculos executados, todos PASS.
- Tabela reproduzível de condições/resultados em
  `experiments/results/conditions-table.md`.
- Limitações e desvios documentados em `experiments/results/limitations.md`.

## Resultados principais

- Cenário 1 (4 nós): PASS — replicação, recuperação e partilha no tronco
  demonstradas (V-025-A/B, 029-core).
- Cenário 2 (6 nós): PASS parcial — V-026-A com A5 em FAIL de oráculo;
  V-026-B documentado em 030-core.
- Cenário 3 (2 origines, 5 clientes): 3 FAIL, 1 INCONCLUSIVE — V-027 não
  aprovado; fecho administrativo de 016-core.

## Base de testes

- `mvn -B -ntp test`: 1740 testes, 0 falhas, 3 erros (strace ausente,
  preexistente), 0 skipped.

## Próximos passos

- V-028 consolidada com evidência ligada.
- G-CORE pendente de aprovação.
- Integração e fecho do bolt pendentes.
