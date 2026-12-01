---
unit: "005-video"
bolt: "027-video"
stage: "model"
status: "complete"
created: "2026-11-30T16:16:23Z"
updated: "2026-11-30T16:32:38Z"
---
# IMP-021 — Model: reconstituição limitada de frames

**Model e Q-C-53/54 aprovados pelo utilizador em 2026-11-30T16:32:38Z; apenas Design autorizado.**
O texto abaixo conserva o snapshot histórico da etapa Model, anterior à aprovação.

**Proposta original para revisão, incluindo Q-C-53/54.** Apenas Model autorizado por
seleção da opção1. Não foram lidos, analisados ou alterados fontes de produção
ou testes. Nenhuma API real é presumida; não há implementação ou execução de
F01–F20/V-022. Model não aceite, current_stage=model, stages_completed=[].

## 1. Contexto delimitado e âmbito

Receber fragmentos OTT1 de uma receção admitida, reconstruir bytes completos
sob reordenação, limitar memória/tempo e oferecer frames em sequência crescente.
O resultado é um frame opaco: não certifica JPEG válido, descodificação, imagem
mostrada ou reprodução. Corrupção JPEG pertence a V-023. Não retransmitir,
reparar routing ou deduzir falha TCP a partir de silêncio UDP.

Fontes normativas: [IMP-021](../../../add.md#imp-021), ADR-002/006/016/018/024,
[TASK-022](../../../docs/tasks/PHASE-05/TASK-022.md),
[OTT1 e contratos](../../../docs/07-API-AND-INTERFACES.md),
[invariantes](../../../docs/06-DATA-MODEL.md) e
[V-022](../../../docs/09-TESTING-STRATEGY.md#v-022--reconstituir-frames-com-buffers-e-prazo-limitados).
Preservar owner/erros/validação de fronteiras de ADR-017/020/021 e a estratégia
de qualidade de ADR-026, sem dependências, CI ou limiar global novos.

Dois caminhos futuros, apenas após autorização de Implement:

1. `Projeto/src/main/java/pt/uminho/esr/ott/client/FrameAssembler.java`.
2. `Projeto/src/test/java/pt/uminho/esr/ott/client/FrameAssemblerTest.java`.

Sem StreamingClient/VideoPlayer/OttApplication, transporte, codec, configuração,
routing ou novos ficheiros Java. Integração com consumidor/player não fica
implicitamente autorizada por este Model. Se Design/ADR identificar necessidade
fora destes dois caminhos, apresentar impedimento e proposta antes de código.

Os metadados registam 009-arvores e 012-video complete. O relatório de 012
regista suíte JDK21 de1612 testes; isso é histórico, não execução deste bolt.
Não se reabre nem se inventa a resolução das limitações de fechos anteriores.
TASK-020 permanece em progresso segundo os registos atuais; este bolt não a fecha.

## 2. Vocabulário e identidade

| Termo / objeto de valor | Significado e invariantes |
|---|---|
| StreamId | UUID de conteúdo; títulos e época sozinhos não são chaves |
| Época de origem | sessionId OTT1 = serverEpoch; distingue arranques da fonte, não a conexão TCP do último relay |
| Contexto de receção | StreamId, época autorizada e identidade/revisão local da admissão; instalado por autoridade externa de controlo, nunca por datagrama |
| Chave de frame | (streamId, serverEpoch, frameSeq), dentro do contexto admitido |
| Metadados de frame | frameSeq, mediaTimeUs, frameLength, fragmentCount; constantes durante a montagem |
| Identidade de fragmento | Chave de frame + fragmentIndex; mesmo índice com bytes diferentes é conflito, não duplicado equivalente |
| Prazo de montagem | Intervalo monotónico desde o primeiro fragmento válido admitido; nenhuma repetição o renova |
| Frame completo | Todos os índices presentes e soma exata de bytes; continua a ocupar uma das C posições enquanto aguarda saída |
| Frame oferecido | Bytes disponibilizados à fronteira local de saída; não significa mostrado, descodificado ou enviado por UDP |
| Finalizado | Entregue/oferecido, expirado, expulso, contraditório, revogado ou ultrapassado; não pode reabrir a mesma chave na janela corrente |

Uma origem pode usar a mesma época em várias streams; cada stream conserva
buffers, sequência, deadline e histórico próprios. Um datagrama de outro UUID
ou época não cria outra janela nem muda a identidade instalada.

## 3. Entidades e agregados

| Entidade / raiz | Estado possuído | Regras |
|---|---|---|
| JanelaDeRececao | Uma stream, um contexto atual, C montagens, ordenação, limites e resumo de finalizações | Raiz de agregado; alterações serializadas por uma autoridade do chamador, sem novo executor/owner criado aqui |
| MontagemDeFrame | Chave, metadados, primeiro instante, índices recebidos, bytes retidos e estado PARTIAL/READY | Índices únicos; não exceder comprimento reservado; READY só após cobertura e soma exatas |
| ProgressoDeSaida | Última sequência oferecida e decisões de descarte | Não confundir com último frame mostrado pelo player; nunca oferecer sequência menor ou igual na mesma época |
| JanelaDeFinalizacoes | Horizonte de512 sequências e estados terminais compactos | Sem payload ou objetos históricos por pacote; repetição de terminado não readmite montagem |
| DiagnosticoDeRececao | Causas finitas e contadores/snapshot imutável | Atribuição local; sem coleções de logs/erros por datagrama, sem crescimento de cardinalidade |

Cada instância possui uma janela de uma stream, não um mapa aberto de UUIDs
criado por ingress. O futuro compositor controla o número de instâncias para
streams admitidas. Não usar um máximo de8 por UUID arbitrário para alegar um
limite global quando o número de UUIDs poderia ser ilimitado.

## 4. Invariantes já normativas

1. OTT1: cabeçalho64, flags0, payload1..1136, datagrama até1200; frameLength
   1..2097152 e fragmentCount=ceil(frameLength/1136), até1847. Índice dentro
   da contagem; comprimento de cada fragmento corresponde à posição.
2. Validar limites/coerência antes de reservar ou copiar payload da montagem.
   A existência de um objeto conceptual de fragmento não dispensa esse contrato.
   O codec existente não é reimplementado nem alterado neste incremento.
3. `video.reassembly.max.frames` fornece C entre1 e8, default8;
   `video.reassembly.deadline.ms` fornece D entre1 e2147483647ms, default250ms.
   São parâmetros existentes, não chaves novas. Design/ADR conferirão acesso real.
4. Por janela, PARTIAL+READY nunca excede C. Cada frame reserva no máximo L
   bytes de payload; soma de reservas até C×2097152, default no máximo16MiB.
   Isto não limita toda a memória da JVM, nem inclui automaticamente cópias
   de entrada/saída, metadados e bitmap: Design deve contabilizá-los à parte.
5. Primeiro fragmento admitido ancora o prazo; índices novos ou duplicados,
   metadados tardios, pressão e retoma não prolongam esse prazo.
6. Completar exige todos os índices e soma exatamente frameLength. Não preencher
   buracos, concatenar por ordem de chegada, misturar contextos ou entregar parcial.
7. Byte arrays e resultados que saem do agregado não permitem alterar montagens
   posteriores; libertar buffers internos não depende de o consumidor guardar a cópia.
8. Dados não criam autorização, nova época ou lease; silêncio/perda de UDP não
   dispara recuperação de rota. mediaTimeUs não é relógio UTC nem referência
   para medir latência entre máquinas.
9. Fluxos de tempo/configuração são confiados ao chamador, separados do datagrama;
   não aceitar retrocesso de relógio como renovação de deadline. Concretização
   de aritmética/horizonte monotónico fica para Design, sem wrap de contadores.

## 5. Q-C-53 — proposta de ordenação, espera e pressão

**Por aprovar.** TASK-022 exige entrega ordenada e progresso após timeout,
mas não escolhe todos os desempates e descartes sob saturação.

Proposta recomendada:

1. Considerar as sequências conhecidas da janela por ordem crescente. Não
   esperar uma sequência nunca observada nem reservar buracos. Um cliente
   que entra a meio não começa a aguardar frame0.
2. Uma montagem READY pode aguardar atrás de uma PARTIAL de sequência menor.
   Quando a cabeça completa, expira ou é descartada, oferecer as READY
   consecutivas conhecidas em ordem crescente, no máximo C numa transição.
3. D é o teto de retenção de **cada** montagem, inclusive READY bloqueada.
   Em idade>=D, remover antes de admitir fragmentos/emitir; PARTIAL conta
   FRAME_TIMEOUT e READY bloqueada conta ORDER_WAIT_EXPIRED. Assim não se
   estende implicitamente o prazo do frame completo para esperar outro.
   Esta escolha pode perder um frame completo: é uma política proposta explícita.
4. Executar manutenção de tempo e drenagem elegível antes de decidir overflow.
   Se as C posições continuam ocupadas, admitir nova chave elegível expulsando
   a montagem com primeiro instante de admissão mais antigo; empate pela
   ordem local de admissão. READY também conta/é elegível para expulsão.
   Descarte é REASSEMBLY_OVERFLOW, dentro desta stream; Q-C-51 de egress não
   transfere uma política de perda cruzada para estas janelas independentes.
5. Uma tentativa de oferta consome a chave, mesmo que o sink recuse. Não
   repetir o frame por um duplicado tardio. Recusa é OUTPUT_REFUSED, não
   reprodução bem-sucedida. Sem fila interna adicional de frames já oferecidos.
6. Fixar a decisão terminal antes de expor bytes à saída. Reentrância não
   permite segundo oferecimento. Sink/relógio são portos conceptuais controláveis;
   comportamento fatal de callback inesperado será concretizado em Design.

Exemplo: frame10 PARTIAL aos0ms; frame11 READY aos10ms. Aos250ms,10 termina
por timeout e11 pode sair se ainda não atingiu o próprio prazo. Caso inverso:
11 começou aos0ms,10 chegou aos10ms e ainda está incompleto;11 READY expira
aos250ms em vez de manter bytes além do seu próprio prazo até260ms.

Uma alternativa de descartar antecipadamente o frame menor para salvar o
READY, ou entregar imediatamente o mais recente, muda a política de perda.
Não é aplicada silenciosamente; requer revisão desta proposta.

## 6. Q-C-54 — proposta de conflitos, finalização e contexto

**Por aprovar.** A identidade e o reset por época já são normativos;
propõe-se concretizar os casos de replay e fronteiras da receção:

1. Repetição equivalente de índice/metadados/bytes: ignorar; não reservar
   payload, alterar deadline, incrementar cobertura ou duplicar saída.
2. Metadados contraditórios na mesma chave, ou índice repetido com bytes
   diferentes: invalidar a montagem inteira e finalizar METADATA_CONFLICT
   ou PAYLOAD_CONFLICT. Não escolher bytes silenciosamente nem recriar a
   montagem pela próxima cópia da mesma chave. Não fazer TCP ERROR/rerouting.
3. Manter horizonte limitado de512 sequências, já previsto na receção OTT1.
   H é a maior sequência admitida; a janela vai de max(0,H−511) a H. Guardar
   apenas estado terminal compacto e as até C montagens. Abaixo da janela,
   rejeitar STALE_SEQUENCE; ao avançar H, descartar montagens que ficaram fora.
   Não guardar listas ilimitadas de frames/épocas/erros descartados.
4. Avançar H só após validar contexto e fragmento; entrada inválida ou de
   outra época não pode desalojar frames correntes. Entrada válida muito
   adiantada pode avançar o horizonte e descartar atrasados: risco explicitado,
   sem alegar autenticação criptográfica. A validação de origem fica a montante.
5. Mesma época, novo contexto local confirmado (troca de upstream, revogação/
   retoma): finalizar e limpar montagens antigas, mas preservar H, finalizações
   e progresso de saída dessa época. Não voltar a aceitar frame já oferecido
   porque mudou a conexão TCP. Eventos do token/revisão retirado são inertes.
6. Nova época instalada pela autoridade de controlo: limpar buffers e horizonte
   antigos; admitir sequência inicial da nova época. Datagramas sozinhos nunca
   instalam épocas. Tokens antigos não reinstalam contexto; não se inventa
   uma ordenação temporal entre UUIDs para decidir qual é a época mais nova.
7. close termina a instância, limpa todas as posições e recusa ingress/
   manutenção/ofertas posteriores. Não há threads, sockets ou persistência
   próprios propostos. Limpeza de memória não afirma fecho de transporte externo.

Comparações de sequência não presumem frameSeq+1 representável em Long.MAX_VALUE.
Não há wrap nem criação automática de época. Se o relógio/contexto ou um
callback quebra o contrato, conservar diagnóstico primário sem transformar
falha inesperada em perda ordinária; detalhes técnicos em Design/ADR.

## 7. Eventos e serviços de domínio

| Evento | Efeito observável |
|---|---|
| ContextoInstalado/Substituido | Autoridade fornece identidade corrente; reset ou preservação de horizonte conforme época |
| FragmentoAdmitido | Inicia montagem ou acrescenta índice único; reserva/cobertura limitadas |
| FragmentoRepetido | Sem cobertura, memória ou prazo adicionais |
| MontagemCompleta | PARTIAL→READY após soma/cobertura exatas; não prova JPEG decodificável |
| TempoAvancado | Expira montagens e liberta saída ordenada sem depender de receber outro pacote |
| FrameOferecido/Recusado | Decisão local única, sequência monotónica e contagem distinta de mostrado |
| FrameDescartado | Razão finita: timeout, espera, overflow, conflito, horizonte, contexto ou revogação |
| RececaoFechada/Falhou | Impede ofertas novas e elimina estado retido, preservando a primeira falha |

Serviços: admitir fragmento; validar coerência; avançar tempo; drenar frames
elegíveis; substituir/revogar contexto; fechar e projetar diagnóstico. Uma
entrada rejeitada não aumenta reservas/prazos; manutenção temporal legítima
pode, contudo, expirar montagens já existentes nessa mesma transição.

## 8. Portos conceptuais e fronteira de integração

- **Repositório de montagens:** até C chaves, reserva de bytes e busca por
  sequência/primeira admissão. Apenas memória volátil; não existe base de dados.
- **Resumo terminal:** horizonte512 de uma stream/época, sem payload histórico.
- **Relógio/evento de tempo:** referência monotónica injetável; prazo vence
  mesmo sem pacotes. O domínio expõe a necessidade de manutenção no próximo
  prazo. Design define quem chama essa manutenção, sem fingir timer já ligado.
- **Contexto de receção:** eventos confiados do compositor; autorização de
  origem/endpoint e confirmação de routing pertencem à fronteira anterior.
  Novo/antigo token discrimina callbacks; não se presume getter/listener real.
- **Saída de frame:** bytes e metadados imutáveis, admitidos/recusados de modo
  finito. Pode haver até C frames logicamente elegíveis numa transição;
  Design escolherá a forma de retorno/drain/sink sem fila ilimitada.
- **Diagnóstico:** snapshot de ocupação/reservas/READY/descartes/saída e razões
  finitas. Contadores monotónicos saturam com indicador explícito, não fazem wrap.

O teste de uma porta explícita não prova ligação de FrameAssembler ao
StreamForwarder, UDP, CLI ou player. Essa composição não está nestes dois
caminhos; conferir a fronteira em ADR e apresentar qualquer impedimento antes
de código. Não contornar com reflexão, polling ou outro owner de routing.
Também não se presume um scheduler existente: Design deve tornar explícito
o avanço de tempo/next deadline e a responsabilidade do chamador.

## 9. F01–F20 / V-022 — oráculos planeados

| Oráculo | Prova futura, ainda não executada |
|---|---|
| F01 | Permutações independentes dos fragmentos, incluindo último primeiro, recuperam exatamente os bytes e metadados |
| F02 | Um frame de1 fragmento e os limites de tamanho/último fragmento completam; inconsistências são rejeitadas antes de reservas |
| F03 | Duplicado equivalente antes/depois de completar não aumenta bytes, cobertura ou deadline, nem repete saída |
| F04 | Mesmo índice com bytes diferentes invalida chave; nova cópia não a recria |
| F05 | frameLength/count/mediaTimeUs contraditórios invalidam montagem; outra sequência continua |
| F06 | Faltando1 fragmento, em D−1 a montagem vive, em D termina; cópia em D não reabre |
| F07 | AdvanceTime sem mais datagramas expira e liberta buffers; duplicados não reancoram o prazo |
| F08 | READY atrás de PARTIAL: entrega crescente após timeout menor, e ORDER_WAIT_EXPIRED quando o próprio prazo READY acaba primeiro |
| F09 | Entrada a meio sem frame0 e buracos nunca observados não criam espera artificial |
| F10 | Sequência<=última oferecida é descartada; ausência de overflow de comparação em Long.MAX_VALUE |
| F11 | C=1/8: PARTIAL+READY nunca superaC; overflow expulsa primeiro admitido, com empate determinístico |
| F12 | Flood de chaves válidas mantém posições/reservas/histórico limitados e contadores por razão |
| F13 | Horizonte512: avanço, fronteira inferior e repetição de chave expirada/expulsa/contraditória não readmitem |
| F14 | Outro StreamId/época/contexto inválido não cria janela, muda H ou expulsa montagens correntes |
| F15 | Duas streams na mesma época têm bytes/sequências/deadlines/overflow independentes |
| F16 | Mudança confiada de época limpa antiga e permite sequência0; datagrama antigo não reinstala época |
| F17 | Mesmo epoch com contexto substituído/revogado limpa montagens mas preserva finalizações/progresso; token antigo é inerte |
| F18 | Mutação de entradas/saídas não altera frame reconstruído ou montagem seguinte |
| F19 | Saída recusada/erro inesperado/reentrância não repete frame nem mascara diagnóstico primário |
| F20 | Fecho idempotente limpa posições, recusa callbacks tardios e respeita limites operacionais/relógio controlado |

Casos são planeados, não resultados. Não gerar expected bytes pelo próprio
algoritmo sob teste. V-023 continua responsável por JPEG inválido/decoder e
GUI; esta montagem não amplia os oráculos para reprodução.

## 10. Checkpoint e condições de fecho

Model pronto para revisão de Q-C-53/54, sem aprovação presumida. Somente dois
caminhos futuros; nenhum fonte lido/analisado/alterado, nenhuma execução Java,
Maven, V-022 ou regressão. Sem Design/ADR/Implement, commits/push ou outro IMP.
História continua planned até implementação; TASK-022 IN PROGRESS só em Model,
PHASE-05 em progresso e PHASE-06/07 TODO. Sem gates externos adicionais.

Fecho requer testes/V-022 e regressão JDK21, manual humano aplicável antes de
aprovar Test, revisão final Waheed e integração. Preservar testes/históricos,
negativos e remoções da demo; R17 inicial mantém causa desconhecida, sem usar
integração com métricas controladas como prova de causa. Não transpor exceções
de aprovação/manual de outros bolts para este. A skill exige revisão humana
do Model antes de Design; a seleção1 autorizou apenas este Model.

## 11. Pendência documental observada — 2026-11-30T16:24:02Z

V-ADD executado, mas terminou antes da verificação estrutural: saída1,
`Extra data: line 1 column 2 (char 1)`. O diagnóstico controlado observou
parse JSON do valor `008-emitir-fontes-com-pacing-e-procura`, presente sem
aspas no id da história008. Essa história e o validador estão inalterados
face aHEAD. Não se declara V-ADD aprovado nem se atribuem outros erros ainda
não alcançados pela execução. [Evidência](../../../experiments/construction/027-video/model-01/v-add-parse-diagnostic.json).
IMP-021-LOCAL-01 regista a pendência antes do fecho; não se altera história
fechada nem se enfraquece o validador nesta etapa.
