---
unit: "005-video"
bolt: "027-video"
stage: "adr"
status: "complete"
created: "2026-11-30T18:22:54Z"
updated: "2026-11-30T18:33:23Z"
---
# IMP-021 — Revisão ADR A01–A06 sobre APIs reais

**Revisão ADR A01–A06 aprovada pelo utilizador em 2026-11-30T18:33:23Z; apenas Implement nos dois caminhos autorizado.**
O texto abaixo conserva o snapshot histórico da conferência, anterior à aprovação.
Não foi identificado impedimento de API para construir/testar a biblioteca
delimitada nos dois caminhos do ADD. Reutilizar ADR-002/006/016/018/024 e as
restrições017/020/021/026, sem nova ADR global ou ampliação de âmbito.

As concretizações A01–A06 abaixo fazem parte desta revisão por aprovar. Não
afirmam que FrameAssembler, o scheduler do seu chamador ou o player existam.
F01–F20/V-022 continuam por executar. Código/POM/testes históricos intactos.

## 1. Base, método e correção documental autorizada

[Entrada com hashes](../../../experiments/construction/027-video/adr-review-01/entry-state.json),
[inventário estático](../../../experiments/construction/027-video/adr-review-01/project-api-inspection.json),
[excertos reais numerados](../../../experiments/construction/027-video/adr-review-01/source-excerpts.md)
e [assinaturas JDK21](../../../experiments/construction/027-video/adr-review-01/jdk21-public-apis.txt).
Lidos fontes/APIs para análise; não executados aplicação, Maven, testes ou
assembler. javap apenas inspecionou assinaturas do JDK instalado.

Antes desta revisão, o utilizador aprovou exclusivamente o patch documental
de Design. Foram preservados os oito originais completos e todos os ensaios;
git apply aplicou os bytes exatos propostos nos oito documentos. O validador
não foi alterado. [Aplicação e hashes](../../../experiments/construction/027-video/adr-review-01/local-01/application.json).

V-ADD executado **na árvore real, sem substituição de inputs**: saída0, zero
erros. [Novo relatório](../../../experiments/construction/027-video/adr-review-01/local-01/v-add-real-after-patch.md).
Só depois desse resultado LOCAL-01 foi registado como resolvido; negativos e
ensaios anteriores conservam o seu resultado original. Esta resolução não é
aprovação de ADR, Implement ou Test. Os dois ficheiros de skills `.specsmd` são locais ignorados por Git; o template
DDD já é versionado. Patch/originais/hashes ficam na evidência, sem force-add.

## 2. Resultado A01–A06

| Item | Evidência real | Conclusão |
|---|---|---|
| A01 | StreamPacket:13–52/74–103; record público com payload clonado no construtor/acessor, frameLength long e validação de limites | Compatível. Cache de um payload() por entrada elegível; comparação por bytes, não equals do record. Malformado não contorna o codec para testes |
| A02 | RuntimeConfiguration.Video:169–180, limites de duração:207–214; loader:277–282/329–334 | Getters e defaults reais coincidem com Limits proposto; não requer configuração/POM novo |
| A03 | LocalDeliveryPort:56–58 recebe UUID+datagrama; App:778–786 liga sink que devolve false. Nenhuma referência atual a FrameAssembler | ContextHandle/revisão são novos contratos da biblioteca, não callbacks disponíveis da aplicação. Composição futura não é alegada neste IMP |
| A04 | LongSupplier e Duration no JDK21; nenhum caller atual de FrameAssembler. Clock já é injetável no forwarder, sem ser um scheduler do assembler | advanceTime/Deadline podem ser implementados sem threads; a obrigação de agendar/chamar pertence ao futuro chamador |
| A05 | AtomicReference.compareAndSet/get, System.arraycopy e Arrays.equals por região disponíveis no JDK21; nenhum FrameSink/assembler anterior | Guard não bloqueante, publicação imutável e poison de reentrada cabem no novo ficheiro; não dependem de tratamento fatal fictício no App |
| A06 | FrameAssembler.java e FrameAssemblerTest.java ausentes; POM release21 e JUnit já configurados; caps públicos OTT1 existentes | Sem construtor histórico de assembler a substituir. Buffer/bitmap/ring e testes controlados cabem só nos dois caminhos, sem terceiro helper/fixture |

## 3. A01 — Cópias reais de StreamPacket e fronteira de formato

O record atual tem os acessores streamId(), sessionId(), frameSeq(),
mediaTimeUs(), **frameLength() long**, fragmentIndex(), fragmentCount() e
payload(). O construtor valida IDs não nulos/seq e tempo não negativos, caps,
contagem/índice e comprimento exato; só depois clona payload. Não acrescentar
uma proibição de UUID zero que esse contrato público não impõe.

decode valida a região, magic/version/flags/header e os metadados antes de
alocar um payload até1136bytes. Depois há **duas** cópias nessa factory: buffer
temporário de leitura e clone do construtor. payload() faz outro clone em
cada acesso. Essas cópias de decode pertencem à fronteira anterior, não podem
ser ocultadas ao descrever memória total do caminho de receção.

Concretizações obrigatórias para Implement futuro:

1. Guardas de chamada/fase/handle antes de ler payload. Validar identidade e
   metadados escalares do candidato antes de reservar L ou deslocar o horizonte.
2. Obter payload() **no máximo uma vez por entrada que o exija** e conservar
   essa cópia local só durante a chamada. Não guardar StreamPacket/cópias por
   fragmento na montagem. Um retorno por fase/contexto antigo não precisa da cópia.
3. Comparar metadados explicitamente. Para duplicado, comparar a cópia local
   com a região já preenchida no buffer L, por Arrays.equals com intervalos
   ou comparação equivalente sem cópia adicional. equals do record não prova
   igualdade do conteúdo de arrays e não é o oráculo de duplicação.
4. Validar frameLength long entre1..2097152 antes de narrowing; usar conversão
   exata para alocação e limites verificados de offset/fim. Reutilizar constantes
   públicas MAX_FRAME_BYTES/MAX_PAYLOAD_BYTES/MAX_FRAGMENTS, sem alterar o codec.

StreamPacket é final e não pode ser criado publicamente com estrutura inválida.
F02 conserva a exigência de rejeição antes de reservas: testar malformados na
composição explícita StreamPacket.decode→assembler, comprovando que a rejeição
do codec impede a chamada/admissão. No assembler, testar limites válidos, null
na fronteira de argumento, contexto inválido e conflitos **estruturalmente
válidos** entre fragmentos da mesma chave. Não usar reflexão/Unsafe para fabricar
um record impossível, nem alterar o codec/testes históricos para o permitir.

Os testes U06/U08 existentes documentam validação e posse/cópias. Foram lidos,
não executados nesta revisão; não são prova nova de F01–F20/V-022.

## 4. A02 — Limites e configuração, sem mudanças externas

APIs reais: RuntimeConfiguration.video().reassemblyMaxFrames() e
reassemblyDeadline(). Defaults8/250ms, C entre1..8; Duration entre1ms e
Integer.MAX_VALUE ms, com resolução inteira de ms. O loader produz Duration
a partir de inteiro validado e o record recusa resolução fracionária.

Limits do novo assembler recebe C/Duration diretamente. Comparar Duration
com limites antes de converter; confirmar resolução e depois toNanos exato.
O máximo2147483647000000ns cabe em long. Não depender de toMillis truncado
para validar duração fracionária, nem converter um Duration arbitrário antes
de o limitar. Getter novo, chave nova ou alteração de RuntimeConfiguration/
ConfigurationLoader/POM não é necessária.

F20 pode obter os valores de RuntimeConfiguration.defaults().video() por API
pública num teste de fronteira. Isso prova compatibilidade de valores, não
que o App já constrói/configura um assembler.

## 5. A03 — Contexto: autoridade explícita, sem ligação presumida

Não existe classe/consumidor de FrameAssembler na árvore atual. O forwarder
verifica confirmação, época e endpoint upstream e faz dedup antes da entrega
local. A porta real é **deliver(UUID, byte[])** de um datagrama, não um
StreamPacket com ContextHandle, nem notificação de instalação/revogação.
O App fornece atualmente `(streamId, datagram) -> false` a essa porta.

Não substituir esse false por sucesso sem consumidor. Não modificar a porta,
App, forwarder ou routing para completar uma ligação que não está no âmbito.
Os novos métodos de contexto pertencem só à biblioteca e aos seus testes
controlados. Composição de receção/player continua no incremento correspondente.

Conservar installContext/revoke conforme Design: identidade do handle emitido
pela própria instância, revisão externa monotónica não negativa, mesma revisão
ACTIVE idempotente, mesma revisão revogada não reativa; nova revisão da mesma
época limpa montagens mas conserva terminais/progresso. Nova época só por
instalação confiada; pacotes/UUIDs não definem ordem de épocas.

Concretização de memória/ownership: ContextHandle e Frame/Deadline/Snapshot são
tipos **static aninhados**. O token usa identidade privada do emissor e não
uma classe interna que capture implicitamente mapas/buffers do assembler.
Não conservar uma coleção de handles/épocas retiradas. O contador/revisão da
árvore de routing não é presumido como gerador deste controlRevision.

A recusa de contexto antigo antecede clock/expiração/sink da receção corrente.
A ausência de um listener de produção é uma fronteira declarada, não um
impedimento à biblioteca autónoma de IMP-021/V-022. Não se declara integração
TCP/UDP/consumidor por executar diretamente a API com contexto controlado.

## 6. A04 — Clock, próximo prazo e tick sem dados

LongSupplier.getAsLong é uma porta suficiente para clock controlado. O valor
raw pode ser negativo desde a primeira amostra; não o rejeitar por sinal.
Diferença modular signed é intencional no clock; não usar subtractExact para
proibir um wrap raw legítimo de MAX para MIN. Horizonte/retrocesso inválido
é detetado nas diferenças; contadores/sequências continuam sem wrap.

Deadline é um valor imutável com handle+anchor+D, não Future ou tarefa.
remainingNanos(now) verifica o horizonte e devolve max(0,D−idade). Como método
do valor, falha de argumento/horizonte não pode modificar o assembler. Quando
a própria operação lê um clock inválido, aplica o caminho FAILED do Design.
Queries não amostram relógio: antes da primeira observação o instante de
Snapshot é ausente, sem fabricar uma medição0.

O chamador futuro recebe nextDeadline e deve instalar/substituir um despertar
para chamar advanceTime(handle), mesmo sem datagramas. Nenhuma API atual foi
encontrada que ligue esse agendamento ao assembler; não se reutilizam timers
privados de outros serviços, polling do CLI ou um owner novo para o fingir.
Esta revisão não promete expiração autónoma da aplicação atual.

O contrato implementável nos dois caminhos é observável: com clock controlado,
chamar advanceTime sem mais accept, expirar em D, drenar READY elegível e
publicar o próximo Deadline/Empty. Se o chamador real falhar o tick, a memória
permanece limitada aC e a próxima operação mantém M→D antes de emitir; isso
não equivale a demonstrar libertação naquele prazo sem nenhuma chamada.

Um timer antigo de outro handle é inerte; tick antecipado/repetido de handle
atual não prolonga firstSeen. Não criar scheduler, thread, fila ou obrigação
de integração fora do âmbito para passar esses testes.

## 7. A05 — Saída, queries e reentrância

FrameSink/StepResult/Frame não têm contratos anteriores neste projeto a
substituir. Usar tipos aninhados; não reutilizar implicitamente a porta de
emissão da fonte ou boolean de entrega de datagrama como se fossem o mesmo
resultado de admissão de frame completo.

JDK21 tem AtomicReference.compareAndSet/get, Arrays.equals por região e
System.arraycopy. O guard proposto não bloqueia nem cria executor: mutação
sobreposta por outro thread é recusada sem mudar a operação que possui o
guard. Reentrada do mesmo thread marca poison e lança; mesmo engolida no
sink, leva a FAILED após retornar, sem oferta seguinte. Guardar o primeiro
erro e a referência secundária limitada, sem autosupressão.

Finalizar chave e atualizar lastOffered antes da callback. ADMITTED/REFUSED
só depois de retorno explícito; exceção deixa a admissão desconhecida e conta
OUTPUT_FAILURE. O mesmo Runtime/Error é preservado como primário se não
havia outro anterior; não converter em ProtocolException/perda ordinária.
O erro é lançado ao chamador e publicado no diagnóstico da biblioteca.
Não se afirma que exista já um adaptador para o fatal da aplicação.

Concretização para queries consistentes: uma única referência volatile a uma
vista publicada imutável agrupa Snapshot/Deadline/primário disponível. Cada
query lê essa projeção, sem M/D, nova amostra ou callback. Publicar a decisão
de oferta antes do sink e publicar de novo depois do resultado/falha. Não
expor buffer, bitmap, ring ou descritores mutáveis; guardar frames no sink é
responsabilidade do consumidor e não uma fila interna do assembler.

Isso não obriga queries sucessivas concorrentes a ver o mesmo instante: cada
uma pode ver uma publicação mais recente. O sink deve respeitar não bloqueio;
sem thread própria, não se alega capacidade de interromper callback bloqueante.

## 8. A06 — Memória, sequência e compatibilidade

FrameAssembler.java e FrameAssemblerTest.java ainda não existem; não há
construtor/factory/projeção públicos do assembler para quebrar. Manter todos
os contratos e testes existentes de StreamPacket/forwarder/configuração.
POM já usa release21 e JUnit; não requer dependência, módulo ou build novo.
Diretório de testes client pode ser criado para o único ficheiro autorizado.

Buffer único L por montagem, atéC=8; bitmap29 longs=232bytes por montagem;
ring terminal512bytes; ordenação/índices atéC referências. Se usar TreeMap/
ordem de inserção, essas coleções **não têm cap intrínseco**: a verificação de
capacidade antes de reservar/inserir é obrigatória. Sem mapa ilimitado de UUIDs,
sequências, diagnósticos ou snapshots históricos.

Buffer residente+Frame transferido durante a callback até16777216bytes; o
Frame mantém o buffer que deixou a montagem, sem segunda fila de completos.
Acrescentar separadamente bitmap/ring/objetos e a única cópia payload<=1136
da chamada. Frame.bytes devolve outra cópia até2MiB, sob responsabilidade do
consumidor. Não prometer16MiB de JVM/caminho completo: decode, datagrama de
entrada e retenção externa têm outras cópias, como a inspeção A01 confirma.

Preservar lower=max(0,H−511), teste de intervalo antes de slot s&511 e limpeza
no máximo512 slots. Delta=s−H só para s>H>=0, logo cabe em long; não iterar
até s ou calcular H+1/lastOffered+1. Para expulsão, idade no mesmo now e ordem
das atéC entradas vivas; não criar ordinal crescente até overflow. Em MAX,
não resetar H/revisão por saturação; manter política explícita do Design.

Limpeza é memória limitada, sem recurso físico próprio a esperar. close não
relança por si o primário de FAILED, nem usa ausência de exceção para afirmar
fecho de transporte/scheduler que não possui. Não adicionar I/O/thread para
um deadline cuja responsabilidade é externa e documentada.

## 9. Oráculos e checkpoint

F01–F20 e os históricos permanecem intactos/não executados nesta revisão.
Conferência estática/assinaturas e V-ADD não provam algoritmo, timing, ausência
de fuga, regressão, GUI ou rede. F02 usa a fronteira real tipada/codec sem
objetos inválidos fabricados; F07/F20 exercitam tempo sem pacote por chamada
controlada; F19 cobre recusa, erro, poison engolido e queries reentrantes.
V-022 continua não executado; JPEG corrompido/decoder pertence a V-023.

ADR para aprovação com A01–A06, sem correção Java ou ampliação proposta.
current_stage=adr; só Model/Design em stages_completed. LOCAL-01 resolvido
exclusivamente após patch autorizado e V-ADD real novo, sem apagar negativos.
[Evidência desta revisão](../../../experiments/construction/027-video/adr-review-01/README.md).

Sem Implement/commits/push/outro IMP. Fecho mantém testes/V-022, regressão
JDK21, manual humano aplicável antes de Test, revisão Waheed e integração;
nenhum gate externo adicional. Preservados remoção da demo, TASK-020 pendente
e R17 inicial sem causa estabelecida, sem atribuir causa por integração com
métricas controladas.
