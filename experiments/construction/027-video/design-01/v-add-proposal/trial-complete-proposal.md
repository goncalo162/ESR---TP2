# Validação do ADD e planeamento Construction

Execução: 2026-11-30T16:34:33Z. Base: 85e1b33ff0a1de69116dfdf3e7ee2d2352cbf936.
Comando: python3 scripts/validate-planning.py --report experiments/construction/027-video/design-01/v-add-proposal/trial-complete-proposal.md

## Resultado

- Requisitos/constraints/intents: 41; 35 aliases e critérios legados preservados.
- ADD: 13 secções; 29 ADR com driver/alternativa; matriz 41/41 sem órfãos.
- Unidades: 7; histórias/IMP/bolts: 35/35/35; TASK pai: 34.
- DAG sem ciclos; dependências de todas as partes e gates de fase preservados; nenhum IMP L.
- Protocolo operacional: 62 fixtures TCP v2 independentes (19 tipos), 16 UDP OTT1 intactas face à base; arquivos TCP v1 retirados por decisão explícita Q-C-19.
- Fixtures verificadas: 78; XML CORE analisáveis: 3 (sem execução).
- Referências locais/âncoras verificadas: 5677.
- Erros encontrados: 10.

## Alcance

Validação estrutural/documental e de bytes de referência. Não executa Maven,
testes Java, rede entre processos, GUI, CORE ou submissão. Os 149 testes
continuam a ser evidência histórica, não resultado desta execução.
A validação não substitui a aprovação humana dos artefactos/tarefas; não executa bolts.

## Erros

- IMP-020: criterion absent from ADD
- IMP-020: criterion absent from ADD
- IMP-020: criterion absent from ADD
- IMP-020: criterion absent from ADD
- 003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa: missing source acceptance criterion
- 012-video: missing or misordered execution stages
- 027-video: blocks flag mismatch
- /home/luis/ESR/ESR---TP2/.specsmd/aidlc/skills/inception/bolt-plan.md: unclosed code fence
- /home/luis/ESR/ESR---TP2/.specsmd/aidlc/skills/operations/deploy.md: unclosed code fence
- .specsmd/aidlc/templates/construction/bolt-types/ddd-construction-bolt.md: missing target bolts/001-auth-service/adr-001-jwt-auth.md
