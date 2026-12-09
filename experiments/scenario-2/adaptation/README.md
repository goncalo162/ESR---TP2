# V-026-B — Ensaios de adaptação por RTT e estabilidade no CORE

Este diretório contém os auxiliares para o IMP-027 / 030-core (TASK-026 parte B).
Reutiliza a configuração existente de `experiments/scenario-2/config/` e o cenário
`CORE/topologies/cenario2.xml` sem alterações.

## Condições de ensaio

| Caso | Descrição | Oráculo |
| --- | --- | --- |
| B1 | Inversão sustentada de atraso no ramo de R2 (25 ms/sentido adicional) favorece R3 | Parent muda só após melhoria ≥20%, 3 observações distintas e permanência ≥5 s; `ROUTE_SWITCH phase=SUCCESS` correlacionado |
| B2 | Ruído (jitter) junto do limiar de 20% com parent estável | Nenhuma oscilação: zero `ROUTE_SWITCH phase=SUCCESS` durante a janela de ruído |
| B3 | Falha TCP C1↔parent | Recuperação imediata por alternativa, sem aguardar histerese; tempo de recuperação registado |

## Ficheiros

- `adapt.py` — auxiliar principal que orquestra uma repetição de B1/B2/B3 numa sessão CORE própria.
- `metrics-collect.py` — recolhe `metrics`, `routes`, `trace` e `video` dos nós e escreve `metrics.csv`.
- `oracles_b.py` — oráculos offline para validar os resultados (histerese, oscilação, recuperação TCP).
- `test-oracles_b.py` — controlos offline dos oráculos (sem CORE).
- `metrics.csv` — tabela de medições (criada durante a execução).

## Utilização

```bash
# Controlos offline dos oráculos (sem CORE):
python3 -B experiments/scenario-2/adaptation/test-oracles_b.py

# Ensaio B1 numa sessão CORE (requer CORE real com cenario2.xml):
python3 -B experiments/scenario-2/adaptation/adapt.py --case B1 --run-id RUN001

# Ensaio B2:
python3 -B experiments/scenario-2/adaptation/adapt.py --case B2 --run-id RUN002

# Ensaio B3:
python3 -B experiments/scenario-2/adaptation/adapt.py --case B3 --run-id RUN003
```

## Defaults do perfil (a reconferir em execução)

- Sonda: 1 s
- Timeout: 1 s
- Melhoria mínima: 20%
- Observações distintas: 3
- Permanência mínima: 5 s
- Warm-up: 10 s
- Janela de observação: 60 s
- Reposição e observação: 30 s
- Prazo global por repetição: 600 s (inclui cleanup)
