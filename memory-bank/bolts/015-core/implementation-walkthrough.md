---
stage: implement
bolt: "015-core"
implementation: "IMP-026"
status: approved
created: "2026-12-08T10:17:10Z"
---
# IMP-026 — Implement de V-026-A aprovado

Luis aprovou Implement, incluindo a extensão D22, e autorizou Test em 8 de dezembro de 2026.

## Extensão V-035/D22 — Implement para revisão

Luis aprovou Implement de A1–A6 e o âmbito da extensão. A dependência da versão integrada de IMP-036 e o novo critério ficaram registados no ADD, no bolt e na rastreabilidade antes da alteração dos auxiliares. Conferi a ancestralidade da versão revista de IMP-036 e a presença de `DiscoveryAccepted` e `RepairStarted` no JAR aprovado. Os casos A1–A6 conservam o manifesto, os critérios e os resultados anteriores. [ADD](../../../add.md#imp-026) · [Verificação de versão](../../../experiments/construction/015-core/implement-d22-01/verification.json)

- [x] [Perfil D22](../../../experiments/scenario-2/config/d22/manifest.json) para cinco JVMs OTT com R1 em trânsito IP. A carga offline das cinco configurações passou no próprio JAR em JDK21. O preflight em CORE 9.2.1 confirmou 18 sondagens IP direcionais, incluindo S↔C1, o volume e uma janela Swing real em C1. A sessão de preflight foi removida. [Prova do JAR](../../../experiments/construction/015-core/implement-d22-01/jar-contract-01.log) · [Percursos IP](../../../experiments/construction/015-core/implement-d22-01/preflight-real/ip-paths.json) · [Remoção](../../../experiments/construction/015-core/implement-d22-01/preflight-real/close-observed.json)
- [x] [Coletor separado](../../../experiments/scenario-2/failures/collect-d22.py) e [oráculos de correlação](../../../experiments/scenario-2/failures/d22_events.py). A segunda JVM é protegida até os dois extremos evidenciarem aprendizagem do alvo pela sessão sobrevivente em 12 s. O TTL continua ancorado à consulta original e o coletor verifica o limite antes do sinal. A prova de retoma exige um único tuplo TCP visto nos dois sentidos, frames completos de S e avanço de apresentação com a intenção e a época originais na janela de 30 s. [Protocolo e manual](../../../experiments/scenario-2/failures/d22.md)
- [x] Passaram 13 controlos de D22, 16 de A1–A6 e 52 herdados. Os negativos cobrem lista vazia, um só extremo, sessão errada, reparação precoce, TTL expirado e ligação duplicada. A prova de contrato usou eventos formatados pelo próprio JAR. [D22](../../../experiments/construction/015-core/implement-d22-01/offline-d22-final.log) · [A1–A6](../../../experiments/construction/015-core/implement-d22-01/offline-a1-a6.log) · [Herdados](../../../experiments/construction/015-core/implement-d22-01/offline-inherited.log)

O preflight da extensão terminou antes dos cortes. Após revisão de Implement, Test executa 18 repetições de A1–A6 e três do subensaio D22 no CORE, com evidência separada e manual de Luis antes da aprovação de Test. G-CORE, revisão de Waheed e integração continuam pendentes.

## Implement original de A1–A6 — aprovado

## Resumo

O cenário 2 tem perfis próprios, um manifesto fixado e um coletor para os seis casos aprovados. O preflight em CORE real confirmou os percursos IP, o volume, o JDK 21 gráfico e a abertura de janelas Swing em C1 e C2. V-026-A consolidado, a aprovação de G-CORE e o manual pessoal aguardam a etapa Test.

## Trabalho realizado

- [x] [Perfis e manifesto](../../../experiments/scenario-2/config/manifest.json) para Servidor, Router1/2/3 e Cliente1/2. BOOT partilha o namespace de S. Mantiveram-se o XML, o JAR aprovado, os conteúdos A/B e a topologia IP existente.
- [x] [Montagem e preflight](../../../experiments/scenario-2/failures/prepare-core.py) em pasta e sessão próprias, com hashes, endereços, identidades de namespace, percursos IP e prova gráfica nos dois clientes.
- [x] [Coletor](../../../experiments/scenario-2/failures/collect.py), [aplicação e reposição das falhas](../../../experiments/scenario-2/failures/faults.py) e [oráculos](../../../experiments/scenario-2/failures/oracles.py). Guardam os instantes, PCAPs, sessões, tempos, contadores e a prova de cleanup. As regras e os enlaces limitam-se à sessão nova e aos endpoints do caso.
- [x] [Protocolo e roteiro humano](../../../experiments/scenario-2/failures/README.md) com os seis casos, três repetições independentes por condição e as janelas aprovadas. A intervenção ocorre apenas no ensaio técnico ou na sua repetição manual. A apresentação mantém a operação normal.

## Preflight real e controlos

O CORE 9.2.1 disponibilizou seis namespaces distintos e 26 percursos direcionais responderam a `ping` com endereço de origem explícito, acompanhados por `ip route get`. O volume tinha cerca de 52 GiB livres na medição. O auxiliar reutilizou, a partir do host, o JDK 21.0.13.1 completo e a biblioteca `libXtst.so.6`, verificando os mesmos hashes dos componentes usados no cenário 1. Os dois probes abriram janelas Swing reais. O `nft` respondeu no namespace de C1. A sessão de preflight foi removida e a lista posterior ficou vazia. [Percursos IP](../../../experiments/construction/015-core/implement-01/preflight-01/ip-paths.json) · [Volume e versões](../../../experiments/construction/015-core/implement-01/preflight-01/preflight.json) · [Swing C1](../../../experiments/construction/015-core/implement-01/preflight-01/C1-swing.log) · [Swing C2](../../../experiments/construction/015-core/implement-01/preflight-01/C2-swing.log) · [Remoção](../../../experiments/construction/015-core/implement-01/preflight-01/close-observed.json)

Passaram 16 controlos offline de V-026-A e os 52 testes herdados do coletor e analisador. Os controlos cobrem os seis casos, recusa de identidade de Play substituída, distinção de reconvergência IP, bloqueios TCP e UDP específicos, contadores, validação de épocas/tuplos e classificação de fragmentos incompletos e duplicados. O JAR mantém a regressão de referência de 1740 testes JDK21 do cenário 1. [Novos controlos](../../../experiments/construction/015-core/implement-01/offline-oracles-final-02.log) · [Controlos herdados](../../../experiments/construction/015-core/implement-01/inherited-oracles.log) · [Regressão de referência](../../../experiments/construction/029-core/cache-refresh-correction-01/verify/maven.log)

## Ensaio técnico de fumo A6

`smoke-A6-05` passou em CORE real. C1 confirmou Stop e recebeu zero datagramas no intervalo seguinte de 30 s. C2 apresentou mais 274 frames com a mesma intenção e época. A diferença de C1 em relação ao último snapshot pré-Stop foi de um frame apresentado. A amostragem situa este avanço entre o último snapshot e o fim da janela. As duas capturas tiveram zero drops registados. As sete JVMs terminaram com código zero, os portos ficaram livres e a sessão foi removida. A execução é evidência técnica de A6. As demais repetições permanecem pendentes. [Análise](../../../experiments/construction/015-core/implement-01/smoke-A6-05/run/analysis.json) · [Cleanup](../../../experiments/construction/015-core/implement-01/smoke-A6-05/run/cleanup.json) · [Sessão removida](../../../experiments/construction/015-core/implement-01/smoke-A6-05/close-observed.json)

## Negativos preservados

| Execução | Resultado e efeito |
| --- | --- |
| [A6-01](../../../experiments/construction/015-core/implement-01/smoke-A6-01/run/analysis.json) | O auxiliar esperava o PID logo após `READY`. BOOT escreveu `STARTED` com o PID a seguir. A prontidão do auxiliar passou a aguardar ambos, com o mesmo limite de 20 s. |
| [A6-02](../../../experiments/construction/015-core/implement-01/smoke-A6-02/run/analysis.json) | O último snapshot de seleção estava `UNAVAILABLE` enquanto os dois clientes permaneciam `PLAYING` com autoridade válida. O auxiliar passou a distinguir a seleção do percurso UDP observado e das sessões ativas. |
| [A6-03](../../../experiments/construction/015-core/implement-01/smoke-A6-03/run/analysis.json) | A escolha do parent parou antes de Stop. A análise posterior encontrou frames completos de R2 e R3 na janela curta. A6 passou a exigir fontes com sessão ativa e a conservar a prova de continuidade de C2 após Stop. A unicidade mantém-se nos casos que selecionam um parent para a falha. [Correlação da captura](../../../experiments/construction/015-core/implement-01/smoke-A6-03-correlation.json) |
| [A6-04](../../../experiments/construction/015-core/implement-01/smoke-A6-04.log) | Um erro de indentação impediu o arranque do coletor. Foi corrigido no auxiliar. A montagem passou a validar a sintaxe de todos os scripts antes de abrir uma sessão. |

Foram conferidos 226 ficheiros das execuções, mantendo as cópias de código dos auxiliares usadas onde a versão difere da atual. [Auditoria de preservação](../../../experiments/construction/015-core/implement-01/preservation.json)

## Estado e limites

Este checkpoint de A1–A6 foi aprovado por Luis. A série técnica completa, G-CORE e o manual de Luis aguardam execução e aceitação em Test. O fecho de IMP-026 exige revisão de Waheed e integração. TASK-026 só pode fechar após V-026-B no 030-core.
