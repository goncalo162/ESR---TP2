---
stage: implement
bolt: "030-core"
implementation: "IMP-027"
status: proposed
created: "2026-12-08T16:55:00Z"
---
# IMP-027 — Implement de V-026-B / TASK-026 parte B

## Âmbito implementado

Preparação dos artefactos de ensaio para V-026-B (adaptação por RTT e estabilidade)
no cenário de seis nós, reutilizando a configuração existente do cenário 2.
Nenhum código Java de produção foi alterado. O cenário `cenario2.xml` e os perfis
existentes permanecem intactos.

## Artefactos criados

```
experiments/scenario-2/adaptation/
├── README.md              # Instruções e tabela de condições B1/B2/B3
├── adapt.py               # Orquestrador de uma repetição (requer CORE real)
├── metrics-collect.py     # Coletor de métricas para metrics.csv
├── oracles_b.py           # Oráculos offline (histerese, oscilação, recuperação TCP)
└── test-oracles-b.py      # 14 controlos offline dos oráculos

experiments/construction/030-core/
├── plan-01/preflight-static.json
└── implement-01/oracle-controls.log
```

## Oráculos implementados (oracles_b.py)

| Oráculo | Função | Critério |
| --- | --- | --- |
| `check_b1_hysteresis` | Valida que a troca de parent ocorre só após melhoria, observações e permanence | ≥3 observações distintas, ≥5 s de permanence, switch após aplicar atraso |
| `check_b2_no_oscillation` | Valida que ruído junto do limiar não causa oscilação | Zero `ROUTE_SWITCH SUCCESS` na janela de ruído |
| `check_b3_tcp_failure_recovery` | Valida que falha TCP recupera imediatamente, ignorando histerese | Recuperação em ≤10 s, sem aguardar histerese (8 s) |

## Controlos offline executados

```
python3 -B experiments/scenario-2/adaptation/test-oracles-b.py
Resultado: 14 PASS, 0 FAIL
```

Casos cobertos: parse de ROUTE_SWITCH/METRIC/ROUTE_CANDIDATE, B1 válido, B1 com
poucas observações, B1 switch antes do atraso, B1 sem switch, B2 sem oscilação,
B2 com oscilação detetada, B3 recuperação rápida, B3 recuperação lenta, B3 sem
recuperação.

## Preflight estático

- V-ADD: 0 erros (41 requisitos, 31 ADR, 78 fixtures, 3 XML CORE).
- Base: commit `0d1e837f` no ramo `Waheed3`.
- Dependências: 015-core DONE, 028-video DONE.
- JAR e XML do cenário 2 verificados por hash (mesmos de V-026-A).

## Maven (estado base, sem alterações Java)

`mvn -B -ntp test`: 1740 testes, 0 falhas, 3 erros preexistentes
(RouteTraceTest t14/t15/t16: `strace` não disponível no PATH do ambiente).
Não relacionados com este bolt (sem alteração de código Java).

## Pendências para Test

- Execução real em CORE com as três repetições de B1, B2 e B3.
- metrics.csv preenchido com medições reais.
- V-026-B consolidado.
- G-CORE, manual humano, revisão de Waheed e integração.

## Fora de âmbito (preservado)

- Sem alteração de código Java, POM, testes Java ou XML CORE.
- Sem nova topologia CORE.
- Sem repetição de casos de V-026-A.
