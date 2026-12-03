---
stage: implement
bolt: 014-core
created: "2026-12-03T16:55:59Z"
status: accepted
accepted: "2026-12-03T17:01:20Z"
---
# IMP-024 — Implement para revisão

O cenário 1 tem perfis para os cinco processos da aplicação normal, incluindo
BOOT como processo distinto no Servidor. O arranque e o fecho estão descritos no
[guia de sessão](../../../experiments/scenario-1/environment.md). O roteiro
mantém a topologia CORE visível, os terminais dos relays abertos e a janela do
cliente à vista durante o funcionamento normal.

## Estrutura e trabalho concluído

- [x] [Perfis](../../../experiments/scenario-1/config/manifest.json) para BOOT,
  S, R, C1 e C2, com topologia lógica simétrica e IPs do XML existente.
- [x] [Manifesto de integridade](../../../experiments/scenario-1/config/SHA256SUMS)
  para XML, perfis, filtro, JAR e os dois conteúdos aprovados da PHASE-05.
- [x] [Filtro de consola](../../../experiments/scenario-1/config/presentation.awk)
  opcional, só na vista de terminal. Resume Up/Down, omite sondas e renovação
  periódica e preserva respostas, mudanças de rota, recuperação e erros. O CLI
  continua a receber comandos diretamente pelo terminal.
- [x] [Guia de sessão](../../../experiments/scenario-1/environment.md) com mapa
  físico/lógico, staging por sessão, preflight, arranque normal, observação e fecho.

## Verificações de Implement

- Nesta máquina, JDK 21.0.13.1. Foi montada uma pasta temporária com a estrutura
  da sessão. As 13 entradas de SHA-256 conferiram, incluindo o JAR aprovado
  `67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81` e os vídeos A/B.
- O leitor `ConfigurationLoader.loadDeployment` desse JAR aceitou os cinco
  perfis localmente. Os endpoints, papéis, porto do bootstrap, arestas lógicas e
  dois UUID conferiram. Os IPs anunciados de cinco processos em quatro equipamentos
  correspondem às interfaces IPv4 do XML. Isto verifica configuração e mapa
  estático, com endereços e reachability em runtime ainda por observar.
- O filtro passou com GNU awk e mawk em oito linhas de logs reais já arquivados
  e sete entradas de controlo. Foram verificadas a supressão de manutenção, a
  passagem de erros e eventos relevantes, a entrega de `quit` pelo stdin e a
  propagação de uma saída 3 com `pipefail`. A validação usou um processo
  substituto só para o pipeline. `bash -n` do launcher existente passou.

## Dependências e checkpoint

O XML, o launcher, a imagem declarada, a App Java e o JAR aprovado são os
existentes. O guia distingue o Java 21 headless declarado no contentor de um
runtime com backend gráfico para os clientes. A janela real, os IPs/rotas na
sessão, o alcance TCP/UDP e a terminação dos processos ficam para V-025-A,
G-CORE e G-GUI. A proposta técnica adicional do 015-core fica pendente e separada
na documentação desse bolt. A prova de replicação V-025-B pertence ao 029-core.

O utilizador aprovou Implement, incluindo a correção dos cinco comandos de
arranque. A validação em sessão real pertence a Test. O fecho exige os critérios
comprovados, testes executados, revisão humana e integração.
