---
unit: "002-overlay"
bolt: "036-overlay"
stage: "design"
status: "accepted"
created: "2026-12-03T11:47:26Z"
updated: "2026-12-03T11:47:26Z"
---
# IMP-036 — Design da aprendizagem pós-perda e guarda após DNS

## 1. Autoridade e fronteira desta etapa

[Model](ddd-01-domain-model.md) e recomendações Q-C-61/62 aprovados pelo
utilizador. Só Design autorizado; este documento está para revisão.
[IMP-036](../../../add.md#imp-036),
[TASK-035](../../../docs/tasks/PHASE-02/TASK-035.md) e
[especificação de origem](../../intents/001-ott-streaming/units/002-overlay/aprendizagem-tardia-de-candidatos-a-reparacao.md)
delimitam o incremento. Não se leram/analisaram fontes Java ou testes nesta etapa.

A arquitetura mantém o owner serial, gestor, descoberta, cache, recuperação,
transporte e tick existentes. Não cria serviço, banco de dados, pool, fila,
writer, scheduler, formato de configuração ou mensagem nova.

As estruturas e operações internas abaixo são **contratos de Design propostos**,
não afirmações de que essas assinaturas já existem. A revisão ADR terá de
conferir os pontos reais, a viabilidade e o âmbito antes de Implement.
G-EXTRA-ADR continua pendente. Não se altera agora o contrato operacional de
docs/07 nem a decisão histórica da ADR-035 por inferência.

O patch documental exclusivo foi aplicado nos quatro caminhos autorizados.
[Aplicação e hashes](../../../experiments/construction/036-overlay/design-01/authorized-patch-application.json):
corpos preservados, estados complete históricos iguais, 014-core ainda planned.
[V-ADD real após aplicação](../../../experiments/construction/036-overlay/design-01/v-add-after-authorized-patch.md):
zero erros. **IMP-036-LOCAL-01 resolvida após essa prova.** Os negativos de Model
continuam intactos; o resultado não aprova Design nem executa V-035.

## 2. Responsabilidades e dependências

| Fronteira | Responsabilidade proposta | O que permanece |
| --- | --- | --- |
| NeighborManager | Identificar perda ACTIVE corrente; derivar grau/sobrevivente; publicar autorização local; guardar a tentativa e conferir a sua elegibilidade após DNS | Mesmo owner, transporte, callbacks, barreiras e reconexão configurada. |
| NeighborDiscovery | Associar a consulta à autorização; agendar só aprendizagem elegível; validar resposta; conservar watermark; responder independentemente de poder aprender | Mesmo protocolo18/19, cotas lógicas/tickets físicos, parser e fonte de adjacências diretas. |
| CandidateCache | Receber apenas observações autorizadas e expor a validade/endpoint/conflitos herdados | Sem alteração de produção prevista; 128 IDs × 4 fontes, TTL, retenção e normalização existentes. |
| OverlayRecovery | Selecionar em isolamento e fornecer a prova/guarda da tentativa existente | Sem alteração de produção prevista; Q-C-20, admissão cooperativa e tentativas do IMP-035. |
| Transporte/codec/owner/tick | Transportar e concluir operações; serializar estado; manter manutenção | Mesmos FIFO, flush, limites, 100 ms e orçamento de shutdown; sem novos contratos por inferência. |

Consultas e callbacks de rede só alteram o domínio no owner existente.
O callback de DNS entrega o resultado ao mesmo owner; não observa cache ou
vizinhança em paralelo. Não introduzir polling por worker, reflexão ou uma cópia
concorrente de ACTIVE para contornar uma ligação de integração ausente.

## 3. Estruturas locais e identidade

| Estrutura proposta | Campos mínimos | Lifetime/limite |
| --- | --- | --- |
| SourceIdentity | nodeId, instanceId, connectionId, token HELLO da sessão confirmada | Identidade herdada da fonte; uma Session substituta é diferente. |
| LossContext | Identidade opaca local da ocorrência; execução local; SourceIdentity perdida e sobrevivente; lossAtNanos | Um contexto corrente. Identidade por objeto imutável/ocorrência, sem contador que possa dar wrap nem mapa de perdas. Não vai no wire. |
| LearningAuthorization | FECHADA/ABERTA/PARADA, referência ao LossContext quando aberta | Estado derivado da vista corrente e lifecycle. Não é uma cache de candidatos. |
| QueryContext | Referência imutável ao LossContext; SourceIdentity; requestId/queryId; queryStartedNanos; identidade da pendência; prazo2 s; ligação ao ticket próprio | Uma consulta lógica por sessão, duas por nó; callbacks físicos antigos continuam sob o teto herdado de quatro tickets. |
| PeerDiscoveryState existente | SourceIdentity, geração de resposta, watermark recebido, limitadores/cooldown e pendências | Mudar a janela não recria este estado nem o trata como novo Up. |
| SelectedRepairProof | Alvo/endpoint, SourceKey e geração aceites, queryStartedNanos original, prazo original da prova e da tentativa | Captura imutável da seleção existente. Não depende da janela continuar aberta. API/representação reais por conferir em ADR. |

O marcador de perda acrescenta **correlação local**, não um token remoto novo.
O requestId do protocolo continua o correlator visível na QUERY/SNAPSHOT.
Não modificar a forma de SourceKey/Provenance pública para guardar esse marcador
sem apresentar antes a necessidade de ampliar âmbito.

Não conservar tombstones por consulta ou todas as janelas anteriores. A referência
antiga só pode sobreviver nos contextos já limitados de operações/tickets. A
conclusão física remove a sua própria reserva; não procura uma operação nova
apenas por nodeId. A cache mantém os seus próprios limites de observações.

## 4. Contratos internos propostos e ordem no owner

As operações são descritas por entradas/efeitos, sem pressupor nomes Java.

| Operação | Entradas | Efeito/recusa |
| --- | --- | --- |
| Aplicar perda corrente | Identidade exata, causa confirmada já disponível, vista anterior e posterior, instante/lifecycle | Abre contexto só em≥2→1 durante operação normal; exclui shutdown local, tentativa nunca ACTIVE, suspeita e callback velho. |
| Atualizar autorização da descoberta | Valor imutável da autorização corrente | Fecha/cancela apenas pendências exatas afetadas; conserva PeerDiscoveryState, watermark, cooldown e tickets físicos. |
| Tentar consulta de aprendizagem | Autorização atual, sobrevivente, instante e quotas existentes | Admite nova QueryContext pós-perda ou recusa sem criar crédito, socket ou fila adicional. |
| Aceitar snapshot | Sessão/token, requestId, geração, conteúdo e instante | Verifica QueryContext capturada, autorização corrente e prazo antes de admitir observações; nenhuma mutação parcial. |
| Responder a QUERY válida | Sessão corrente, requestId/token e vista direta ACTIVE | Produz snapshot da vizinhança direta mesmo se a aprendizagem local estiver fechada; sem retransmitir cache. |
| Validar reparação após DNS | Contexto exato da tentativa, resultado associado, instante e guarda original | Só autoriza dial se a tentativa ainda for a escolhida e a prova/lifecycle continuarem válidos. |

### 4.1. Commit de uma perda

1. No owner, validar que Down/fecho corresponde à sessão ACTIVE corrente.
   Capturar a identidade perdida e a contagem anterior. Um evento antigo só
   limpa os recursos que lhe pertencem, sem decrementar a vista atual.
2. Cometer a remoção e obter a vista posterior; capturar lossAtNanos real desse
   evento. Uma perda confirmada inclui NODE_LEAVE remoto, EOF/falha ou timeout
   já reconhecido pelo ciclo de vida; não se inventa detector ou enum novo.
3. Atualizar autorização e retirada da fonte da descoberta na **mesma ação
   serial**, antes de novas admissões, manutenção ou efeitos de recuperação:
   se o nó está a parar, PARADA; se a perda é elegível e resta um, novo contexto;
   se resta zero, FECHADA; se regressou redundância ou mudou a fonte, FECHADA.
4. Ao abrir, invalidar qualquer pendência anterior do sobrevivente para efeitos
   de aprendizagem; ela não ganha marcador novo. Ao fechar, invalidar as
   pendências desse contexto. Cancelamento lógico não é write/flush concluído.
5. Só depois disponibilizar a vista final para os efeitos/eventos normais e o
   próximo turno de manutenção/recovery. Sem envio intermédio numa vista mista.

O Design exige esta ordem; A01/A02 da revisão ADR conferirão a ordem dos pontos
reais. Não se assume que um listener existente já fornece esse commit.

### 4.2. Up, substituição e shutdown

Up só fecha ou preserva uma autorização; **não a abre**. Arranque0/Up0→1 e
troca1→1 sem perda elegível continuam fechados. Uma janela aberta só subsiste
se a única Session continuar a ser exatamente a sobrevivente capturada.
Up que restaura redundância fecha antes de nova admissão. Nova perda≥2→1 gera
novo contexto, mas não recria a mesma SourceIdentity nem zera watermark/backoff.

Shutdown publica PARADA antes de tratar a cascata de fechos locais; nenhum Down
dessa cascata abre janela ou inicia reparação. Preserve-se a ordem herdada de
parar admissões/tick, invalidar trabalho lógico, drenar e fechar com o orçamento
global restante. A descoberta não passa a possuir/encerrar o owner partilhado.

## 5. Consulta nova e agendamento limitado

### 5.1. Elegibilidade e âncora

A manutenção existente continua; não há timer por perda/consulta. Para iniciar
aprendizagem, verificar no owner: nó operacional; autorização ABERTA; grau1;
SourceIdentity única igual à sobrevivente; conexão/capacidade correntes;
nenhuma consulta lógica atual dessa sessão; cadência, cooldown e quotas disponíveis.

Só então construir a operação com **novo requestId e novo QueryContext**.
queryStartedNanos é o instante real de criação/admissão da operação lógica,
antes da codificação/enqueue, sem o reiniciar no write/flush ou na resposta.
Tem de ser posterior à perda. Se a leitura do relógio empatar, adiar para um
turno já existente em que haja tempo monotónico positivo, sem inventar loss+1,
alterar o relógio ou criar scheduler. A referência ao contexto prova ainda a
ordem causal; não se usa apenas uma desigualdade entre números de relógio.

Registar a identidade pendente antes de permitir uma conclusão de escrita;
o vínculo à reserva/ticket tem de tolerar conclusão imediata. Se a admissão
falhar, remover só a pendência exata criada. Recursos que não foram entregues
ao writer podem ser devolvidos; ticket aceito só termina pelo sinal físico.
Não adaptar o início de uma consulta velha nem reter resposta saudável para
promoção posterior. A primeira consulta está sujeita às mesmas quotas das demais.

Fora da janela não se originam consultas **de aprendizagem**. Up não torna
imediatamente elegível essa consulta como no comportamento temporal antigo.
Isto não desativa a capacidade obrigatória, parsing/handshake, manutenção da
sessão ou a resposta a QUERY recebida. A02/A03 conferirão a separação real.

### 5.2. Refresh, falhas e capacidade

Na mesma janela, o próximo refresh respeita a cadência herdada de 5 s após
sucesso. Falha lógica/timeout/BACKPRESSURED mantém a pausa herdada de 30 s e os
limitadores existentes. Não atribuir cooldown novo a um mero fecho da janela
por política nem apagar cooldown/backoff antigo para o contornar.

O limitador global conserva uma consulta de saída por 250 ms e o respondente
uma recebida por segundo por sessão. Não criar lista de espera: ausência de
capacidade mantém a operação não admitida ou a recusa herdada; o tick existente
reavalia apenas se a janela ainda está aberta. Libertar ticket, por si só, não
abre janela nem autoriza reaproveitar um QueryContext cancelado.

A revisão ADR deve conferir as âncoras de frequência/cooldown e a contabilização
da recusa nos limitadores reais; o incremento não os substitui por contadores
paralelos. Qualquer divergência material deve ser apresentada antes de código.
Não se promete latência entre mortes inferior a quotas/cooldown/fila/deteção.

## 6. Resposta: correlação antes de mutação

Receção e callback de escrita são caminhos distintos; o seu êxito não se confunde.

1. O transporte/codec validam framing e identidade segundo as regras existentes.
   O recebimento de uma SNAPSHOT não pode enfraquecer uma rejeição terminal de
   canal. Conteúdo recuperavelmente inválido continua local à operação afetada.
2. No owner, procurar a pendência pela SourceIdentity e requestId exatos.
   Uma resposta desconhecida/antiga não remove a pendência corrente da fonte.
3. Comparar por identidade o contexto capturado com o contexto atualmente aberto;
   conferir sobrevivente único, token, Session, lifecycle, instante e prazo.
   Uma consulta anterior à perda, à janela atual ou à substituição de sessão
   é inelegível mesmo que o payload seja válido e chegue depois da perda.
4. Com a correlação válida, validar geração e conteúdo completos, antes de tocar
   na cache/watermark: geração positiva e estritamente superior ao watermark
   dessa SourceIdentity; máximo63 entradas; IDs únicos; sem anunciante; hosts,
   portas, papéis, instâncias observadas e colisões segundo codec/cache herdados.
5. Admitir a observação com a **mesma queryStartedNanos**, SourceKey e geração
   aceites. Só após aceitação completa avançar watermark e concluir a pendência
   exata conforme o contrato herdado. Não fazer admissão parcial ou reparação.

D07e permanece explícito: se q1 antiga chega enquanto q2 está pendente, q1
não altera cache/watermark/TTL/cooldown de q2 e q2 ainda pode completar. Uma
resposta correlacionada mas inválida pode falhar a sua própria operação pelas
regras atuais; não marca como válido o conteúdo nem descarta outro pedido.

Callback de write/flush de q1 compara os campos/identidade capturados com a
pendência atual antes de qualquer efeito lógico. Liberta somente o ticket q1,
uma vez. Sucesso tardio de escrita não é anúncio aceito, não renova TTL e não
reabre contexto. Nem callback de sessão antiga nem cancelamento de future
derivado transferem a reserva ou a confirmação interna para q2.

### 6.1. Respondente independente

Responder não exige LossContext aberto nem candidato recíproco. Validar QUERY
da sessão corrente, prazo de resposta 2 s, frequência1/s e quotas existentes;
capturar no owner as **sessões diretas ACTIVE** atuais, não a cache. Capturar
geração positiva crescente por sessão; não dar wrap nem voltar a zero após
Long.MAX_VALUE. Sem geração nova representável, recusar a operação de descoberta
pelas regras locais a conferir, sem forçar reconexão de uma sessão saudável.

O mesmo writer/FIFO recebe18/19, sem prioridade ou segunda fila. A admissão
da resposta não promete receção/aprendizagem remotas. Perder uma adjacência
ao alvo antes da captura impede anunciá-la como ACTIVE.

## 7. Tempo, TTL, watermark e retenção

Usar durações monotónicas herdadas. Para intervalo d≤60 s, a validade é
`elapsed(now, start) < d`; a expiração inclui a igualdade. Não comparar somas
absolutas suscetíveis a overflow. A subtração/representação concreta e os vetores
de wrap serão conferidos em ADR; não se presume relógio com origem não negativa.
Intervalo fora do domínio monotónico suportado recusa admissão, sem renovar prova.

| Objeto/limite | Âncora que se conserva | O que não pode renovar |
| --- | --- | --- |
| QUERY 2 s | Criação da operação antes de enqueue | Espera de quota/fila depois da criação, write/flush e resposta. |
| SNAPSHOT de resposta 2 s | Observação local da QUERY válida no respondente | Fila do owner/writer e tentativa de flush. |
| Observação 60 s | queryStartedNanos do recetor | Receção tardia, abertura de janela, morte da fonte, omissão, seleção ou callback. |
| Tentativa de reparação 10 s | Início original da tentativa, limitado pelo TTL selecionado | DNS, dial, chegada do socket, mensagens ou prova mais nova. |
| Refresh 5 s / falha 30 s | Sucesso/falha definidos pelos limitadores herdados | Fecho/reabertura de janela ou ticket que acaba de libertar. |

Uma resposta tem de chegar estritamente dentro dos 2 s; no limite não aprende.
O TTL 60 s começa antes do enqueue, não 60 s após receção. Refresh é uma nova
operação, não uma extensão da antiga. Watermark pertence à SourceIdentity
atual e sobrevive a fechar/reabrir a janela. Só uma nova Session tem contexto
próprio de geração; não chamar o equivalente a Up para resetar a mesma sessão.

Fechar a janela ou retirar a fonte proíbe **novas admissões**, mas não apaga as
observações anteriormente aceites e válidas. A cache continua a expirar antes
de admitir, conserva omissões até TTL e resolve AVAILABLE/CONFLICT pelas regras
atuais. Esta separação permite usar a cache quando o grau chega a zero.

## 8. Reparação e revalidação após DNS

### 8.1. Prova que acompanha a tentativa

Ao selecionar em isolamento, manter a prova imutável originalmente aceita:
alvo, endpoint/papel, SourceKey, geração, queryStartedNanos e orçamento restante.
O facto de o sobrevivente ter caído ou de a janela estar FECHADA **não invalida
por si só essa prova**. Exigir janela ABERTA durante o recovery impediria
justamente a reparação após a segunda perda e viola a retenção herdada.

A prova deve ter sido aceite legitimamente, ainda estar dentro do seu prazo
original e apontar ao mesmo endpoint atualmente AVAILABLE/sem conflito.
Não exigir que a geração selecionada seja a última de toda a cache: um refresh
posterior não revoga automaticamente uma observação válida anterior. Mas essa
geração/prova mais nova também não pode prolongar o prazo da seleção antiga.
Conferir em ADR a representação real e o predicado já fornecido pelo recovery;
não inventar campo público novo ou alterar CandidateCache/OverlayRecovery nesta etapa.

### 8.2. Cadeia de guardas e pontos de compromisso

| Fronteira | Controlos no owner | Falha |
| --- | --- | --- |
| Antes de reservar saída/DNS | Nó operacional; 0 ACTIVE; saída ainda permitida pelo desempate/admissão; prova original válida; endpoint AVAILABLE; recursos dentro dos tetos | Sem tentativa reparadora inválida; diagnóstico/espera/backoff herdados. |
| Resultado DNS entregue ao owner | Contexto/token/requestId e resultado pertencem à tentativa ainda corrente; continua escolhida; nenhuma entrada vencedora a bloqueia; lifecycle, isolamento, prazo original e prova ainda válidos | Descartar resultado e terminar apenas a operação antiga. Não chamar connect. |
| Imediatamente antes de admitir o dial | Repetir a elegibilidade sensível a tempo, no mesmo turno, sem depender de um tick; endpoint resolvido corresponde à seleção e reserva ainda é a sua | Não iniciar um novo dial autorizado com prova expirada/conflitante/substituída. |
| Socket/evento/future de dial | Identidade e propósito da operação, vencedor atual, prazos e prova; reconciliar as ordens opened/future herdadas | Encerrar apenas handle perdedor/obsoleto; reserva física só termina pela barreira real. |
| Antes de enviar REPAIR_HELLO20 | Mesma tentativa válida e orçamento restante, isolamento e admissão escolhida | Nenhum HELLO tardio baseado na prova já inválida. |
| Antes de publicar ACTIVE/NeighborUp | Handshake/flush/capacidades e todas as guardas herdadas ainda válidas | Não promover; nunca substituir ACTIVE saudável por conclusão antiga. |

O controlo novo requerido ao gestor fica **depois de DNS e antes da chamada que
admite o dial**, imediatamente com a guarda da tentativa. Um callback de DNS
não se torna válido só porque a tentativa ainda está no mapa ou o seu prazo
genérico de conexão não terminou. O TTL da prova pode terminar primeiro.
O restante autorizado é o mínimo entre os10 s desde o início da tentativa e
os60 s desde queryStartedNanos da prova selecionada, ambos descontados até
o instante atual; restante zero recusa. Nenhuma das duas âncoras muda após DNS.

O ponto de autorização do dial é a ação serial imediatamente anterior à sua
submissão à rede. Uma expiração já ocorrida nesse ponto implica zero chamadas
de dial, ainda que o tick não tenha corrido. Após uma admissão válida, a operação
é recurso em curso: invalidar não desfaz um syscall já autorizado nem liberta
reserva antecipadamente; impede HELLO/promoção tardios e exige cleanup real.
A06 da revisão ADR conferirá onde esse ponto/barreira existem na API real;
não se promete uma guarda no transporte ou worker que não esteja ligada.

A guarda a reusar tem de preservar a prova original e o propósito **reparador**.
Não aplicar o limiar0 ou a existência de cache a DNS/dial da reconexão configurada.
Nenhuma renovação de candidato, regresso de capacidade ou callback pode trocar
o prazo/prova do contexto pendente. Não criar TTL/tentativa novos no resolver.

### 8.3. Corridas exigidas

- Selecionar S, suspender resolução, avançar para o TTL exato e concluir DNS
  antes do próximo tick: zero chamadas reparadoras de connect/HELLO/Up.
- No mesmo intervalo, tornar o alvo CONFLICT/alterar endpoint, restaurar ACTIVE,
  escolher entrada concorrente, substituir tentativa ou iniciar shutdown:
  o resultado velho não autoriza dial nem limpa o contexto vencedor.
- Se o dial foi legitimamente admitido antes de expirar, terminar o recurso
  depois da expiração não autoriza HELLO/Up. Cobrir evento opened antes/depois
  do future e sucesso/falha/cancelamento lógico, preservando as reservas reais.
- Renovar a observação enquanto DNS está suspenso: não ampliar a validade nem
  reiniciar os 10 s originais da tentativa; expirando a prova selecionada, recusar.

## 9. Limites físicos, justiça e shutdown

| Recurso/política herdada | Limite/garantia a preservar |
| --- | --- |
| Descoberta lógica |1 consulta pendente por sessão, 2 por nó e2 respostas pendentes. |
| Escritas extra físicas |4 tickets globais, incluindo expirados/retirados ainda em fila/escrita. |
| Fila TCP | Mesma Q+inFlight; margem M=1; quota extra enfileirada1, incluindo transferência até publicação inFlight; sem bypass/FIFO paralelo. |
| Cache/snapshot |128 IDs × 4 fontes; snapshot até63 entradas; rejeitar saturação sem desalojar observação válida. |
| Manutenção | Tick existente de 100 ms, uma tarefa periódica física/um evento pendente; sem timer por contexto. |
| Frequência | Saída250 ms, entrada1 s/sessão, refresh5 s, falha 30 s; sem reset por janela. |
| Reparação |1 tentativa autónoma, 2 admissões reparadoras de entrada pendentes; grau≤min(C, 63), dinâmicas≤min(C, 16), C/B/R já aprovados. |
| Diagnóstico | Enums/vistas limitadas existentes, sem log por amostra; não aumentar retenção para guardar um histórico de perdas. |

O novo contexto não acrescenta reservas. O transporte continua a possuir os
tickets de escrita e as barreiras de dial físicas. O cancelamento da autorização
retira só o direito de mutar/aprender; não libera o writer e não reclama uma
conexão inexistente como fisicamente terminada.

Shutdown conserva o único prazo global restante; parar primeiro admissões,
invalidar contextos, manter callbacks terminais aptos a concluir recursos próprios,
e terminar owner/workers pelo fluxo existente, fora do owner/locks. Sem budgets
adicionais ou repetidos. Timeout físico é pendência explícita, não sucesso.

## 10. Segurança, compatibilidade e não-objetivos

Pares continuam cooperativos no laboratório: SourceKey/token/requestId provam
correlação local, não autorização criptográfica de terceiros. O destino do
REPAIR_HELLO valida a sessão/capacidades/endpoint e limites atuais, sem exigir
cache recíproca ou conhecer o LossContext remoto. A origem valida a sua prova.

Sem alteração de wire, máscara, números18/19/20/6, framing, normalização de host,
configuração, bootstrap, routing, monitorização ou vídeo. Bootstrap continua
apenas descoberta inicial configurada, sem consultas novas após REGISTER_OK.
Um respondente pode anunciar uma aresta reparada apenas quando ela é ACTIVE.

Preservar APIs/construtores/projeções existentes. As vistas candidates/snapshot/
recoveryStatus descritas no planeamento são fontes previstas de observação,
mas a disponibilidade dos campos necessários à prova temporal/RepairStarted
terá de ser confirmada em ADR. Não criar instrumentação de produção ou afirmar
que um getter público de LossContext já existe. Testes controlados podem guardar
eventos nos portos que forem realmente disponíveis e identificados.

Persistência é somente o estado volátil limitado já descrito. Não se adicionam
dependências, permissões, processos ou execução CORE. Conectividade TCP não é
prova de continuidade de vídeo; a regressão posterior protege os consumidores.

## 11. Oráculos D01–D24 e ligação a V-035/M01–M24 — não executados

Cada D corresponde ao M de igual número do Model; subcasos não substituem
asserções históricas. Usar relógio e owner manuais, DNS/transporte/writer
controlados para ordenar os eventos, e identificar essas fixtures separadamente
das JVMs/sockets reais. Não gerar expectativas pelo codec de produção.

| D/M | Concretização futura do oráculo |
| --- | --- |
|01 | Arranque0: cache sem candidatos novos, sem consulta aprendizagem nem dial reparador fabricado. |
|02 | Up0→1 e vários ticks: fechado; um vizinho inicial não equivale a perda. |
|03 | Arranque saudável2/3: nenhuma admissão pré-perda/oculta; responder a queries alheias continua possível. |
|04 | Perdas3→2→1 num grafo não losango, papéis/configuradas/reparadas; marcador só no segundo Down corrente. |
|05 | Down de conexão substituída/negociação/perdedor mantém fonte/grau/contexto novos. |
|06 | NODE_LEAVE remoto e falha confirmada abrem em2→1; suspeita/erro antes de ACTIVE não abrem. |
|07 | Ordens shutdown-before-Down e Down-before-shutdown; zero novas operações após PARADA e cleanup limitado. |
|08 | Query com nova identidade, contexto e SourceKey; clock empatado adia, só início real posterior serve de âncora. |
|09 | q1 antiga chega durante q2 atual; não remover q2/watermark/TTL, q2 ainda completa; D07e em sessão configurada/reparada. |
|10 | Último Down antes/depois de aceitar resposta: antes recusa; depois retém claim e pode selecionar até TTL. |
|11 | Redundância restaurada cancela lógico, preserva cache/tickets; write/response tardios não aprendem. |
|12 | Fechar/reabrir na mesma SourceKey conserva watermark/cooldown; somente novo contexto/query após nova perda. |
|13 | Substituir sobrevivente1→1/Down1→0+Up0→1: sem migração de crédito; Session antiga inerte. |
|14 | Refresh 5 s, quota250 ms, entrada1 s, timeout2 s, falha 30 s e saturação4 tickets; liberar físico não abre janela. |
|15 | Respondente saudável/cache vazia fornece apenas sessões diretas ACTIVE; retirar adjacência antes da captura omite o alvo. |
|16 | Conteúdo inválido completo, geração0/velha/MAX, identidade/framing e ping concatenado: garantias antigas, watermark sem reset. |
|17 | Expirar no limite2 s/60 s desde início, filas e wrap monotónico; omissão/retenção; conflito/saturação128×4 sem desalojar válidos. |
|18 | Sem candidato/intervalo insuficiente entre mortes: diagnóstico de isolamento, zero DNS/dial reparador sem prova e zero bootstrap novo. |
|19 | DNS suspenso; expirar/conflitar/mudar endpoint/refresh ou perder isolamento; concluir antes do tick e contar zero connect inválido. |
|20 | Dial já admitido: invalidar e variar opened/future/HELLO/flush; zero promoção tardia, recursos próprios até término físico. |
|21 | Callback de consulta/ticket/Session/tentativa antigo não liberta reserva nova; limites e sessões saudáveis permanecem. |
|22 | Losango JVM/TCP real, bootstrap parado, matar R1/R2 nas duas ordens; query posterior ao Down, cache/proveniência em C, sem reparação com1 ACTIVE, depois RepairStarted local e aresta única. |
|23 | Assimétrico JVM/TCP, IDs em ambas as ordens: C aprende R1 entre mortes, R1 pode responder/admitir sem reciprocidade; S–R1 conserva connectionId/zeroDown. |
|24 | V-033/V-034 pertinentes e clean verify JDK21; migrar só pré-condições de aprendizagem precoce, preservar parser/fixtures, FIFO/flush/caps, unilateralidade/saídas simultâneas e reconexão configurada. |

O positivo TCP exige aceitar a resposta entre mortes, com queryStartedNanos
posterior à primeira perda, não só uma aresta final criada pelo outro extremo.
Controlar a ordem de deteção numa prova local do iniciador C e executar também
o caso concorrente com o desempate aprovado. Preservar processos/instanceIds
sobreviventes e identificar a falha real injetada. Negativos conservados em
diretórios novos, sem aumentar prazos ou simplesmente repetir até verde.

Manual humano aplicável futuro: dois grafos, cache inicial vazia, bootstrap
parado, primeira morte/consulta/aceitação sem dial extra, segunda morte e seleção
local, assimetria e sessões saudáveis, fecho físico. Fixar JAR/fontes/hash na
fase Test e exigir repetição humana **antes de aprovar Test**. Não executar agora.
Os1721 testes históricos e manuais antigos não provam a nova sequência temporal.

## 12. Conferência obrigatória em ADR e âmbito

| Item | Conferir nas APIs reais antes de Implement |
| --- | --- |
| A01 | Sessão corrente, grau antes/depois, causas de perda/stop e ordem de publicação do gestor; contexto não abre no Up/Down obsoleto. |
| A02 | Ponte owner→descoberta e fechamento síncrono da autorização sem novo owner/timer/fila; estado por Session e watermark preservados. |
| A03 | QueryContext/requestId/token, instante pré-enqueue, cancelamento e callbacks; manter D07e e os limitadores herdados. |
| A04 | Responder independentemente da autorização local com vizinhos diretos; geração sem wrap e distinção conteúdo/identidade/framing. |
| A05 | Prova selecionada, TTL original e endpoint/conflito: disponibilidade de predicado que não exige fonte/janela ainda ativa nem amplia prazo com refresh. |
| A06 | Callback de resolução e ponto imediatamente anterior à admissão de connect, barreiras opened/future e guardas HELLO/Up; preservar propósito configurado/reparador. |
| A07 | Recursos físicos lógicos, FIFO/tickets/quotas e orçamento global de shutdown; cancelamento não é liberação física. |
| A08 | Observabilidade e portos reais para os oráculos, consumidores V-033/V-034 afetados, compatibilidade e allowlist exata. |

Produção futura continua limitada a **NeighborManager.java e NeighborDiscovery.java**.
Testes previstos do ADD: NeighborDiscoveryTest, NeighborManagerTest e
OverlayRecoveryTest; documentação de contrato em docs/07. Outros testes só se
dependem diretamente do momento antigo, com apresentação concreta prévia do
ajuste. Não alterar CandidateCache/OverlayRecovery/OverlayNode/transport/codec
ou outra fundação por inferência. Uma ponte/guarda/projeção ausente é motivo
para apresentar impedimento e proposta de contrato/âmbito antes de código.

A revisão ADR deverá propor o delta temporal exato de ADR-034/035 e das referências
históricas de aprendizagem prévia. Não reabre Q-C-20 nem confiança unilateral,
desempate ou protocolo; G-EXTRA-ADR só se satisfaz pela aprovação própria dessa
revisão. Não se declara satisfeita pela aprovação de Model/Q-C-61/62.

## 13. Estado para checkpoint

Design pronto para revisão, não aprovado. Model aceito; apenas model em
stages_completed e current_stage=design. LOCAL-01 resolvida pelo patch autorizado
e V-ADD real com 0 erros; originais e negativos preservados. V-035/M01–M24/D01–D24,
regressões pertinentes/V-033/V-034/JDK21, manual humano antes de Test, revisão
técnica final e integração continuam por executar/reconciliar na fase própria.
Não inferir revisor atribuído a partir de outro IMP. Fechos históricos intactos,
R17 e recusa original de Play sem causa exata estabelecida.
Sem ADR/Implement/Test, Java/Maven/build/GUI/CORE, fecho, commits, push ou outro IMP.

## Aprovação de Design — 2026-12-03T11:51:18Z

Utilizador aprovou o Design e autorizou apenas revisão ADR A01–A08 nas APIs reais.
As menções a Design não aprovado acima preservam o checkpoint histórico.
LOCAL-01 validada resolvida; G-EXTRA-ADR depende da aprovação temporal própria.
Dois caminhos de produção previstos; qualquer impedimento/ampliação antes de código.
Sem Implement, fecho, commits ou push.

## Contratos/âmbito formalizados antes de Java — 2026-12-03T12:23:11Z

ADR-037 e Q-C-63/64 aceites: validação integral do snapshot não é transação
de todos os claims; watermark conserva semântica do protocolo. DiscoveryAccepted
conforme docs/07, campos imutáveis/limitados e prova dos alvos AVAILABLE.
Produção: NeighborManager.java e NeighborDiscovery.java. Testes autorizados:
NeighborDiscoveryTest,NeighborManagerTest,OverlayRecoveryTest,OverlayNodeMonitoringTest,
routing/RecoveryTest e integration/MultiStreamIntegrationTest. Somente migração
temporal nos consumidores, preservando asserções e prazos. As propostas
anteriores acima são histórico; este é o âmbito aprovado para Implement apenas.

## Q-C-65 — exceção de teste autorizada antes da aplicação (2026-12-03T12:51:25Z)

Acrescentado **app/OttApplicationTest.java**, nono caminho Java (2produção/7testes).
Somente o patch exclusivo já apresentado em
`experiments/construction/036-overlay/implement-01/q-c-65-proposal/resolution.patch`.
D11a mantém handshake rejeitado, único Up saudável, neighbors/recovery/CLI/help,
bootstrap parado, fecho e prazos. Não exigir cache rejection sem perda ACTIVE;
acrescentar os dois oráculos negativos propostos. Não muda contrato de produção,
protocolo, bibliotecas ou as outras seis classes. Negativos anteriores preservados.
Aprovação só de âmbito/patch em Implement; Test/manual/fecho não autorizados.
V-035 consolidado, manual humano antes de aprovar Test, revisão final/integração
continuam pendentes; D11a histórico/R17/recusa original sem causa exata estabelecida.
