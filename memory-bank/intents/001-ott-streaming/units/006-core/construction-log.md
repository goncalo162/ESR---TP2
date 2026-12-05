# Construction — 006-core

- **2026-12-03T16:40:43Z** — `014-core` iniciado em Plan. O âmbito de IMP-024 é a preparação do cenário 1.
- Plan de `014-core` preparado para revisão, com modo de apresentação no canvas e nos terminais CORE. O atraso de `030-core` e o roteiro de `032-entrega` ficaram como notas para as etapas futuras. A extensão CORE de V-035 em `015-core` foi apresentada como proposta. Nenhum ensaio CORE foi executado nesta etapa.
- **2026-12-03T16:47:46Z** — Plan de `014-core` revisto e reapresentado. O roteiro do `032-entrega` acompanha o arranque e a operação normal, com logs de observação. O `030-core` mantém a alteração de atraso como ensaio técnico. A ampliação proposta para `015-core` fica como ensaio técnico separado de V-026-A.
- **2026-12-03T16:51:44Z** — O utilizador aprovou o Plan revisto de `014-core` e autorizou apenas Implement. V-025-A, G-CORE e G-GUI aguardam a sessão real.
- **2026-12-03T16:55:59Z** — Implement de `014-core` reapresentado. Cinco perfis aceites pelo JAR fixado em JDK21, 13 hashes conferidos e filtro de apresentação verificado. V-025-A, G-CORE e G-GUI aguardam Test em CORE real.
- **2026-12-03T17:01:20Z** — O utilizador aprovou Implement de `014-core`, incluindo os cinco comandos de arranque corrigidos, e autorizou apenas Test. A aprovação de Test depende da observação pessoal em CORE.
- **2026-12-03T17:09:22Z** — CORE 1 com cenário 1. O ensaio automático registou preflight, cinco JVMs READY, frames em duas janelas X11 e cinco pares de códigos de saída zero. A sessão mantém uma nova execução interativa para a observação de Luis. V-025-A, G-CORE e G-GUI aguardam confirmação pessoal. [Resultados](../../../../bolts/014-core/test-walkthrough.md)
- **2026-12-03T17:17:54Z** — Luis confirmou o ensaio pessoal positivo e revisto e autorizou o fecho de Test e do bolt. V-025-A, G-CORE e G-GUI aceites. Cinco saídas Java/awk zero. A primeira recusa de Play em C1 ficou registada, com causa desconhecida. [Confirmação e resultados](../../../../bolts/014-core/test-walkthrough.md)
- **2026-12-03T17:20:25Z** — `014-core` concluído após integração local da versão revista `bb5e684` e confirmação de 69 hashes. IMP-024 DONE. TASK-025 continua em curso, com V-025-B no 029-core. [Fecho](../../../../bolts/014-core/closure-walkthrough.md)

## 2026-12-05T15:41:31Z —029-core/IMP-025 iniciado apenas emPlan

Base8f88fd2a7179ad818198c94b1f7ece722c5bbaeb,main limpo antes de escrever.
Dependências014/028 e unidade005 concluídas. Plano proposto com allowlist,
B01–B12,janelas/Stops/poda,PCAPs direcionais,contadores,fontes,limites,manual e
Denji previsto. [Plan](../../../../bolts/029-core/implementation-plan.md).
12payloads do manifesto conferidos:10sources originais presentes e2media A/B
transitórios ausentes;equivalentes completos nos recursos porSHA conferidos.
Histórico reportava13ficheiros incluindo controlo;nenhuma medição atual daí inferida.
LOCAL01/02 para aprovação. Só validação documental/preservação,nãoV-025-B.
G-CORE,manual,revisão final e integração pendentes. TASK-025 IN PROGRESS;
stages_completed vazio,sem Implement,sessão,Java/topologia/infraestrutura,
staging,commits,push ou outroIMP.

## 2026-12-05T16:37:16Z —029-core/IMP-025 Implement para revisão

Aprovação explícita dePlan/LOCAL01/02:3repetições,60s,metaoperacional7s,nãoSLA.
Ferramentas offline na allowlist,parserindependente,PCAPs direcionais,chaves/bytes,
contadoresPCAP corroboradosporvideo real.49 testes offline passaram;negativos
28/2falhas,43/1falha+1erro e43/1falha preservados. Correções de pipe/PID não
reabremJava;recusa de prova física sem/proc é explícita.
Docker desktop-linux falha por socket ausente,runtime temporário antigo ausente.
Prova afetada interrompida antes de iniciarCORE/JVM/captura. Nenhuma instalação
ou infraestrutura nova. Manual preparado,não executado;metrics.csv só cabeçalho.
[Implement](../../../../bolts/029-core/implementation-walkthrough.md) pendente
de revisão/aceitação. G-CORE/V-025-B,manual humano,Test,Denji e integração pendentes.
ConferirA+B antes de fecharTASK-025;sem staging,commits,push,uploads ou fecho.
