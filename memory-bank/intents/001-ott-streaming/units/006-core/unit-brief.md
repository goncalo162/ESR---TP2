---
unit: "006-core"
intent: "001-ott-streaming"
phase: "construction"
source_phase: "PHASE-06"
status: "complete"
created: "2026-11-02T15:02:08Z"
updated: "2026-12-09T18:59:07Z"
unit_type: "cli"
default_bolt_type: "simple-construction-bolt"
owned_requirements: ["NFR-002", "CON-001", "REQ-020"]
requires_units: ["005-video"]
---
# Unidade — 006-core

Arquitetura e critérios normativos no [ADD](../../../../../add.md). Esta unidade agrupa trabalho do mesmo projeto Java e não cria um deployable.

## Requisitos atribuídos

- NFR-002 — Escalabilidade para N clientes.
- CON-001 — Usar CORE como bancada principal.
- REQ-020 — Testar cenários de 4, 6 e overlay complexa.

## Histórias e bolts

- [x] [001-preparar-core-e-comprovar-replicacao-no-cenario-de-quatro-nos](stories/001-preparar-core-e-comprovar-replicacao-no-cenario-de-quatro-nos.md) → [014-core](../../../../bolts/014-core/bolt.md); IMP-024 (M).
- [x] [005-medir-partilha-no-cenario-de-quatro-nos](stories/005-medir-partilha-no-cenario-de-quatro-nos.md) → [029-core](../../../../bolts/029-core/bolt.md); IMP-025 (M).
- [x] [002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos](stories/002-demonstrar-alternativas-e-adaptacao-no-cenario-de-seis-nos.md) → [015-core](../../../../bolts/015-core/bolt.md); IMP-026 (M).
- [x] [006-medir-adaptacao-por-rtt-e-estabilidade](stories/006-medir-adaptacao-por-rtt-e-estabilidade.md) → [030-core](../../../../bolts/030-core/bolt.md); IMP-027 (M).
- [x] [003-validar-cenario-complexo-com-duas-origens-e-cinco-clientes](stories/003-validar-cenario-complexo-com-duas-origens-e-cinco-clientes.md) → [016-core](../../../../bolts/016-core/bolt.md); IMP-028 (M), fecho administrativo.
- [x] [004-recolher-metricas-e-avaliar-resultados-e-limites](stories/004-recolher-metricas-e-avaliar-resultados-e-limites.md) → [031-core](../../../../bolts/031-core/bolt.md); IMP-029 (M).

## Fecho da unidade

Todos os bolts estão encerrados e Luis autorizou o fecho administrativo
da fase. A evidência de V-026-B e a aceitação de V-027 permanecem
pendentes.
[Decisão de fecho](../../../../../docs/phases/PHASE-06-CORE-VALIDATION.md#decisão-de-fecho--9-de-dezembro-de-2026)

## Dependências e critérios de fecho

Concluir 005-video; aplicar também requires_bolts de cada incremento. Histórias e validações devem ter evidência real; TASK pai composta só fecha após todas as partes, revisão e integração. Não presumir GUI, CORE ou submissão.

## Histórico — Plan do 029-core

014-core/IMP-024 complete com limitações preservadas.029-core/IMP-025 apenas em
Plan por aprovar;nenhuma medição nova. [Plano](../../../../bolts/029-core/implementation-plan.md).
TASK-025 continua IN PROGRESS;restantes bolts planned. G-CORE/medição,manual,
Denji e integração desta parte pendentes;sem Implement ou novo cenário iniciado.

## Atualização — Implement029-core

Plan aprovado. Preparação offline com49 testes do analisador/coletor OK,sem
regressão Java executada. CORE indisponível:nenhuma sessão/captura/medição real.
[Implement para revisão](../../../../bolts/029-core/implementation-walkthrough.md).
Unidade em progresso;V-025-B,G-CORE,manual humano,Test,Denji e integração pendentes.
A parte A e os seus limites históricos permanecem preservados.

## Fecho do 029-core

IMP-025 e TASK-025 ficam DONE após V-025-B, Test, G-CORE, parecer final
de Denji e integração em `main` local. A unidade continua em curso e o
015-core permanece planeado.
[Fecho](../../../../bolts/029-core/closure-walkthrough.md)
