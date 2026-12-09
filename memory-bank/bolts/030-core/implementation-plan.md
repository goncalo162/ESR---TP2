---
stage: plan
bolt: "030-core"
implementation: "IMP-027"
status: proposed
created: "2026-12-08T16:50:05Z"
---
# IMP-027 — Plan de V-026-B / TASK-026 parte B

## Objetivo e âmbito

Medir a adaptação por RTT e a estabilidade no cenário de seis nós (cenario2.xml). Demonstrar que a inversão sustentada de atraso altera o parent apenas após melhoria/observações/permanência válidas, que o ruído junto do limiar não provoca oscilação e que a falha TCP ignora a histerese. Três repetições por condição com custos, motivo e interrupção registados. [IMP-027](../../../add.md#imp-027) · [TASK-026](../../../docs/tasks/PHASE-06/TASK-026.md) · [V-026-B](../../../docs/09-TESTING-STRATEGY.md)

A parte A (V-026-A) está DONE no 015-core. Este bolt executa apenas V-026-B: adaptação por RTT e estabilidade. Não repetimos falhas de processo/TCP/UDP já cobertas em V-026-A. [Fecho da parte A](../015-core/closure-walkthrough.md)

A base observada é `0d1e837f` no ramo `Waheed3`, com 015-core e IMP-026 fechados. As dependências 015-core e 028-video estão DONE e integradas. [Progresso](../../../docs/15-PROJECT-PROGRESS.md)

## Entregáveis propostos para Implement

- `experiments/scenario-2/adaptation/` com perfis, auxiliares de ensaio, oráculos e controlos offline.
- `experiments/scenario-2/metrics.csv` com as medições de RTT, custo, motivo de troca e interrupção.
- Documentos de acompanhamento de `030-core` e evidência em `experiments/construction/030-core/`.
- Reutilizar a configuração existente de `experiments/scenario-2/config/` (BOOT, S, R1, R2, R3, C1, C2) e o cenário `cenario2.xml` sem alterações.
- A produção Java, os testes Java, o POM e os XML ficam fora dos caminhos de implementação, salvo necessidade documentada.

## Mapeamento de configuração reutilizado

Reutilizar `cenario2.xml` com Servidor (S+BOOT), Router1 (R1), Router2 (R2), Router3 (R3), Cliente1 (C1) e Cliente2 (C2). Grafo overlay: S–R1, R1–R2, R1–R3, R2–C1, R2–C2, R3–C1, R3–C2.

| Processo | Namespace CORE | Endereço | TCP / UDP |
| --- | --- | --- | --- |
| BOOT | Servidor | `10.0.0.20` | `5002` / — |
| S | Servidor | `10.0.0.20` | `5100` / `5101` |
| R1 | Router1 | `10.0.0.1` | `5300` / `5301` |
| R2 | Router2 | `10.0.4.1` | `5200` / `5201` |
| R3 | Router3 | `10.0.5.1` | `5600` / `5601` |
| C1 | Cliente1 | `10.0.4.20` | `5400` / `5401` |
| C2 | Cliente2 | `10.0.5.20` | `5500` / `5501` |

C1 tem dois caminhos alternativos para S: S–R2–C1 e S–R3–C1. O ensaio de adaptação foca-se em C1.

## Condições de ensaio V-026-B

### B1 — Inversão sustentada de atraso (parent muda após validação)

1. Fixar condição A onde R2 seja o parent confirmado de C1. Registar atraso por direção, valores medidos e UUID da stream.
2. Aplicar condição B que favoreça R3: adicionar 25 ms por sentido de degradação adicional no ramo de R2 (link R1↔R2), calibrar em sessão de treino e fixar o valor.
3. Defaults a reconferir no perfil: sonda 1 s, timeout 1 s, melhoria 20%, três observações distintas,{mínima} 5 s de permanência no caminho confirmado.
4. Observar `metrics` em R2/R3 (ewmaMicros, costMicros) e em C1 (`routes`, ROUTE_CANDIDATE.costMicros). A troca efetiva exige `ROUTE_SWITCH phase=SUCCESS`, correlacionada com STARTED pelo operation, parent/revisão anterior e novo.
5. Medir: atraso aplicado → efeito no RTT → mudança de custo → início/confirmação, com instantes de observação definidos, continuidade visual e intervalo entre frames.
6. Repor condição A após o ensaio.

### B2 — Ruído junto do limiar (sem oscilação)

1. Com o parent estável, aplicar variações pequenas de atraso (jitter) perto do limiar de melhoria (20%).
2. Verificar que não há oscilação de parent: nenhuma troca `ROUTE_SWITCH phase=SUCCESS` durante a janela de ruído.
3. Registar custo e RTT antes/durante/depois do ruído.

### B3 — Falha TCP ignora histerese

1. Com parent confirmado, interromper a sessão TCP C1↔parent.
2. A recuperación deve ocorrer imediatamente por alternativa, sem aguardar as observações de histerese (que são para mudança por RTT, não por falha).
3. Registar o tempo de recuperação e confirmar que não houve período de espera por histerese.

### Repetições

Três repetições independentes por condição (B1, B2, B3), com sessão CORE nova, instâncias novas e capturas novas. Janela de observação: warm-up 10 s, medición 60 s após a condição aplicada, reposição e observação 30 s.

## Oráculos e recolha de evidência

- `metrics` nos terminais: `METRIC.ewmaMicros` (RTT suavizado), `METRIC.costMicros` (custo local).
- `routes` em C1: `ROUTE_CANDIDATE.costMicros` (custo acumulado por candidato), `ROUTE selected` (snapshotOnly=true — a troca efetiva exige ROUTE_SWITCH phase=SUCCESS).
- `trace <UUID>` e `video` para confirmar o percurso e os frames.
- PCAP por ligação para contar frames e medir interrupção.
- Correlação UTC e monotónico para todos os eventos.
- `metrics.csv` com colunas: run_id, condição, instante, nó, métrica, valor, parent, custo, motivo.

## Ambiente e prova de arranque

- CORE real com JDK 21 gráfico (mesmo ambiente aprovado em 015-core).
- JAR fixado por hash (o mesmo JAR aprovado em V-026-A: `1889f286`).
- XML `cenario2.xml` sem alterações.
- Stream A (UUID `00000000-0000-4000-8000-000000000001`) a 10 FPS com loop.
- Preflight: confirmar percursos IP nos dois sentidos, volume, listeners, IP de origem efetivo.

## Cronologia eedelta

- Warm-up: 10 s após admissão.
- Aplicação da condição: instante registado.
- Observação pós-condição: 60 s (B1/B2), janela de recuperação (B3).
- Reposição: instante registado, observação 30 s.
- Prazo global por repetição: 600 s incluindo cleanup.

## Critérios de aceitação do plan

- [ ] B1 demonstra que a inversão sustentada de atraso altera o parent só após melhoria/observações/permanência válidas.
- [ ] B2 demonstra que o ruído junto do limiar não provoca oscilação.
- [ ] B3 demonstra que a falha TCP ignora a histerese e recupera imediatamente.
- [ ] Três repetições por condição com custos, motivo e interrupção registados.
- [ ] Limites e metas avaliados sem resultados inventados.

## Fora de âmbito

- Não alterar código Java de produção.
- Não alterar cenario2.xml.
- Não repetir casos de V-026-A (morte de processo, quebra TCP planeada, partição, UDP-only).
- Não criar nova topologia CORE.
