---
id: "005-medir-partilha-no-cenario-de-quatro-nos"
unit: "006-core"
intent: "001-ott-streaming"
status: "complete"
priority: "Must"
created: "2026-11-02T15:36:48Z"
source_tasks: ["TASK-025"]
implementation_tasks: ["IMP-025"]
requirements: ["CON-001", "INT-001", "INT-002", "NFR-004", "REQ-011", "REQ-020", "REQ-023"]
adr_ids: ["ADR-001", "ADR-008", "ADR-011", "ADR-024"]
bolt: "029-core"
size: "M"
implemented: true
---
# História — Medir partilha no cenário de quatro nós

## Valor e âmbito

Como responsável pelo serviço OTT, quero medir partilha no cenário de quatro nós, para cumprir os drivers CON-001, INT-001, INT-002, NFR-004, REQ-011, REQ-020, REQ-023 com validação concreta.

A tarefa normativa é [IMP-025](../../../../../../add.md#imp-025); o bolt só organiza a execução. A origem legada TASK-025 é parcial (B); só fecha quando todas as partes e critérios do pai estiverem satisfeitos.

## Critérios de aceitação

- [x] Duas saídas recebem a mesma stream com uma cópia por chave no tronco estável sem perda configurada.
- [x] Parar um consumidor preserva o outro; depois do último stop a poda remove vídeo no prazo medido.
- [x] Capturas e contadores correspondem a ligações lógicas e manifestos identificam a versão/condições.

## Testes

- V-025-B: cruzar (stream,session,frame,index) no tronco e nas saídas; distinguir warm-up e transição.

## Fonte, dependências e revisão

- [TASK-025](../../../../../../docs/tasks/PHASE-06/TASK-025.md).
- Bolts anteriores: 014-core, 028-video.
- Responsável de origem: Waheed; revisor: Denji.
- Gates: G-CORE.

## Plan proposto do IMP-025

[Plan](../../../../../bolts/029-core/implementation-plan.md) preparado para
aprovação,não implementado;história mantém planned/sem implemented=true.
Dependências014/028 complete. V-025-B,manual humano,revisão final Denji e
integração pendentes. Fontes/limitações históricas deA preservadas. A TASK-025
só fecha depois de conferir os critérios deA+B. Nenhuma medição atual declarada.

## Implement preparado offline,pendente de revisão

Plan/LOCAL01/02 aprovados. [Implement](../../../../../bolts/029-core/implementation-walkthrough.md)
com49 testes offline OK e negativos preservados. Prova CORE não iniciada por
ambiente indisponível;nenhuma medição atual,V-025-B ou manual humano aprovado.
História planned/sem implemented=true até aceitação real dos critérios.
G-CORE,Test,Denji e integração pendentes;conferirA+B antes de fechar TASK-025.

## Fecho do IMP-025

V-025-B, Test e G-CORE aprovados. Parecer final de Denji confirmado e
versão revista integrada em `main` local.
[Fecho do 029-core](../../../../../bolts/029-core/closure-walkthrough.md)
