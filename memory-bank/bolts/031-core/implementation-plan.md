---
stage: plan
bolt: "031-core"
implementation: "IMP-029"
status: proposed
created: "2026-12-09T10:00:00Z"
---
# IMP-029 — Plan de consolidação de métricas e limites (V-028)

## Objetivo e âmbito

Consolidar as métricas recolhidas nos três cenários CORE (1, 2 e 3), produzir
uma tabela reproduzível de condições/resultados e documentar limitações e desvios
de metas. O âmbito técnico é `experiments/metrics/` e `experiments/results/`:
agregadores, CSV consolidado, manifestos e resumo de resultados.
[IMP-029](../../../add.md#imp-029) · [TASK-028](../../../docs/tasks/PHASE-06/TASK-028.md) · [V-028](../../../docs/09-TESTING-STRATEGY.md#v-028--recolher-métricas-e-avaliar-resultados-e-limites)

Não se executa novo cenário CORE nesta etapa; a prova V-028 usa os dados já
recolhidos em V-025, V-026 e V-027, mais controlos offline de agregação.
Qualquer lacuna de dados é documentada como limitação, não preenchida com
valores fictícios.

## Dependências e artefactos

- `016-core` (IMP-028) está complete (fecho administrativo). Os dados de V-027
  (3 FAIL, 1 INCONCLUSIVE) estão preservados em
  `experiments/scenario-3/test-correlation-01/`.
  [Bolt 016-core](../016-core/bolt.md) · [Matriz V-027](../016-core/test-walkthrough.md)
- `028-video` (IMP-023) está complete. O JAR aprovado e os quatro Conteúdos
  estão documentados.
  [Bolt 028-video](../028-video/bolt.md)
- Dados existentes:
  - Cenário 1: `experiments/scenario-1/metrics.csv`,
    `experiments/scenario-1/runs/imp025-technical-01..04/` (events.csv,
    key-counts.csv, normalized.csv, report.md).
  - Cenário 2: `experiments/scenario-2/adaptation/` (metrics-collect.py,
    oracles_b.py, test-oracles-b.py),
    `experiments/scenario-2/failures/` (coletores D22/A5).
  - Cenário 3: `experiments/scenario-3/test-correlation-01/` (C3.2-duplicates.csv,
    report.md), `test-receipts-01/report.md`.

## Estrutura proposta

```
experiments/metrics/
├── collect-metrics.py      # agrega CSV dos três cenários
├── oracles.py              # oráculos de cohérencia (chaves, duplicados, lacunas)
├── test-oracles.py         # controlos offline dos oráculos
└── consolidated.csv        # saída: run_id, cenário, condição, métrica, valor, unidade

experiments/results/
├── conditions-table.md     # tabela reproduzível de condições/resultados
├── limitations.md          # limitações e desvios de metas
└── summary.md              # resumo executivo para o relatório
```

## Métricas a consolidar

| Métrica | Fonte | Cenários |
|---|---|---|
| Cópias no tronco (chaves únicas) | key-counts.csv, C3.2-duplicates.csv | 1, 3 |
| Bytes de vídeo por ligação lógica | metrics.csv, normalized.csv | 1 |
| FPS completos/mostrados | events.csv, report.md | 1, 2 |
| RTT EWMA | events.csv | 1, 2 |
| Tempo de ativação | report.md (V-025, V-026) | 1, 2 |
| Interrupção após falha | report.md (V-026-B, V-027) | 2, 3 |
| Mudança de parent | events.csv | 2, 3 |
| Overhead de controlo | events.csv (direction=control) | 1, 2, 3 |
| Recursos (heap/RSS/CPU) | report.md | 1 |

## Protocolo de agregação

1. Ler cada CSV de origem com cabeçalho explícito; validar colunas esperadas.
2. Normalizar unidades (bytes, ms, FPS, contagens).
3. Agregar por (cenário, condição, métrica): mediana, mínimo, máximo.
4. Cruzar com eventos de rota (events.csv) para correlacionar métricas com
   mudanças de topologia.
5. Distinguir: perda de datagrama (chaves ausentes), frame incompleto
   (fragmentos parciais), frame não mostrado (FPS mostrado < FPS completo).
6. Produzir `consolidated.csv` e tabela Markdown reproduzível.

## Controlos offline (oráculos)

- O1: CSV consolidado tem todas as colunas do esquema `metrics.csv`.
- O2: Nenhuma chave de pacote aparece mais de uma vez no tronco em estado
  estável (verifica contra key-counts.csv).
- O3: Soma de bytes de vídeo no tronco não multiplica por N clientes.
- O4: Valores agregados (mediana) estão dentro do intervalo [mín, máx].
- O5: Linhas com métricas ausentes são marcadas como lacuna, não zero.
- O6: Correlação entre eventos de rota e métricas está documentada.

## Critérios de aceitação do plan

- [ ] Estrutura de diretórios criada.
- [ ] Oráculos offline passam (test-oracles.py).
- [ ] Tabela de condições/resultados reproduzível.
- [ ] Limitações documentadas (incluindo V-027: 3 FAIL, 1 INCONCLUSIVE).
- [ ] V-028 executada com evidência ligada.

## Fora de âmbito

- Não executar novos cenários CORE.
- Não alterar código Java.
- Não alterar topologias XML.
- Não inventar dados para lacunas; documentá-las.
