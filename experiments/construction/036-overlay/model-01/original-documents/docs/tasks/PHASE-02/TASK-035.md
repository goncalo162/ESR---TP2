# TASK-035 — Corrigir o momento de aprendizagem de candidatos do overlay

## 1. Identificação

- ID: TASK-035
- Fase: PHASE-02, correção planeada depois do fecho de EXTRA-01.
- Estado: TODO
- Dependências: [TASK-034](TASK-034.md), que depende da aprendizagem implementada na [TASK-033](TASK-033.md).
- Fonte: [REQ-025](../../../specs.md#req-025), [IMP-036](../../../add.md#imp-036) e [especificação de origem](../../../memory-bank/intents/001-ott-streaming/units/002-overlay/aprendizagem-tardia-de-candidatos-a-reparacao.md).

## 2. Objetivo e âmbito

Adiar a aprendizagem de candidatos a novas adjacências até uma perda confirmada deixar um único vizinho `ACTIVE`. O sobrevivente fornece o snapshot pela sessão atual. A reparação autónoma continua a consumir a cache válida apenas com zero `ACTIVE`. A alteração concentra-se no gestor de vizinhos, descoberta, testes diretamente afetados e contrato temporal documentado. [Bolt](../../../memory-bank/bolts/036-overlay/bolt.md)

## 3. Critérios de aceitação

- [ ] Antes de uma perda confirmada que deixe exatamente um vizinho direto ACTIVE, o nó não aprende candidatos a novas adjacências, mesmo quando arranca com apenas um vizinho.
- [ ] Após a perda elegível, apenas o vizinho ACTIVE sobrevivente pode fornecer candidatos, através de uma consulta nova e correlacionada. Aprender o candidato não inicia reparação.
- [ ] Quando perde o último vizinho ACTIVE, o nó pode usar o candidato válido pelo IMP-035. Informação ausente, expirada, conflitante ou obsoleta não provoca dial inválido, incluindo expiração durante a resolução.
- [ ] V-035 demonstra os dois grafos com bootstrap parado, aprendizagem entre as mortes, reparação única em isolamento e sessões saudáveis preservadas. Preservar as garantias dos V-033 e V-034, os limites e o protocolo existente.

## 4. Validação e fecho

V-035 combina testes com relógio controlado, os dois cenários de TCP com perdas sequenciais e regressão Java 21. Evidência, revisão técnica e integração são registadas quando ocorrerem. A revisão ADR cobre a mudança de momento da aprendizagem antes de Implement. [Plano V-035](../../../memory-bank/bolts/036-overlay/bolt.md)
