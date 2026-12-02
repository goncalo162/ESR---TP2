# IMP-023 / 028-video — Anexo humano do produtor, Denji, LOCAL-01 e Test global aprovados

Registo em `2026-12-02T23:12:00Z`, preservando integralmente todos os relatórios
originais e o pacote congelado `denji-review-01/` sem reescrita.

- **Execução pessoal do produtor (Luis):** [report.json](../../producer-manual-runs/20261202T225911Z-b3866132/report.json)
  (SHA-256 `4d87480b7f85db53cc39b7e92966a58539287d0ef6163332684b85ce9d5ec85c`),
  `WRAPPER_EXIT=0`, `technical_complete=true`, `manual_human_complete=true`,
  `6/6` etapas confirmadas com `"sim"`, cleanup completo, `SHA256SUMS` `17/17` OK.
  Ver [producer-human-attachment.json](producer-human-attachment.json).
- **Aprovação explícita Denji (TASK-020 / parte C):** [denji-review-approval.json](denji-review-approval.json),
  sobre o pacote verificado read-only em `denji-review-01/verify-package.py`
  (`package_verified=true`, `delta_reconstructs_current_sources=true`, 79 hashes fonte/POM,
  JAR `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`, incluindo `Q-C-59`).
- **Fecho de `TASK-020` e `IMP-023-LOCAL-01`:** [local-01-closure.json](local-01-closure.json)
  (partes A, B e C concluídas, manual aplicável de C cumprido e revisão Denji registada).
- **Aprovação global de `Test` (`028-video` / `V-024`):** [test-global-approval.json](test-global-approval.json),
  reutilizando `I23/G-GUI` (`20261202T222318Z-c1901cef/report.json`, Luis `9/9`) e
  o clean verify JDK21 (`1721/0/0/0`, `33` XML), sem rebuild nem repetição da GUI.
