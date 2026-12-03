# Validação do ADD e planeamento Construction

Execução: 2026-12-03T12:08:24Z. Base: 85e1b33ff0a1de69116dfdf3e7ee2d2352cbf936.
Comando: python3 scripts/validate-planning.py --report experiments/construction/036-overlay/adr-review-01/v-add-final.md

## Resultado

- Requisitos/constraints/intents: 41; 35 aliases e critérios legados preservados.
- ADD: 13 secções; 30 ADR com driver/alternativa; matriz 41/41 sem órfãos.
- Unidades: 7; histórias/IMP/bolts: 36/36/36; TASK pai: 35.
- DAG sem ciclos; dependências de todas as partes e gates de fase preservados; nenhum IMP L.
- Protocolo operacional: 62 fixtures TCP v2 independentes (19 tipos), 16 UDP OTT1 intactas face à base; arquivos TCP v1 retirados por decisão explícita Q-C-19.
- Fixtures verificadas: 78; XML CORE analisáveis: 3 (sem execução).
- Referências locais/âncoras verificadas: 6615.
- Erros encontrados: 24.

## Alcance

Validação estrutural/documental e de bytes de referência. Não executa Maven,
testes Java, rede entre processos, GUI, CORE ou submissão. Os 149 testes
continuam a ser evidência histórica, não resultado desta execução.
A validação não substitui a aprovação humana dos artefactos/tarefas; não executa bolts.

## Erros

- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:354
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:637
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:891
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:850
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:32
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:152
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:177
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:204
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:51
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:233
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:308
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/CandidateCache.java:167
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:348
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java:53
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java:160
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java:280
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:497
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:577
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:861
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:1278
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/Transport.java:185
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/Connection.java:305
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/transport/Connection.java:450
- memory-bank/bolts/036-overlay/adr-review.md: missing target ../../../Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:517
