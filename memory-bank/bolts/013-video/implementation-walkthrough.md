---
stage: implement
bolt: "013-video"
status: complete
accepted_at: "2026-12-01T14:39:29Z"
created: "2026-12-01T13:32:43Z"
updated: "2026-12-01T14:32:45Z"
---
**Implement aprovado pelo utilizador, incluindo a correção Q-C-56/U12/U17. Apenas Test autorizado em 2026-12-01T14:39:29Z. O texto abaixo conserva o checkpoint anterior à aprovação.**

# IMP-022 — Implement para revisão

Plan, Q-C-55 alternativa A e Q-C-56 aprovados; apenas Implement autorizado.
Presenter, decoder JPEG e vista Swing implementados nos três caminhos do ADD.
Portas de controlo/contexto explícitas; nenhuma composição App/UDP/assembler/tick
foi acrescentada. UNWIRED é recusa, sem subscrição ou streaming operacional.

**Implement permanece pendente após correção de Q-C-56/U12/U17.**
[Diagnóstico e correção](../../../experiments/construction/013-video/implement-cleanup-01/diagnosis-and-fix.json),
[negativo reproduzido](../../../experiments/construction/013-video/implement-cleanup-01/negative-01/result.json),
[foco atual34/34](../../../experiments/construction/013-video/implement-cleanup-01/focused-01/result.json)
e [regressão atual1686/0/0/0](../../../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json).
Nenhum relatório anterior foi reescrito. U20/manual gráfico/G-GUI continuam
pendentes; sem Test, fecho, commits, push ou outro IMP.

## Structure Overview

O presenter conserva uma seleção desejada, uma intenção admitida e uma operação
de controlo pendente. Troca de stream espera retirada confirmada da anterior;
cancelamento solicitado não é confirmação. Pedidos e callbacks correlacionam
operação, token e geração; contexto de frames só nasce após confirmação confiada
do chamador e admissão. Época/revisão antigas são inertes e mesma época conserva
watermark. Catálogo não é autorização de forwarding.

Um worker físico de decode serve todas as gerações. Mailboxes de último frame
comprimido/pronto e um único despacho EDT limitam acumulação; decode e espera
de término ficam fora do EDT. O EDT apresenta imagem pronta, respeita identidade
da seleção e possui a imagem exibida. A vista mostra catálogo por UUID, título
literal, indisponibilidade, play/stop e fecho; não cria nó/transporte/scheduler.

## Completed Work

- [x] `Projeto/src/main/java/pt/uminho/esr/ott/client/StreamingClient.java` —
  intenção/retirada por portas, contexto confiado, fila limitada de imagem,
  decoder com guardas e cleanup, diagnósticos e orçamento global de shutdown.
- [x] `Projeto/src/main/java/pt/uminho/esr/ott/client/VideoPlayer.java` —
  vista Swing no EDT, catálogo/seleção/stop, imagem pronta, feedback explícito
  de UNWIRED e diagnóstico sem sucesso gráfico em headless.
- [x] `Projeto/src/test/java/pt/uminho/esr/ott/client/VideoPlayerTest.java` —
  34 oráculos automáticos U01–U19, controlos de worker/EDT/portas e JPEGs
  independentes; sem modificar testes históricos.

## Key Decisions

- Retirada efetiva é resultado explícito da porta. Recusa, callback inválido
  ou adaptador que lança erro não libertam falsamente intenção/reserva física.
  Uma notificação confiada de owner parado exige que esse owner tenha removido
  efetivamente todas as intenções; não é chamada para fabricar sucesso real.
- Contexto opaco está vinculado ao cliente/seleção, UUID, época e revisão.
  É revalidado na oferta, decode e publicação. Resultados antigos após stop,
  troca ou revogação são descartados, sem os mostrar como stream nova.
- JPEG comprimido respeita cap OTT1; scanner valida marcadores/dimensões antes
  da alocação do raster. Limites4096/lado,4194304pixels e16777216bytes por
  raster compatíveis com os metadados dos quatro conteúdos aprovados. Destino
  e parâmetros do reader são explícitos; nulo/distinto é falha e limpa recursos.
  Isto não limita a memória total de plugins/decoder/JVM.
- Cancelamento lógico não cria outro worker nem liberta o decode em curso.
  Fecho completo exige worker fisicamente terminado, intenção retirada,
  mailboxes vazios e retorno bem-sucedido da vista ao pedido de fecho. Timeout
  preserva o erro/recursos pendentes; não anuncia cleanup por Future cancelado.
- Reservas de imagem limitam referências possuídas, não as cópias que terceiros
  decidam reter. A imagem exibida só é libertada no EDT após substituição.
- CODESTYLE.md consultado; sem dependências, configuração, protocolo ou tipos
  Java adicionais fora dos três caminhos. Tipos pequenos de contrato/estado
  permanecem aninhados. Nenhuma fundação foi alterada por inferência.

## Validation

- [x] Compilação JDK21 inicial concluída.
- [x] Focos sucessivos preservados:23 testes/1 falha inicial de oráculo,
  30/30 e31/31 após reforço de shutdown. Revisão atual: negativo3 testes/2 falhas
  de cleanup e controlo positivo aprovado; foco34/34 após a correção.
- [x] [Regressão final JDK21](../../../experiments/construction/013-video/implement-cleanup-01/regression-01/result.json):
  clean verify1686/0/0/0,29XML, BUILD SUCCESS. Diferença+34 sobre1652 históricos;
  todas as fontes/asserções/prazos históricos mantidos.
- [x] [U01–U20 atuais](../../../experiments/construction/013-video/implement-cleanup-01/U01-U20-results.json):
  U01–U19 aprovados pelos34 oráculos; uso real do EDT e decoder ImageIO em modo
  headless não é prova de uma janela.
- [ ] U20/manual pessoal gráfico e G-GUI — não executados; pendentes para Test.
- [ ] V-023 consolidado/aceitação Test, revisão final Fillmore e integração.

O JAR guardado com a regressão é artefacto incidental de Implement; não é
release Test aprovada. Não houve nova leitura integral dos quatro conteúdos
nem prova de reprodução visual nesta etapa. Roteiro futuro deve usar os
conteúdos/hashes aprovados, janela real, seleção/stop/fecho e operador pessoal;
identificar as portas controladas do ensaio e não alegar rede integrada.

## Deviations from Plan

Nenhuma ampliação de âmbito ou mudança de Q-C-55 A/Q-C-56. Foi concretizada a
confirmação de fecho da vista como parte da prova de recursos, após negativo
determinístico: sem essa confirmação o presenter podia declarar cleanup apesar
de erro da vista no fecho. Correção e oráculo mantidos nos caminhos autorizados.

## Correção de Q-C-56/U12/U17 — falha inesperada de cleanup

O teste determinístico no presenter admitiu/confirmou seleção, provocou
IOException na leitura e RuntimeException/Error no dispose. Antes da correção,
a falha de cleanup ficava suprimida na DecodeException e a classificação
superficial tratava-a como INVALID_JPEG recuperável. O cliente permanecia
WAITING, sem primário/secundário consultáveis, e aceitava nova oferta/decode.
O negativo dos dois tipos e o controlo positivo estão preservados com fontes,
log e XML próprios. Não se alterou a expectativa para obter verde.

A correção propaga explicitamente uma falha de cleanup por decode, limitada a
uma referência. A leitura continua a produzir a mesma falha tipada/cadeia de
causa, sem substituir a primária pelo erro de cleanup. No presenter, recuperação
por JPEG inválido exige cleanup bem-sucedido; caso contrário entra FAILED,
retém a causa IOException original e expõe o objeto RuntimeException/Error em
secondaryFailure, além da supressão já preservada. Nova oferta e novo decode
são recusados. Sem autosupressão ou nova reserva/worker/porta pública.

O controlo positivo confirma IOException com cleanup bem-sucedido: INVALID_JPEG
recuperável, contexto utilizável e frame válido seguinte apresentado. Os31
corpos de testes anteriores estão intactos; três oráculos acrescentados. Só
StreamingClient.java e VideoPlayerTest.java mudaram nesta revisão; VideoPlayer.java,
contratos emprestados, quotas, configuração, protocolo e todos os históricos
mantêm os mesmos bytes. Correção dentro dos caminhos já autorizados.

## Dependencies Added

Nenhuma dependência adicionada. JDK21, Swing/ImageIO e JUnit existentes.

## Developer Notes

O primeiro U10 tinha valor esperado37 incorreto para um pixel cuja fixture
independente regista0. Negativo/inputs preservados; o oráculo foi corrigido para
igualdade exata com0, sem alargar tolerância ou tocar em testes anteriores.

O negativo de fecho da vista também foi preservado, com fonte/log/XML anteriores.
A primeira regressão já estava verde1682/0/0/0; foi repetida porque o novo
oráculo expôs uma falha concreta e a correção acrescentou o31.º teste. Não se
repetiu simplesmente para obter verde. Todos os resultados novos ficam separados.

Metadados Maven versionados regenerados foram guardados e repostos aos bytes
de entrada. Nenhuma remoção de ficheiro/teste, alteração de prazo ou de fundação.
Originais/negativos e limitações de IMP-021 mantidos; R17 inicial continua sem
causa estabelecida, sem inferência causal a partir da regressão verde.

Implement para revisão; current_stage=implement, só Plan em stages_completed,
completed=null. História005 ainda planned, TASK-023/unidade/fase em progresso.
Sem avanço a Test, fecho, commits, push ou início de outro IMP nesta autorização.
Composição App/UDP/assembler/tick reservada a IMP-023, com conferência prévia
dos contratos e âmbito. G-GUI existente/manual humano antes de aprovar Test;
Fillmore e integração continuam obrigatórios para DONE, sem novo gate externo.
