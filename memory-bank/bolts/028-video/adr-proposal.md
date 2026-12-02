---
stage: plan
bolt: "028-video"
status: accepted
accepted_at: "2026-12-02T15:01:49Z"
created: "2026-12-02T14:46:06Z"
---

**Aprovado pelo utilizador em 2026-12-02T15:01:49Z. Texto da proposta histórica preservado abaixo; apenas Implement autorizado nos oito caminhos, após incorporação no ADD. LOCAL-01/TASK-020 permanecem abertas.**

# ADR-036 — proposta local: composição do consumidor com o owner e dados autorizados

**Não aprovada nem incorporada no catálogo normativo.** Resolve Q-C-57/58 apenas
se o utilizador aceitar o [Plan](implementation-plan.md). Não cria uma etapa
ADR adicional no tipo simple-construction-bolt nem autoriza Implement.

## Contexto e drivers

INT-001/002,REQ-007/012/013/015/016/023; ADR-006/008/020/024. Os componentes
entregues estão separados por fronteiras explícitas. V-024 exige composição
real; o allowlist atual não inclui as pontes em OverlayNode/RoutingService.
Cancel é assíncrono sem prova de retirada; UUID+bytes não transporta a confirmação
que autorizou o datagrama. A biblioteca do player/assembler não oferece ligação
à App ou scheduler. [Inspeção das fontes](../../../experiments/construction/028-video/plan-01/api-inspection.json).

## Decisão proposta para aprovação

Aprovar os oito caminhos de Q-C-57 B. Comandos e notificações de consumidor no
owner existente; admissão local efetiva separada de ACK upstream e retirada
confirmada após remoção/publicação. Grant opaco emitido pelo owner, snapshot
atómico grant/forwarding e envelope imutável de entrega local. Preservar Snapshot
4/5/6 e APIs anteriores. Uma composição ClientRuntime separada, limitada e
serializada, com prazo/tick e fecho global, sem novo owner de routing.
Nenhum wire/configuração/POM/dependência nova; não reabrir bibliotecas aprovadas.

## Alternativas e consequências

Manter três caminhos não entrega o objetivo com as APIs atuais. Polling de
snapshots/tickets, reflexão, owner paralelo e cancel void tratado como ACK
não são soluções aceites. Alterar apenas App/OverlayNode/routing deixa a entrega
local sem autorização capturada; por isso propõe-se também StreamForwarder.
Uma classe auxiliar grande dentro da App contrariaria CODESTYLE; nova classe
com teste determinístico evita misturar coordenação com CLI e justifica os
outros dois caminhos. A alternativa exige aprovação antes de alterar código.

As novas APIs aumentam a superfície de compatibilidade e as corridas possíveis.
Conter por contrato, filas/quotas existentes, listener limitado, eventos imutáveis,
watermark por época, testes de legado e negativos preservados. Falha exclusiva
UDP com TCP saudável continua limitação ADR-025, sem watchdog/rerouting novo.

## Validação e incorporação futura

V-024/I01–I24 no Plan; regressão JDK21, G-GUI pessoal antes da aprovação Test,
Waheed e integração para DONE. Nenhum desses resultados é declarado aqui.
Depois de aprovação: incorporar decisão/allowlist no ADD e índices derivados,
mantendo validador intacto e IDs/cobertura coerentes, antes de Java. Se o âmbito
aprovado for diferente, ajustar a proposta em vez de ampliar silenciosamente.

## Q-C-60 aprovada — revisão antes de código (2026-12-02T21:46:30Z)

Q-C-60 aceita: CatalogPolicy.REQUIRE_CATALOG conserva construtores/factories e testes legados. O modo integrado explícito TRUST_CONFIRMED_CONTEXT mantém reprodução já admitida/confirmada apenas com ClientGrant atual,confirmação,Session/época/path e lease válidos. Catálogo continua obrigatório para novas seleções;perda de catálogo isolada não revoga autoridade válida,não cria Play,intenção,T/A nem prolonga lease/reinicia watermark. Revogação real,Stop,substituição deSession/época/path e fecho continuam efetivos. O adapter revalida antes de ofertas e por prazo. Diagnóstico video aditivo authorityValid/clientDetail,limitado e sem nova fila/thread. Auxiliar confirma resposta exata ao Play:requested=false não esperaPLAYING;recusa,evidência posterior de elegibilidade e ativação no prazo são estados distintos,sem inventar causa atómica. Uma só data-limite20s e consultas150ms;diagnóstico secundário não substitui recusa. Nenhuma aprovação Test/I23/G-GUI,LOCAL-01,Waheed,integração ou causa R17/recusa inferida.

Âmbito10→13:StreamingClient.java,VideoPlayer.java eclient/VideoPlayerTest.java
acrescentados exclusivamente. Apenas patcheslibrary-contract.patch/auxiliary.patch
de test-diagnosis-01/proposal. RevisãoADR-036/ADD/Design/contratos/índices
formalizada antes da aplicação. Histórico preservado;somente Implement.
