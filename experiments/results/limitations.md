# Limitações e desvios de metas — V-028

Data: 2026-12-09

## Limitações identificadas

1. **V-027 não aprovado**: 3 FAIL e 1 INCONCLUSIVE no cenário complexo.
   O fecho administrativo de 016-core não aprova V-027 nem G-CORE.
   A causa raiz das falhas de estabilidade de autoridade em C3.1 e C3.4
   não foi established.

2. **Dados insuficientes para análise byte a byte no tronco (O3)**:
   A verificação de que o tronco não multiplica bytes por N clientes
   é parcial — faltam capturas completas de bytes por ligação lógica
   em todos os cenários.

3. **Relógios não sincronizados entre nós**: A latência unidirecional
   não pode ser inferida a partir de mediaTimeUs sem referência comum
   verificada. Apenas RTT (sonda/pong no mesmo nó) é fiável.

4. **strace ausente no ambiente**: 3 erros preexistentes em RouteTraceTest
   (t14, t15, t16) por falta de strace no PATH. Não são regressões.

5. **Lacunas de métricas**: 54932 de 55072 linhas consolidadas têm
   metric_value vazio — representam métricas não recolhidas nos
   cenários, não valores zero.

6. **Cenário 2 (V-026-B)**: A evidência de V-026-B (030-core) está
   documentada mas o parecer final de Waheed fica por arquivar.

## Metas técnicas e estado

| Meta | Estado | Evidência |
|---|---|---|
| Ativação local ≤ 5 s | PASS (cenários 1/2) | V-025, V-026-A |
| Recuperação com alternativa ≤ 10 s | PASS (V-025-B, A5 parcial) | 029-core, 015-core |
| FPS mostrado ≥ 90% do configurado | PASS (baseline sem perda) | V-024, V-025 |
| Nenhuma troca por custo após convergência em 60 s | PASS (cenário 1) | V-025 |
| Última poda ≤ 7 s após desaparecimento | PASS (D22) | 015-core |
| Estabilidade em cenário complexo (5 clientes) | **FAIL** | V-027 C3.1, C3.4 |

## Desvios documentados

- V-027 C3.3 INCONCLUSIVE: recuperação por R3 após corte guardado falhou
  o baseline mas a causa não foi isolada.
- V-026-A A5: 3 execuções com FAIL do oráculo de classificação — a
  distinção entre continuidade e reconexão R1↔R2 não ficou provada.
