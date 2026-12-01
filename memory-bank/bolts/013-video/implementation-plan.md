---
stage: plan
bolt: "013-video"
status: complete
accepted_at: "2026-12-01T12:55:27Z"
created: "2026-12-01T12:42:55Z"
---
**Plan, Q-C-55 alternativa A e Q-C-56 aprovados pelo utilizador em 2026-12-01T12:55:27Z. Apenas Implement autorizado nos três caminhos. O texto abaixo conserva a proposta histórica.**

# IMP-022 — catálogo e reprodução Swing: Plan para revisão

Seleção1 autoriza apenas Plan. Tipo simple-construction-bolt:
Plan→Implement→Test, com aprovação entre etapas. Nenhum Java/POM foi alterado;
não foram executados Maven, testes, player ou janela. Q-C-55/56 abaixo são
propostas, não decisões aprovadas. V-023/U01–U20 e G-GUI continuam por executar.

## Objetivo e entregáveis

Um cliente escolhe uma stream por UUID, observa disponibilidade, vê JPEGs
completos numa janela real e pode parar/fechar. Catálogo/seleção e imagem com
feedback explícito; rede e descodificação fora do EDT; trabalho/memória limitados
quando a GUI ou o decoder atrasam. Sem lógica de routing no player.

A implementação futura mantém os três caminhos do ADD:

- `Projeto/src/main/java/pt/uminho/esr/ott/client/StreamingClient.java`:
  presenter, intenção única, correlação das seleções/contextos e pipeline limitado.
- `Projeto/src/main/java/pt/uminho/esr/ott/client/VideoPlayer.java`:
  vista Swing, catálogo por UUID, play/stop, atualização e fecho no EDT.
- `Projeto/src/test/java/pt/uminho/esr/ott/client/VideoPlayerTest.java`:
  oráculos do presenter, decoder, sink e lifecycle, incluindo testes sem GUI.

Roteiro/evidências podem residir em `experiments/construction/013-video/`, sem
duplicar lógica de negócio ou criar uma demo. Não se autorizam novos helpers
Java fora destes caminhos: tipos públicos auxiliares pequenos podem ser
aninhados; uma necessidade de classes maiores exige proposta prévia de âmbito.
Aplicar [CODESTYLE.md](../../../docs/style/CODESTYLE.md) antes de qualquer código.

## Dependências reais e fronteira que precisa de decisão — Q-C-55

009-arvores/IMP-015 e027-video/IMP-021 estão complete e integrados. A prova de
IMP-021 cobre uma biblioteca autónoma, não composição com App/player/scheduler.
ADR-006/024 aceites mantêm JPEG independente, Swing e incremento limitado ao ADD.

[Inspeção local de APIs](../../../experiments/construction/013-video/plan-01/api-inspection.json), com fontes/hash/excertos:

1. StreamingClient.java e VideoPlayer.java existem, mas têm0bytes. Não há
   construtores/factories implementados nesses dois ficheiros para reutilizar.
2. RoutingService tem requestSubscription/retrySubscription e ticket com
   result/cancel. OverlayNode não os delega publicamente. Cancel marca flag e
   acorda o owner; retorno de cancel não é confirmação de remoção da intenção.
3. OttApplication responde NOT_IMPLEMENTED ao play; VideoRuntime passa uma
   LocalDeliveryPort que devolve false. Essa porta recebe UUID+datagrama,
   sem revisão de controlo/contexto confiado para o assembler.
4. FrameAssembler já exige contexto explícito, accept/advanceTime/nextDeadline.
   Não oferece scheduler ou subscrição; o novo player não deve inventar esses
   serviços ou um owner de routing paralelo.
5. Catálogo é projeção imutável, limitada e com validade. Seleção INACTIVE ou
   presença no catálogo não equivalem a forwarding confirmado nem ACK ativo.

**Alternativa A proposta:** entregar presenter/decoder/vista nos três caminhos,
com portas explícitas de controlo e frames completos. O futuro adaptador real,
datagramas→assembler, tick e ligação CLI/App pertencem a IMP-023, sujeitos à
conferência de APIs/âmbito desse incremento. Sem adaptador, a operação real
é recusada como UNWIRED; não declarar subscrição real ou streaming integrado.
A prova visual V-023 usa conteúdo JPEG real no novo player e identifica as
portas controladas de ensaio. A prova de rede/aplicação permanece V-024.

**Alternativa B:** se V-023 tiver de demonstrar já play/stop da aplicação OTT
atual com a árvore real, ampliar previamente o ADD e o allowlist para as pontes
necessárias em App/OverlayNode/routing e respetivos testes. O diff/contrato
concreto deve ser apresentado para autorização antes de qualquer alteração.
Não se presume que só acrescentar OttApplication resolva as pontes ausentes.

Esta separação não está aprovada pela simples seleção do bolt. A aprovação de
Plan deve resolver Q-C-55: biblioteca por portas com composição posterior, ou
proposta concreta de ampliação. Nenhuma alternativa foi implementada. Não
reduzir silenciosamente os critérios de seleção/stop a cliques sem efeito.

## Abordagem técnica proposta nos três caminhos

Portas e nomes abaixo são contratos novos propostos, não APIs existentes:

- **Controlo:** entrega catálogo/estado autoritativo e aceita intenção local
  identificada por UUID da stream, token do consumidor e operação. A aplicação
  mantém o owner real; callbacks não executam negócio de routing no EDT.
- **Seleção:** uma intenção admitida de cada vez. Play repetido na mesma
  seleção é idempotente, sem retry espontâneo ou segundo token. Troca A→B
  invalida imediatamente a apresentação A; só admite B depois de confirmar
  a retirada de A pelo contrato de controlo. Cancel void não satisfaz essa
  confirmação. Enquanto falta, mostrar STOPPING/WAITING, sem sucesso fictício.
- **Correlação:** geração local da seleção, UUID, época do servidor e revisão
  de contexto acompanham pedidos, resultados e imagens. Não ordenar UUIDs
  como gerações. Callback antigo não reabre nem pinta seleção nova; contador
  esgotado termina explicitamente, sem wrap.
- **Entrada de imagem:** recebe Frame completo/imóvel do assembler e contexto
  confiado do chamador. Confirmar seleção/contexto antes de reter, antes de
  decode, após decode e antes de apresentar no EDT. Não ligar ingress UDP
  diretamente à janela nem adivinhar época confiada a partir do datagrama.
- **Estado:** IDLE, WAITING, PLAYING, UNAVAILABLE, STOPPING, CLOSED e FAILED,
  com motivo limitado. PLAYING requer imagem válida efetivamente apresentada
  para a seleção atual; ticket SUCCESS sozinho não é prova de vídeo.
- **Épocas/caminhos:** época nova confiada permite reinício da sequência;
  mesma época preserva watermark apresentado. Revisão/caminho substituído
  retira resultados pendentes antigos, sem alterar políticas do assembler.
  Perda real de confirmação limpa imagem atual e mostra indisponibilidade.
- **Catálogo:** identidade UUID, título como texto, sem interpretar HTML;
  remoção/invalidação durante seleção produz estado explícito. Receber
  projeções autoritativas; nunca renovar validade por repetir snapshot antigo.
- **EDT:** só cria/altera componentes e apresenta imagem pronta. A atualização
  de estado/catálogo/imagem é coalescida; um runnable pendente no máximo,
  trabalho limitado por despacho, com revalidação e sem perder wakeup.

Não acrescentar polling para contornar acesso ao owner/notificações ausentes.
As portas devem representar resultados/cancelamento efetivos; se o adaptador
real não os puder cumprir, apresentar a lacuna antes de código de integração.
Preservar construtores/factories/projeções externos e tratamento fatal atuais.

## Limites, decoder e ownership propostos — Q-C-56

Uma reserva física de decode, partilhada entre todas as gerações; um único
worker pertencente ao cliente, sem executor/fila ilimitados. Um frame comprimido
pendente substituível, uma imagem pronta substituível, uma imagem apresentada;
um pedido de controlo físico pendente e uma intenção desejada coalescida.
Se uma operação não terminar, cancelamento lógico não cria outra reserva/thread.
Não acrescentar pacing, pause, seek, áudio, formatos ou configuração/protocolo.

O Frame recebido é imutável: reter referência limitada e obter bytes apenas no
worker; não clonar2MiB no EDT por cada oferta. Contabilizar o frame em decode,
o pendente e a cópia de bytes do decoder: até três payloads máximos retidos,
antes dos buffers privados do codec/consumidor. Entrada recusada não fica retida.

Proposta de guardas antes de alocar/descodificar:

- JPEG comprimido até ao cap existente OTT1 de2097152bytes; sem alterar codec.
- Dimensões positivas, cada lado até4096; produto exato em long até4194304pixels.
- Destino suportado e escolhido explicitamente até16777216bytes por raster;
  fonte/região/bandas/parâmetros do ImageReader compatíveis, sem destino livre.
- Cabeçalhos JPEG, dimensões, truncatura e componentes validados antes do
  destino; ImageIO.read sem controlo prévio não é a estratégia de admissão.
- No máximo três rasters possuídos em estados normais (decode, pronto, exibido).
  16MiB é limite por raster de destino, não memória total do decoder/JVM.
  Retorno nulo/distinto do reader é falha, com descarte de cada recurso distinto.

Compatibilidade documental dos quatro conteúdos já aprovados: A384×288,
B/C/D640×360. As guardas cobrem essas dimensões. Isto é conferência de
metadados, não nova descodificação nem prova GUI; hashes/contagens aprovados
continuam na evidência anterior, sem afirmar media lida nesta etapa.

Ownership transfere imagem pronta exclusivamente ao mailbox e depois ao EDT.
Substituição/stop/revogação descarta o recurso no seu owner; não fazer flush
concorrente de imagem ainda em pintura. Reader, input/cache e imagens rejeitadas
limpos uma vez por identidade; erro primário preservado, secundário limitado,
sem autosupressão. JPEG inválido é descarte observável recuperável; exceções
inesperadas/falha do executor não são convertidas em sucesso nem ocultadas.

Fechar janela equivale a stop/fecho do cliente: revogar contexto visual/portas,
retirar intenção via contrato, esvaziar mailboxes, pedir fim do worker e libertar
imagens. Não fechar OverlayNode/UDP emprestados. Pedir fecho é não bloqueante
no EDT; espera só fora do EDT, com orçamento global único do chamador e prova
de término físico. Deadline sem término físico mantém FAILED/cleanup pendente
e reserva ocupada; nunca anunciar shutdown completo por Future cancelado.

Headless/java.desktop ausente produzem diagnóstico explícito, sem sucesso GUI;
testes de presenter/decoder usam portas/scheduler controlados sem janela.
Não criar toolkit/janela no carregamento de classes em testes headless.

## Validação prevista — U01–U20 / V-023

Todos os casos abaixo estão **NÃO EXECUTADOS**. Usar controlos determinísticos
para callbacks/worker/EDT e JPEGs/vetores independentes; não sleeps para obter
verde, reflexão/Unsafe ou enfraquecimento de testes históricos.

| Caso | Oráculo planeado |
| --- | --- |
| U01 | Catálogo imutável por UUID, título literal, validade e remoção, sem confundir seleção com confirmação |
| U02 | Play duplicado cria uma só intenção/token, sem retry ou reservas adicionais |
| U03 | WAITING antes da imagem; confirmação sem imagem não anuncia PLAYING |
| U04 | A→B espera retirada confirmada de A; callbacks invertidos não admitem duas intenções |
| U05 | Stop antes/depois de ACK, cliques concorrentes e callback tardio não reabrem imagem/intenção |
| U06 | Fechar janela/cliente idempotente, intenção retirada e recursos emprestados preservados |
| U07 | Nova época reinicia; mesma época/rebind preserva watermark e exclui frame/revisão antigos |
| U08 | Stream retirada/UNAVAILABLE limpa imagem; recuperação autoritativa respeita seleção ainda válida |
| U09 | Headless é erro de GUI explícito, sem impedir oráculos do presenter/decoder |
| U10 | JPEG válido independente vira imagem identificável com dimensões/conteúdo esperados |
| U11 | JPEG truncado/corrompido, SOF excessivo, overflow e formato rejeitados antes de reserva insegura |
| U12 | Reader nulo/distinto, falhas checked/unchecked e cleanup secundário preservam erro primário |
| U13 | Rede/decoder bloqueados por controlo não bloqueiam EDT ou chamadas de oferta |
| U14 | Worker lento e trocas rápidas respeitam slots e reserva física única entre gerações |
| U15 | EDT lento só mantém último frame pronto e um runnable, sem wakeup perdido ou fila crescente |
| U16 | Resultado de decode/EDT antigo após stop/troca nunca é mostrado, incluindo corrida com publicação |
| U17 | Rejeição de executor/portas, UNWIRED, callback inválido e fatal não viram admissão/sucesso |
| U18 | Shutdown usa um orçamento global; timeout lógico não liberta reserva física nem mascara worker vivo |
| U19 | Recusa/retirada de controlo fica correlacionada; cancel void não é prova de retirada concluída |
| U20 | Manual gráfico pessoal com JPEG real das quatro fontes, seleção/stop/fecho e evidência visual; G-GUI |

Em Implement: testar incrementalmente os três caminhos e os contratos emprestados
pertinentes; preservar negativos/inputs. Regressão JDK21 antes de aceitação,
referência1652/0/0/0 de IMP-021, explicando o delta real. Em Test: clean verify
necessário à versão final, JAR/fontes por hash, consolidar U01–U20/V-023 e
preparar manual pessoal com runtime gráfico real. Headless não aprova U20/G-GUI.
Usar conteúdos aprovados/hashes, sem substituir prova visual por fixtures,
screenshots antigos ou dizer que o transporte foi integrado quando não foi.

## Critérios e checkpoint

- [ ] Player apresenta conteúdo identificável numa janela real; V-023 com prova.
- [ ] Seleção e stop cumprem uma intenção local com correlação/retirada verificáveis.
- [ ] Rede/decode não bloqueiam EDT; mailboxes/worker/recursos são limitados.
- [ ] Ausência de display, dados inválidos, recursos/falhas e shutdown são explícitos.
- [ ] V-023/U01–U20 executados e evidências reais ligadas no progresso.

Plan para aprovação e resolução Q-C-55/56, sem Implement/Test/commits/push.
G-GUI é o gate visual já existente no ADD; nenhum gate externo novo. Antes de
DONE: testes/regressão JDK21, manual humano aplicável/GUI antes de aprovar Test,
revisão final Fillmore e integração. TASK-024/IMP-023/PHASE-06/07 não iniciados.
Preservar remoções da demo, históricos, limitações de IMP-021 e R17 inicial sem
causa estabelecida; integração com métricas controladas não demonstra essa causa.
