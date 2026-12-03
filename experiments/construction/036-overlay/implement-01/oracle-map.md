# V-035/D01–D24 — mapa de prova em Implement

Isto identifica provas automáticas já executadas; **não** aprova Implement ou
consolida Test. Referência: Design§11. Os XML finais estão em
[regression-01](regression-01/result.json); todos os testes aqui nomeados passaram,
exceto a regressão global D24, com1736/1/0/0. Os 24 cenários completos, variações
de IDs/ordens e manual humano ainda precisam de consolidação em Test autorizado.

| D/M | Prova atual e limite |
| --- | --- |
|01| Discovery.D09_emptyExpiredOrUnlearnedCacheNeverCreatesConnections; Manager inicialização/close-before-start; sem candidate/dial fabricado. |
|02| Discovery.M02 initial single, negativo antes de produção e positivo focused-01/regression-01. |
|03| Discovery.M03 healthy3→2, resposta sem aprendizagem/cache vazia. |
|04| Manager.M04_M05_M06:3→2→1 em SERVER/RELAY/CLIENT, sobrevivente configurado, perdas de sessões reparadas confirmadas. |
|05| Mesmo teste entrega Closed repetido do Context retirado durante query atual; testes históricos de duplicação/substituição mantidos. |
|06| Mesmo teste NODE_LEAVE remoto; enableLearning usa EOF real no owner controlado; handshake incompatível sem ACTIVE não dá crédito (unitários). D11a App é a pendência Q-C-65. |
|07| Manager.M07:ordens perda/shutdown e tick já enfileirado, zero query/aceitação, terminação física. |
|08| Discovery.M08:relógio empatado não consulta; wrap entre perda e início; M16/contexto e Manager.M04 correlacionam query/SourceKey/perda. |
|09| D07e em NeighborManager configurado e OverlayRecovery.D16 reparado; geração/query/token/rejeição antigos preservam a consulta atual. M09_M12 com filtros/replay. |
|10| Discovery.M10 resposta depois do último Down é inerte; D03D05 aceita antes, retém até TTL original; Recovery seleciona em isolamento. |
|11| Discovery.M12 cancela ao voltar redundância, preserva cache, watermark e ticket; M11_M13 preserva físico de sessão substituída. |
|12| Discovery.M12 mesma SourceKey/nova perda: replay gen7 não renova, gen8 atual completa; contexto/query novos sem zerar watermark. |
|13| Discovery.M10/M11_M13 substituição/0→1 sem herdar autorização; D06 callbacks antigos preservados. |
|14| Discovery.D08 limites globais/lógicos/físicos, timeout/cooldown; M12 comprova que fecho lógico não liberta físico. Os mesmos limites/constantes permanecem. |
|15| Discovery.M03/D08 respostas diretas, omissão após retirada, sem hearsay; Recovery.D17 só adjacência confirmada é anunciada. |
|16| M16 evento correlacionado/imutável/≤63IDs/prefixo4096, snapshot inválido atómico; M09_M12 válido mas filtrado avança watermark; D06 MAX e DiscoveryCodecTest/MessageCodecTest preservados; observer fatal no Manager.M16. |
|17| M08 wrap; cache TTL/fronteiras/conflito128×4 em CandidateCacheTest; Discovery.D03D05/D08/D06/MAX; query/prazo existentes. |
|18| Discovery.D09 e Recovery.D07/D02 sem candidatos/isolamento; novo M10 sem resposta válida não cria crédito. Execução JVM com duas mortes sem intervalo não foi adicionada nesta etapa. |
|19| Recovery.M19 DNS suspenso até TTL exato, clock avança **sem tick** e0connect; negativo preservado. Rig Recovery.D15 prova original não se prolonga com refresh. Variantes de conflito/endpoint no callback DNS real não executadas individualmente. |
|20| Recovery.D15 lateNativeDial/expiredOriginalClaim sem dispatch de timer; corridas de confirmação/flush e desempate D09–D13 preservadas. |
|21| Discovery.D06/D10/M12 e Manager.D07e callbacks/query/tickets antigos; Recovery.D09 e D15 old callback preservam vencedor/prazo. |
|22| Losango TCP Discovery/Recovery/Monitor e App/JVMs reais I21_I22; barreira DiscoveryAccepted exige alvo e correlação; controloM22 falha para lista vazia/ausência/velho/perda errada. OrdemR1→R2 (e R3→R4); variantes inversas/IDs ficam por consolidar. |
|23| Grafo TCP assimétrico D04:aprendizagem em C entre mortes, admissão unilateral R1, sessãoS–R1 preservada. Não se executou permutação de IDs. |
|24| V-033/V-034:classes antigas, caps/codec/recuperação/reconexão incluídos no clean verify JDK21. **Global não verde**:único D11a App exige expectativa temporal fora do âmbito; propostaQ-C-65 não aplicada. |

Os processos App usam TCP v2 e UDP reais em localhost com quatro fixtures JPEG
pequenas identificadas em scope.txt. Não são os quatro binários completos nem
manual G-GUI/CORE; não repetir/reaprovar manuais históricos por inferência.
Logs/copias/hashes em [process-run-manifest](process-run-manifest.json).

R17 e recusa original sem causa exata estabelecida. Nenhum resultado destes
ensaios demonstra a causa dos negativos históricos. Manual humano, revisão final
e integração continuam obrigatórios, sem gate externo adicional.
