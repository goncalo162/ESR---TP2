---
unit: "005-video"
bolt: "027-video"
stage: "design"
status: "complete"
created: "2026-11-30T16:32:38Z"
updated: "2026-11-30T18:22:54Z"
---
# IMP-021 — Design: montagem, tempo e saída limitados

**Design aprovado pelo utilizador em 2026-11-30T18:22:54Z; apenas revisão ADR autorizada.**
O texto abaixo é o snapshot histórico do Design, anterior à aprovação e à
aplicação autorizada da correção documental de LOCAL-01.

**Model e Q-C-53/54 aprovados; proposta original de Design.** Só documentação, sem
leitura/análise de fontes Java, implementação ou testes. As assinaturas
abaixo são propostas para conferência em ADR, não APIs existentes presumidas.
F01–F20/V-022 continuam por executar. LOCAL-01 e negativos anteriores preservados.

## 1. Arquitetura, âmbito e autoridade

Biblioteca em memória com estado por stream, sem threads, scheduler, sockets,
I/O ou persistência próprios. O chamador serializa eventos de contexto,
fragmentos e tempo. Não cria outro owner de routing nem modifica snapshots.
Reutilizar ADR-002/006/016/018/024 e regras017/020/021/026. Limites e políticas
são os do [Model aprovado](ddd-01-domain-model.md), não escolhas novas de wire.

Somente dois caminhos futuros, após autorização explícita de Implement:

1. `Projeto/src/main/java/pt/uminho/esr/ott/client/FrameAssembler.java`.
2. `Projeto/src/test/java/pt/uminho/esr/ott/client/FrameAssemblerTest.java`.

Todos os tipos novos ficam aninhados em FrameAssembler. Não alterar codec,
RuntimeConfiguration, StreamForwarder, StreamingClient, VideoPlayer ou App.
Integração com consumidor/timer real não pertence a estes caminhos. Se ADR
revelar necessidade de outra alteração, apresentar impedimento/proposta antes
de código. Não simular integração nem usar polling de substituição/reflexão.

## 2. APIs propostas e resultados

Nomes/assinaturas de desenho, sujeitos à conferência dos tipos reais em ADR:

```java
public FrameAssembler(UUID streamId, Limits limits, LongSupplier clock, FrameSink sink);
public ContextChange installContext(long controlRevision, UUID serverEpoch);
public ContextChange revoke(ContextHandle expected);
public StepResult accept(ContextHandle expected, StreamPacket fragment);
public StepResult advanceTime(ContextHandle expected);
public Optional<Deadline> nextDeadline();
public Snapshot snapshot();
public Optional<Throwable> failure();
public void close();
```

| Tipo aninhado proposto | Contrato |
|---|---|
| Limits | C entre1..8; Duration D entre1..2147483647ms, com resolução inteira de ms; conversão para ns verificada. Defaults8/250ms são conveniência, não novas chaves |
| ContextHandle | Classe imutável com construtor privado: identidade do emissor/instância, stream, época e revisão; aceita-se apenas o objeto emitido por esta instância e ainda corrente |
| ContextChange | INSTALLED/UNCHANGED/REVOKED/STALE/CLOSED/FAILED e Optional de handle corrente; não confunde recusa com instalação |
| FrameSink | tryOffer(Frame) síncrono, finito, não bloqueante → ADMITTED/REFUSED. null é quebra inesperada de contrato |
| Frame | Stream/época/seq/mediaTimeUs e bytes privados imutáveis; bytes() devolve cópia. Não representa imagem descodificada |
| StepResult | Disposição da entrada/tick, contagens desta chamada e próximo Deadline; sem lista/fila de frames ou handles de montagem |
| Deadline | ContextHandle, beganNanos e durationNanos; remainingNanos(now) calcula restante relativo, sem soma absoluta |
| Snapshot | Fase, contexto/época/revisão, instante observado opcional até à primeira amostra de clock, H/lower/lastOffered opcionais, ocupação/bytes/READY, atéC descritores e contadores finitos; sem payloads/bitmap mutáveis |

StreamPacket é o tipo documentado de IMP-016, a conferir na etapa ADR. O
assembler consome fragmentos já delimitados/validados; não duplica o codec de
bytes OTT1. Valida novamente as pré-condições necessárias à segurança das
reservas e à coerência entre fragmentos. Não se pressupõe acesso a campos
privados, getters ou construtores novos de outros componentes.

StepResult pode contar atéC ofertas numa chamada, incluindo a manutenção
anterior à entrada. A disposição DUPLICATE/REJECTED da entrada não significa
que nenhuma montagem anterior tenha expirado ou saído legitimamente nessa
chamada. Ofertas ADMITTED e REFUSED são contabilizadas separadamente.

## 3. Estado, guardas de chamada e contexto

Fases: NEW sem contexto; ACTIVE com handle corrente; INACTIVE após revogação;
CLOSED e FAILED terminais. Uma stream por instância. Não há mapa de UUIDs
criado por datagramas. A composição futura limita o número de instâncias.

Um guard de operação não bloqueante assegura exclusão das mutações, sem
executor/lock de espera. Uma referência atómica ao thread da chamada identifica
chamada ativa; eventos serializados podem vir de threads diferentes em momentos
distintos. Sobreposição por outro thread é erro explícito de utilização,
rejeitado antes de ler/mutar o domínio, sem espera nem retry interno. Não
altera a operação em curso. O chamador deve encaminhar esses eventos de forma
serializada; a biblioteca não inventa esse encaminhamento.

Reentrada pelo mesmo thread de uma callback segue §8. Snapshot/nextDeadline/
failure são projeções publicadas e podem ser consultadas sem mutação, inclusive
durante a callback. Não chamam o relógio, expiram montagens ou drenam saída.

### 3.1. Instalar contexto

- controlRevision é não negativo e fornecido pela autoridade local confiada,
  não pelo pacote. Comparação direta, sem incrementar esse número no assembler.
- Primeiro contexto aceita revisão0 ou superior. Revisão menor que a última
  aceite → STALE, sem clock/limpeza/ofertas. Mesma revisão+mesma época+ACTIVE
  → UNCHANGED com o mesmo handle; mesma revisão contraditória é argumento
  inválido e não instala nada.
- Mesma revisão depois de revogar permanece STALE: não reativa. Para substituir
  ou retomar é necessária revisão estritamente maior, ainda que a época seja igual.
- Validar a revisão/época, fechar o gate do handle anterior e limpar montagens
  **antes** de qualquer publicação do contexto novo. Esta transição de controlo
  não drena frames da receção antiga.
- Mesma época: finalizar montagens removidas como CONTEXT_REPLACED/REVOKED,
  preservar H, ring terminal e lastOffered. Nova época confiada: limpar também
  o ring e esses opcionais; a nova sequência0 pode ser admitida.
- Instalar um handle novo por identidade. Nenhum callback do handle antigo,
  mesmo com revisão/campos iguais por valor, reinstala ou altera o novo.

O assembler não ordena UUIDs para determinar épocas novas, nem mantém histórico
ilimitado de épocas. O chamador é responsável por nunca instalar uma época
retirada como nova autorização. Datagramas só podem coincidir com a já instalada.

### 3.2. Revogar e fechar

revoke exige o handle corrente; handle estrangeiro/retirado é STALE sem efeitos.
A revogação limpa/finaliza atéC montagens, invalida o handle e deixa INACTIVE;
não reinicia o horizonte da mesma época. Não chama o sink.

close não precisa de relógio, contexto ou callback: fecha o gate e limpa atéC
buffers e o ring. CLOSED permanece CLOSED; se havia FAILED, conservar FAILED
e o primário, embora os buffers fiquem limpos. Repetição não relança o erro
primário nem provoca autosupressão. Não afirma fecho do transporte ou scheduler
externos. Reentrada em close não é um fecho aceite: obedece à guarda de §8.

## 4. Ordem exata de uma entrada

accept e advanceTime entram pela mesma máquina de transição, sob o guard.
Sinais de instalação/revogação/close usam a precedência própria de §3 para
não drenar a receção que estão a retirar.

1. **Guardas:** fase e identidade do handle; uma chamada antiga/fechada/falhada
   é recusada sem clock, expiração ou sink da receção atual.
2. **Manutenção M:** amostrar relógio confiado e remover **todas** as montagens
   com idade>=D, incluindo READY. Finalizar e contar cada remoção. Não emitir
   um READY porque o primeiro PARTIAL expirou antes de verificar se esse READY
   também já tinha expirado.
3. **Drenagem D:** enquanto a menor sequência conhecida for READY, aplicar §8.
   Antes de cada oferta, amostrar relógio e repetir M para todas as montagens;
   depois reavaliar a cabeça. Uma PARTIAL menor bloqueia READY maiores.
4. **Entrada:** num tick, terminar após D. Num fragmento, validar UUID/época,
   domínios/forma, sequência/horizonte/finalização e metadados antes de reservar.
   Uma entrada rejeitada pode suceder à manutenção legítima dos passos2/3.
   Para uma entrada elegível, repetir M→D com observação fresca imediatamente
   antes de decidir horizonte/overflow, e rever lastOffered/finalizações.
   H/O/admissão usam esse mesmo instante observado, sem callback entre eles.
5. **Horizonte:** para chave nova válida adiantada, avançar H/ring e remover
   montagens que saíram da janela (§6). Não drenar aqui antes de instalar a
   chave que acaba de chegar: ela pode ser menor que um READY já conhecido.
6. **Overflow O:** depois de M→D e libertações do horizonte, se a chave é nova
   e C posições ainda estão ocupadas, expulsar **uma** conforme §5. Chave já
   residente ou duplicado não provoca overflow. Finalizar antes de libertar.
7. **Admissão/merge:** reservar a montagem nova se necessário; ancorar firstSeen
   no último instante observado nesta transição, sem usar mediaTimeUs; copiar
   o índice novo, ou resolver duplicado/conflito (§7). A chave nova é instalada
   antes de drenar a cabeça eventualmente libertada pela expulsão.
8. **M→D final:** amostrar novamente o clock, expirar todas as vencidas e drenar
   elegíveis, com a mesma guarda de tempo antes de cada oferta. Publicar
   StepResult/Snapshot/nextDeadline e libertar o guard.

Rejeições ordinárias e conflitos seguem o epílogo M→D final; só as guardas
de handle/fase/argumento anteriores à operação terminam sem ele. Depois de
cada callback, D observa o relógio e faz M mesmo que a janela tenha ficado
vazia, para não ancorar uma admissão nova no instante anterior à callback.

Assim, não se expulsa por capacidade quando uma manutenção/drenagem anterior
já podia libertar espaço. Tampouco se ignora uma sequência recém-admitida para
emitir um READY maior imediatamente após expulsar uma montagem.

Em estado estável ACTIVE, janela não vazia tem PARTIAL na cabeça; READY de
cabeça já teria saído ou sido removido. Logo há no máximo C−1 READY no início
de accept; com o único frame de entrada, há no máximo C ofertas por chamada.
Não se cria um loop por sequências ausentes. close/falha/contexto cortam a
drenagem. Tempo artificialmente avançado pelo sink é observado antes da oferta
seguinte; o timestamp de entrada não autoriza a drenagem inteira para sempre.

## 5. Expulsão e prioridades de descarte

Manter atéC montagens indexadas por sequência e uma ordem de inserção limitada
às mesmas entradas. A capacidade conta PARTIAL+READY, sem fila READY adicional.
Para overflow, depois de M, a idade de cada residente é não negativa e<D:

1. Maior `now−firstSeen` é a montagem admitida há mais tempo.
2. Se as idades empatam, expulsar a que aparece primeiro na ordem de admissão.
   Sequência menor ou maior não desempata essa ordem.

A ordem é uma relação entre atéC entradas vivas, não um contador global de
admissões sujeito a overflow. Uma lista/ordem de inserção mantém esse desempate
sem ter de somar1 a Long.MAX_VALUE. Com wrap do relógio, não comparar diretamente
os valores raw de firstSeen: usar idades no mesmo now.

Prioridades: expiração em M precede overflow/conflito da entrada; frame fora
do horizonte é STALE_SEQUENCE, não OVERFLOW; duplicado/finalizado não expulsa;
overflow só para chave válida ainda elegível. Se a drenagem inicial avançou
lastOffered além da entrada, rejeitá-la como ALREADY_OFFERED antes de reservar.
Uma chave removida não volta por duplicado. Perda cruzada de egress Q-C-51
continua distinta desta expulsão local por stream.

## 6. Janela terminal de512 e Long.MAX_VALUE

Estado: H e lastOffered opcionais; `byte[512]` para códigos terminais finitos;
montagens residentes atéC. Zero significa sem decisão terminal nesse slot,
não uma confirmação de receção. Não guardar payloads/metadados de512 frames.

Com H presente: lower=H>=511 ? H−511 :0. Antes de consultar um slot, garantir
lower<=s<=H. Slot de s é `s & 511`, convertido para índice0..511. Consultar
um slot sem esse teste poderia confundir sequências separadas por512.

Para novo s>H, delta=s−H é representável porque ambos são não negativos e
s<=Long.MAX_VALUE. Se delta>=512, limpar o ring inteiro. Se1<=delta<512,
limpar os slots entrantes `(oldSlot+j)&511`, para j=1..delta; oldSlot+j<=1022.
Preservar decisões dos slots ainda na interseção. Atualizar H e remover
residentes com seq<lower, contando WINDOW_ADVANCED. Não registar no novo ring
um frame que já ficou abaixo de lower.

No primeiro s, inicializar H=s e ring vazio; não reservar as s posições
anteriores. O tamanho do salto não determina número de iterações: no máximo512
slots eC residentes. A validada admissão muito adiantada pode expulsar
atrasados, conforme Q-C-54; não é proteção contra emissor autorizado malicioso.

Antes da montagem, rejeitar s<lower, s<=lastOffered ou slot terminal. Ao
finalizar uma chave ainda no intervalo, gravar uma causa terminal. Oferta
recusada também grava terminal e atualiza lastOffered: não há retry por pacote.
Só uma instalação confiada de época nova limpa esse progresso.

Fronteiras obrigatórias:

- H=0/510/511/512; lower respetivo0/0/0/1; em H=512 a sequência0 é antiga,
  mesmo partilhando índice com512.
- H=Long.MAX_VALUE: lower=Long.MAX_VALUE−511; s=lower é elegível se não for
  terminal/oferecido e s=lower−1 é antigo. delta usa subtração ordenada.
- Não calcular H+1, lastOffered+1 ou s−other para ordenar como requisito de
  progresso. Comparar sequências diretamente. Depois de oferecer MAX não
  existe outra sequência válida maior nessa época; o estado fica limitado.
- controlRevision pode chegar aMAX. A mesma revisão ACTIVE é idempotente;
  depois de revogar MAX não existe revisão representável superior para retomar
  esta instância. Não fazer wrap nem inventar época; close continua possível.

Counters e totais diagnósticos usam incremento saturado com flag; saturação
não reseta H, permite duplicado ou expulsa outra montagem. Não são usados
como chaves/ordens. O ring usa no máximo512 bytes, não listas de terminais.

## 7. Coerência, bytes e reservas

Validar tipo/forma do fragmento antes de H/overflow: stream/época correntes,
seq/mediaTimeUs não negativos, L entre1..2097152, contagem=ceil(L/1136), índice
válido e payload com comprimento exato para a posição. Forma inválida é
INVALID_FRAGMENT, sem deslocar H ou expulsar residente por capacidade.
Uma região de bytes mal delimitada é responsabilidade do codec anterior.

Para fragmento estruturalmente válido de chave já residente, comparar
mediaTimeUs/L/count com os capturados. Divergência finaliza METADATA_CONFLICT.
Índice já marcado exige bytes idênticos na região: igual→DUPLICATE, diferente
→PAYLOAD_CONFLICT e término da montagem. Não aceitar a cópia que chega depois
como novo começo dessa chave. Nenhum destes casos renova firstSeen.

Cada montagem possui um único buffer L e bitmap limitado a29 palavras de64bits
(1856bits cobrem1847 fragmentos). Offset=index×1136, limite=offset+payloadLength,
soma de bytes e conversão para índice int são verificados antes da cópia.
No máximo1847 índices/2097152 bytes; no frame máximo o último offset é2097056
e o comprimento restante96. Concluir só quando a cobertura e soma são exatas.

O buffer completo torna-se propriedade exclusiva do Frame privado ao sair;
não se duplica internamente em outra fila de completos. O acesso público a
bytes devolve cópia; callback não pode alterar a montagem já removida nem as
seguintes. Nunca reutilizar o buffer exposto como buffer da próxima montagem.

Orçamento de memória atribuído à instância:

- Buffers residentes + único Frame em callback: atéC×2MiB; remover a montagem
  antes de transferir o buffer mantém o máximo, inclusive durante callback.
- Bitmaps: atéC×232bytes; ring terminal512bytes; índices/ordens/descritivos atéC.
- Uma cópia transitória de fragmento até1136bytes, conforme acessores do codec
  a conferir em ADR; não alocar estrutura proporcional a sequência/H.
- A cópia de Frame.bytes pode acrescentar até2MiB por chamada do consumidor.
  Cópias/frames que o consumidor guarda passam a ser posse dele; a biblioteca
  não pode prometer um limite global sobre essa retenção externa ou a JVM.
- Sem lista interna de outputs; Snapshot não copia payload. Não há filas,
  tarefas físicas ou buffers de outras streams multiplicados por datagrama.

Estes16MiB de payload máximo de montagem são um cálculo diferente do limite
de raster de VideoSource; nenhum dos dois significa memória total da JVM.

## 8. Saída, recusa, reentrância e falha

Antes da callback: reaplicar M com relógio fresco; confirmar cabeça READY,
handle corrente e fase ACTIVE; remover residente, gravar terminal OFFERED,
atualizar lastOffered e publicar snapshot coerente. Só depois invocar sink
com o Frame imutável. Essa decisão impede segunda oferta da mesma chave.

ADMITTED confirma apenas admissão local no sink; REFUSED conta OUTPUT_REFUSED,
descarta e permite drenar a próxima cabeça elegível. Não há retry/catch-up
por recusa, nem declaração de envio/reprodução. Ao lançar RuntimeException/
Error, a admissão é desconhecida: contar OUTPUT_FAILURE, conservar o mesmo
primário, fechar gates, limpar restantes buffers, publicar FAILED e relançar
o mesmo objeto. Nada fica num Future ignorado ou fila de erro sem limite.

Mutação reentrante (accept/tick/install/revoke/close) é rejeitada antes de
qualquer transição aninhada. Lançar IllegalStateException e marcar um poison
no thread da chamada exterior. Mesmo que o sink apanhe essa exceção e devolva
ADMITTED/REFUSED, a operação exterior deteta poison, interrompe a drenagem e
termina FAILED. Não enfileirar a mutação para executar depois silenciosamente.
Queries publicadas continuam permitidas sem relógio ou callbacks.

Se uma reentrada já estabeleceu o primário e o sink depois lança outra falha,
conservar a primeira observada e no máximo uma referência secundária distinta;
não truncar suprimidos existentes nem adicionar a exceção a si/à sua cadeia.
Se não havia poison, o Runtime/Error do sink/clock permanece o próprio primário.
Tentativa é contada antes de invocar; admitido/recusado só após retorno explícito,
incluindo o retorno antes de detetar poison. Falha não desmente uma oferta já
exposta ao consumidor; impede apenas as seguintes.

Entradas futuras numa instância FAILED devolvem recusa FAILED; failure preserva
identidade. close limpa sem relançar automaticamente o primário. Falhas de
argumento anteriores à operação e sobreposição por outro thread são erros do
chamador, não corrupção de um frame nem um caminho para mudar estado alheio.

O contrato de sink é não bloqueante. Sem thread própria, a biblioteca não
consegue interromper um sink que bloqueie: isso viola o contrato e deve ser
evitado pelo adaptador do chamador. Não alegar shutdown dentro de prazo nesse
caso nem criar worker/fila oculta para esconder o problema.

## 9. Tempo, expiração sem datagramas e responsabilidade do chamador

Dms×1000000 é convertido com multiplicação verificada: máximo2147483647000000ns,
menor que2^63. Guardar (firstSeenRaw,Dns), sem somar um deadline absoluto ao
nanoTime. Idade é a diferença modular signed de now−firstSeen, interpretável
apenas no horizonte monotónico menor que2^63ns. Wrap raw de MAX para MIN é
normal quando a diferença permanece não negativa; retrocesso/horizonte inválido
é falha de relógio, não renovação. Comparar também cada amostra com a anterior.

Cada M percorre todos os residentes em no máximoC passos e expira idade>=D.
nextDeadline publica o menor restante entre PARTIAL e READY retidos, com o
anchor/duração dessa montagem e o handle corrente. Empty quando não há nenhuma
montagem ou a instância está INACTIVE/CLOSED/FAILED. É uma query sem efeitos,
baseada na última observação; se o tempo passou, o prazo pode já estar vencido.
remainingNanos(now) devolve max(0,D−idade) no mesmo domínio monotónico.

Contrato explícito do futuro chamador, **não integração existente**:

1. Instalar contexto confiado e guardar o handle; chamar accept na autoridade
   serial da receção. Após cada transição, consultar Deadline e ajustar o único
   despertar pendente desta instância para esse prazo, não para D inteiro.
2. Na ausência de datagramas, o despertar chama advanceTime(handle) com o
   clock injetado atual. Esta chamada executa M→D e publica o próximo prazo;
   não precisa de um pacote novo nem de um contador de silêncio UDP.
3. Antes de armar, recalcular remaining com o mesmo clock; se já for0, admitir
   uma manutenção pronta, sem laço de espera ativa. Após tick válido sem
   residentes, nextDeadline é Empty. Não reagendar D automaticamente em ciclo.
4. Timer antigo de outro handle é STALE e não toca na receção nova. Um timer
   antecipado/repetido do handle ainda atual só volta a observar tempo: não
   prolonga firstSeen nem vence antes de D. O chamador substitui/coalesce o
   despertar pendente; nenhuma geração de timer é criada pelo assembler.
5. Revogar/fechar cancela o agendamento do chamador; atraso ou cancelamento
   desse scheduler não prova terminação física dele. As respetivas reservas/
   orçamento pertencem ao componente que o possui, fora destes dois caminhos.

Se o chamador não executar o tick devido, o assembler não pode autonomamente
libertar memória naquele instante: continua limitado aC, e a próxima operação
faz M antes de qualquer oferta. Não declarar expiração automática de produção
sem essa composição. F07 prova advanceTime sem pacotes numa porta controlada,
não um scheduler real ligado na aplicação. ADR deve confirmar esta fronteira
e apresentar qualquer necessidade de integração fora do âmbito antes de código.

## 10. F01–F20 / V-022 e conferência ADR futura

Oráculos do Model permanecem intactos/não executados. Acrescentar dentro dos
mesmos F01–F20 as seguintes ordens/limites, sem enfraquecer testes históricos:

| Grupo | Concretização futura |
|---|---|
| F01–F05/F18 | Vetores de bytes independentes; forma antes de reservas, coerência antes de merge; buffer/cópias imutáveis |
| F06–F09 | D−1/D, PARTIAL e READY vencidos juntos, READY vencido antes de PARTIAL menor; tick sem pacotes; nenhum buraco artificial |
| F10/F13 | H0/510/511/512/MAX−511/MAX, salto>=512 sem laço por delta, alias de slot0/512, terminal não reabre |
| F11/F12 | C1/8, manutenção/drenagem liberta espaço antes de overflow; idade empatada com seq em ordem inversa; salto libera sem overflow |
| F14–F17 | Contexto antigo não faz nem manutenção da receção nova; mesma época preserva terminais; nova época reinicia0; revisão MAX não faz wrap |
| F19 | REFUSED único, null/Runtime/Error, sink reentra e engole a exceção; primário estável e nenhuma oferta seguinte |
| F20 | Tick antecipado/duplicado, close sem relógio, sobreposição recusada, wrap raw, clock inválido e snapshot sem efeitos |

Conferir nas APIs reais **apenas na etapa ADR**, se autorizada:

- A01: StreamPacket/acessores/cópias e validação prévia, sem duplicar codec.
- A02: limites/configuração e construção compatível, sem chaves/dependências novas.
- A03: fronteira de contexto/autoridade e ausencia de ligação presumida de player.
- A04: avanço de tempo/próximo prazo e responsabilidade externa, sem scheduler fictício.
- A05: resultado de saída, reentrância, fatal/erro primário e projeções imutáveis.
- A06: memória/bitmap/ring/Long.MAX_VALUE e compatibilidade dos dois caminhos.

Nenhuma dessas verificações de fontes foi feita neste Design. Exemplos
aritméticos documentais não são testes do futuro assembler. Nem V-021 UDP,
nem regressão histórica1612, provam F01–F20/V-022 ou reprodução neste bolt.

## 11. LOCAL-01 e checkpoint

Negativo original de Model preservado sem alterações. A proposta documental
de correção de V-ADD está em
[resolution.patch](../../../experiments/construction/027-video/design-01/v-add-proposal/resolution.patch),
com [diagnósticos/ensaio controlado](../../../experiments/construction/027-video/design-01/v-add-proposal/README.md).
Só apresentação: sem patch aplicado, sem mudar validador ou alegar aprovação
de V-ADD na working tree real. Ensaios com documentos propostos são identificados
como tal e não se confundem com validação real após autorização/aplicação.

current_stage=design; só Model em stages_completed. Design para revisão,
F01–F20/V-022 por executar. Sem ADR/Implement/Java/Maven, commits/push ou outro
IMP. Dois caminhos preservados; qualquer ampliação será apresentada antes
de código. Fecho mantém regressão JDK21, manual humano aplicável antes de
Test, revisão Waheed e integração, sem gates externos adicionais. TASK-020,
históricos, remoções da demo e R17 inicial sem causa estabelecida preservados.
