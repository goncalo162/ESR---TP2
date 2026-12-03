---
id: "008-aprender-candidatos-apos-perda-de-redundancia"
unit: "002-overlay"
intent: "001-ott-streaming"
status: "planned"
priority: "Must"
created: "2026-12-03T11:08:53Z"
source_tasks: ["TASK-035"]
implementation_tasks: ["IMP-036"]
requirements: ["REQ-025"]
adr_ids: ["ADR-034", "ADR-035", "ADR-037"]
bolt: "036-overlay"
size: "M"
extra: true
implemented: false
---
# História — Aprender candidatos após perda de redundância

Como nó do overlay que ficou com um único vizinho `ACTIVE` após uma falha, quero aprender por esse vizinho um candidato a uma nova adjacência, para poder tentar reparar o overlay caso perca também a última sessão.

A regra usa a vizinhança direta do nó em qualquer topologia. Quando uma perda confirmada reduz o grau `ACTIVE` de pelo menos dois para um, o vizinho sobrevivente pode divulgar os seus próprios vizinhos diretos `ACTIVE`. A reparação autónoma continua a exigir isolamento local. [Especificação de origem](../aprendizagem-tardia-de-candidatos-a-reparacao.md) · [IMP-036](../../../../../../add.md#imp-036) · [TASK-035](../../../../../../docs/tasks/PHASE-02/TASK-035.md) · [Bolt](../../../../../bolts/036-overlay/bolt.md)

## Critérios de aceitação

- [ ] Antes de uma perda confirmada que deixe exatamente um vizinho direto ACTIVE, o nó não aprende candidatos a novas adjacências, mesmo quando arranca com apenas um vizinho.
- [ ] Após a perda elegível, apenas o vizinho ACTIVE sobrevivente pode fornecer candidatos, através de uma consulta nova e correlacionada. Aprender o candidato não inicia reparação.
- [ ] Quando perde o último vizinho ACTIVE, o nó pode usar o candidato válido pelo IMP-035. Informação ausente, expirada, conflitante ou obsoleta não provoca dial inválido, incluindo expiração durante a resolução.
- [ ] V-035 demonstra os dois grafos com bootstrap parado, aprendizagem entre as mortes, reparação única em isolamento e sessões saudáveis preservadas. Preservar as garantias dos V-033 e V-034, os limites e o protocolo existente.

## Validação

V-035 usa relógio controlado para transições, prazos e corridas, e TCP real para a sequência de mortes nos dois grafos. A prova de aprendizagem identifica a sessão sobrevivente e a consulta posterior à primeira perda. A prova de reparação identifica o iniciador, o candidato selecionado e a sessão resultante. [Plano de evidência](../../../../../bolts/036-overlay/bolt.md)
