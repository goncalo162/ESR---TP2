---
unit: "002-overlay"
bolt: "036-overlay"
stage: "model"
status: "accepted"
created: "2026-12-03T11:26:54Z"
updated: "2026-12-03T11:38:28Z"
---
# IMP-036 — Modelo de aprendizagem após perda de redundância

## 1. Contexto delimitado e autoridade

Modelo documental para [IMP-036](../../../add.md#imp-036),
[TASK-035](../../../docs/tasks/PHASE-02/TASK-035.md) e
[história008](../../intents/001-ott-streaming/units/002-overlay/stories/008-aprender-candidatos-apos-perda-de-redundancia.md).
A [especificação de origem](../../intents/001-ott-streaming/units/002-overlay/aprendizagem-tardia-de-candidatos-a-reparacao.md)
é a descrição documental inspecionada no planeamento, não uma inspeção de APIs
efetuada nesta etapa. Não se leram nem analisaram fontes Java ou testes.

A autorização atual é apenas Model, pela opção1. Este documento e Q-C-61/62
estão **propostos para aprovação**, sem Design/ADR/Implement/Test aprovados.
O arranque do bolt não aprova a revisão temporal da ADR-035.

O domínio é o conhecimento local de candidatos e a sua elegibilidade após
perda de uma sessão direta confirmada. A contagem é local, em qualquer topologia;
não há cálculo de redundância por stream, destino ou caminho global.

O ADD já fixa dois limiares independentes:

- **Aprendizagem:** uma perda confirmada reduz o grau direto ACTIVE de pelo
  menos dois para exatamente um. O sobrevivente fornece uma resposta nova.
- **Reparação autónoma:** zero ACTIVE, preservando a decisão Q-C-20 e a
  admissão cooperativa de [ADR-035](../../../add.md#adr-035). Não é preciso
  isolamento, cache recíproca ou intenção de saída no destino saudável.

São preservados os limites e a identidade de [ADR-034](../../../add.md#adr-034),
o TCP v2 único, os tipos18/19/20/6 existentes e os marcos históricos V-033/V-034.
Aprender não cria uma ligação, não inicia DNS/dial reparador e não repõe o grau
inicial. Reconexão configurada continua pelo contrato já aprovado.

## 2. Linguagem ubíqua

| Termo | Significado |
| --- | --- |
| Vizinho direto ACTIVE | Par com sessão corrente confirmada no owner local. Sessão em negociação/fecho, tentativa e candidato não contam. |
| Grau local | Número de IDs distintos com essa sessão ACTIVE; inclui sessões configuradas e reparadas, em qualquer papel overlay. |
| Perda confirmada | Remoção da sessão ACTIVE corrente, processada pelo owner. Suspeita, falha de uma tentativa ainda não ativa e callback antigo não bastam. |
| Perda elegível | Perda que satisfaz o limiar do ADD e a política de causa proposta em Q-C-61. |
| Sobrevivente | Única sessão ACTIVE imediatamente após essa perda; identidade inclui conexão e token, não só nodeId. |
| Janela de aprendizagem | Autorização local contextual para admitir consultas e aprender pelo sobrevivente; proposta Q-C-62. Não é uma lease do candidato. |
| Consulta pós-perda | Nova operação correlacionada, criada/admitida depois da perda elegível, com prazo e âncora próprios. |
| Observação | Endpoint anunciado, instância observada e prova da fonte/consulta/geração, com TTL local original. |
| Retenção | Manter uma observação já aceite até ao seu TTL, mesmo após perder a fonte ou fechar a janela. Não é autorização para aceitar outra resposta. |
| Isolamento | Zero ACTIVE local; não prova partição global, falha física ou falta de alcance IP. |

## 3. Entidades e objetos de valor

| Entidade/valor | Identidade e propriedades | Regra |
| --- | --- | --- |
| Vista de vizinhança | Execução local, conjunto de sessões ACTIVE correntes, estado de shutdown | Só o owner serial a altera; contar IDs uma vez, depois de validar a identidade do evento. |
| Identidade da fonte | SourceKey herdada: nodeId, instanceId, connectionId e token HELLO | Uma Session substituta é outra fonte, mesmo com nodeId/endpoint/instanceId iguais. |
| Contexto de perda | Perda da sessão corrente, ordem/instante local, sobrevivente exato e execução local | No máximo um contexto autorizado; não criar histórico ilimitado de perdas. Não é campo novo no wire. |
| Autorização de aprendizagem | Contexto de perda e estado ABERTA/FECHADA/PARADA | ABERTA exige exatamente o sobrevivente original ACTIVE e nó ainda operacional. |
| Consulta correlacionada | Fonte, contexto de perda capturado localmente, queryId/requestId, token, início monotónico, prazo lógico | Consulta anterior à perda nunca pode adquirir autorização retroativa. Uma resposta antiga não consome a consulta nova. |
| Snapshot de vizinhos | Geração e lista limitada de adjacências diretas ACTIVE do respondente | Não incluir candidatos da cache nem inferir adjacências de outro salto. |
| Observação de candidato | ID alvo, endpoint/papel, instância observada, SourceKey, geração, início e aceitação da consulta | TTL contado desde o início da consulta. Instância observada é pista, não autenticação nem garantia de alcance. |
| Seleção de reparação | Alvo, endpoint e prova/geração/âncora da observação selecionada, contexto da tentativa | Não trocar a prova por uma mais recente nem reiniciar o prazo silenciosamente durante a tentativa. |

O marcador do contexto é local. Não se propõe novo payload, geração de protocolo,
catálogo global, tabela de permissões ou prova criptográfica. A geração do
snapshot e o watermark da SourceKey atual continuam independentes da janela.

## 4. Agregados, serviços e repositórios conceptuais

1. **Vizinhança e autorização de aprendizagem.** Agregado serial de sessões
   correntes, ciclo de vida e contexto de perda. Produz uma decisão coerente
   de abrir/fechar a janela antes de admitir trabalho novo. A fonte de verdade
   é a vista local do gestor, não contadores copiados por um owner paralelo.
2. **Descoberta.** Consultas, respostas, watermarks e reservas existentes.
   Liga uma consulta elegível ao contexto capturado e separa aprender de
   responder. A sua fonte de snapshots é a vizinhança direta confirmada.
3. **Cache de candidatos.** Observações imutáveis/proveniência e projeções
   AVAILABLE/CONFLICT/ausente. Conserva a retenção, normalização e limites
   existentes. Fechar a janela não apaga observações válidas.
4. **Reparação existente.** Consome uma seleção apenas em isolamento. Valida
   novamente a prova nas fronteiras irreversíveis e mantém a política de
   uma tentativa, admissão unilateral, desempate, recursos e backoff do IMP-035.

Serviços conceptuais: observar perda corrente; avaliar aprendizagem; admitir
consulta pós-perda; responder pelo grafo direto; aceitar snapshot correlacionado;
expirar/selecionar observações; validar a seleção antes de DNS/dial/handshake/Up;
parar admissões e terminar recursos. São responsabilidades, não APIs Java
presumidas ou propostas de novos componentes físicos.

Repositórios conceptuais em memória: vista corrente de sessões, contexto único,
pendências de descoberta e cache limitada. Operações necessárias: obter vista
coerente no owner; consultar/cancelar a pendência exata; aceitar uma observação
inteira; expirar e obter candidatos; conferir a prova selecionada. Sem persistência,
BD, histórico de snapshots, nova thread, novo scheduler ou bootstrap adicional.
As APIs reais e a viabilidade nos dois caminhos de produção serão conferidas em ADR.

## 5. Q-C-61 — proposta de causas e identidade do gatilho

**Recomendação para aprovação:** contar qualquer perda confirmada da sessão
ACTIVE corrente enquanto o nó está a operar: fecho/EOF/falha/timeout reconhecido
pelo ciclo de vida existente, incluindo saída remota NODE_LEAVE. Não exigir uma
morte abrupta: ambas as saídas retiram a redundância local. Não criar deteção
de falhas, motivos de evento ou APIs de classificação novos por inferência.

Não abrem a janela: shutdown/stop local, suspeita ainda não confirmada, erro de
tentativa/HELLO que nunca chegou a ACTIVE, Down de conexão substituída, limpeza
de uma duplicata/perdedor e callbacks antigos. Uma substituição de sessão não
pode ser apresentada como perda adicional de um vizinho corrente.

O papel do sobrevivente e a origem configurada/reparada da sessão não alteram
o limiar. Arrancar com um vizinho não é uma perda. Se o nó ganhar um segundo
vizinho e depois o perder legitimamente, a transição2→1 passa a ser elegível.
Uma perda3→2 não abre aprendizagem; perdas serializadas3→2→1 abrem só na segunda.
Não condensar eventos para fabricar uma perda que o owner não observou.

Alternativa: restringir a falha abrupta e excluir NODE_LEAVE. Introduz uma
distinção que o limiar geral do ADD não exige e pode bloquear o mesmo estado
de degradação após uma saída normal. Requereria decisão explícita e conferência
dos motivos realmente disponíveis. **Q-C-61 não está aprovada.**

## 6. Q-C-62 — proposta da janela, refresh e regresso da redundância

**Recomendação para aprovação:** manter a janela enquanto houver exatamente
uma sessão ACTIVE, a mesma sobrevivente capturada na perda elegível, e não
houver shutdown. Não acrescentar um prazo de janela ou orçamento novo.

- Admitir uma consulta nova quando as quotas atuais permitirem. Manter a
  cadência existente de5 s para refresh após sucesso, a quota de saída 250 ms,
  o prazo lógico2 s e cooldown 30 s após falha. Não prometer prioridade ou
  aprendizagem imediata se faltarem recursos ou o intervalo entre mortes for curto.
- Cada refresh é uma consulta nova do mesmo contexto, com novo início efetivo
  e geração estritamente posterior da fonte. Não reusar uma resposta pré-perda
  nem atribuir nova data de início a uma consulta já existente.
- Ao regressar a pelo menos dois ACTIVE: fechar a janela e invalidar logicamente
  as pendências de aprendizagem desse contexto. Uma resposta tardia não aprende,
  mesmo que a sessão sobrevivente ainda esteja ligada. Reservas físicas mantêm-se
  até conclusão efetiva. Não fechar o TCP saudável para cancelar a consulta.
- Ao passar a zero ACTIVE: fechar a aprendizagem, não aceitar respostas ainda
  em voo e permitir ao recovery consultar só observações anteriormente aceites
  e ainda válidas. A morte da fonte não apaga nem renova essas observações.
- Se a sessão única for substituída, o contexto não migra para a nova Session.
  Um novo Up0→1 sem nova perda elegível não reabre a janela. Se houver depois
  redundância e outra perda elegível, nasce um novo contexto.
- Uma nova janela na mesma SourceKey conserva o watermark e os prazos das
  observações já aceites. Não reiniciar geração/token nem limpar backoff para
  obter capacidade. Fecho por política não constitui, por si só, falha do peer.

Refresh válido pode atualizar uma observação segundo o contrato herdado, com
o TTL ancorado no início **da nova consulta**. Não estende retroativamente a
validade da consulta antiga ou de uma seleção de reparação em curso.
Observações aceites numa janela anterior podem permanecer na cache até ao TTL,
inclusive após regressar a redundância; isto não é nova aprendizagem saudável.

Alternativa: uma única consulta após cada perda, encerrando ao completar/falhar.
É mais restritiva, mas uma saturação/resposta perdida ou intervalo longo até à
segunda perda esgota a oportunidade; pediria nova perda para atualizar a cache.
**Q-C-62 não está aprovada.** Design concretizará o agendamento dentro da escolha
aprovada e distinguirá consultas de aprendizagem de outras obrigações do protocolo.
O modelo não desativa handshake, probes, parsing nem a capacidade de responder.

## 7. Eventos e transições

| Evento validado no owner | Janela e conhecimento | Reparação autónoma |
| --- | --- | --- |
| Arranque0/Up0→1/Up1→2 | FECHADA; nenhum crédito por estado inicial ou Up | Só a política existente em zero; sem candidato, isolamento explícito. |
| Down corrente3→2 ou maior grau residual | Não abre; se já fechada continua fechada | Não inicia. |
| Perda elegível≥2→1 | ABERTA, contexto novo e sobrevivente exato; consulta pré-perda inelegível | Não inicia. |
| Snapshot válido na janela | Admissão atómica de observações após todos os controlos | Não inicia por aprender. |
| Timer/capacidade disponível na mesma janela | Permite nova consulta sujeita a cadência/quotas; não equivale a uma consulta já enviada | Não inicia. |
| Up que restaura redundância | FECHADA, pendências antigas inertes, observações aceites retidas até TTL | Não inicia; sessões saudáveis conservadas. |
| Down1→0 | FECHADA, pendências dessa fonte inertes, cache não renovada | Pode selecionar prova válida, por Q-C-20. |
| Fonte substituída/Down antigo | Sem transferência de crédito; evento antigo não altera contexto corrente | Não invalida uma sessão nova por evento antigo. |
| Resposta inválida, obsoleta ou fora da janela | Sem admissão/renovação; conservar pendência nova e watermark contra resposta velha | Não cria nem legitima dial. |
| Shutdown local | PARADA, cancelar admissões e pendências lógicas | Parar; orçamento global restante e reservas físicas preservados. |

Servir uma QUERY válida é independente da janela do **respondente**. Um nó que
nunca perdeu redundância e tem cache vazia pode responder, anunciando as suas
adjacências diretas ACTIVE nesse instante. Não exige aprendizagem recíproca.

## 8. Invariantes de correlação, tempo e recursos

1. O evento tem de identificar a sessão ACTIVE corrente antes de mudar a vista.
   A perda, escolha do sobrevivente, estado da janela e admissão posterior são
   serializados no owner; não se reconhece uma perda a partir de uma leitura
   atrasada de snapshot nem de um contador agregado sem identidade.
2. Para aprender: fonte/sessão/token correntes, janela ainda ABERTA com o mesmo
   contexto, nova consulta efetivamente iniciada depois dessa perda, requestId
   pendente exato, prazo ainda válido e geração nova. Não basta a resposta chegar
   depois da perda. Um empate de leitura do relógio não autoriza reclassificar uma
   consulta anterior: admitir a nova quando o instante monotónico for posterior,
   sem fabricar timestamp ou deslocar artificialmente a âncora. Design fixa as
   comparações e o oráculo de empate/wrap, conservando a ordem causal do owner.
3. Validar o snapshot inteiro antes de alterar cache/watermark: geração positiva
   e estritamente crescente, IDs únicos, ausência do anunciante na lista, hosts,
   portas e papéis válidos, instâncias observadas válidas e no máximo 63 entradas.
   Preservar filtragem de self/configurados e colisões protegidas da cache.
4. Resposta de consulta/token/Session/geração antigos não remove nem conclui a
   consulta nova, não avança watermark e não altera TTL. Preservar D07e, inclusive
   quando existe uma consulta nova pendente na mesma conexão. Não confundir
   descarte da descoberta com enfraquecimento de identidade/framing do codec.
5. Início efetivo da consulta é a âncora: aceitar apenas antes do prazo 2 s;
   observação válida apenas enquanto não decorridos60 s desde esse início.
   No limite exato expira. Fila, parsing, receção, perda da fonte, mudança de
   janela e seleção não rejuvenescem a observação. Omissão posterior não a
   renova nem a elimina antecipadamente. Aritmética monotónica herdada, sem wrap
   de geração; não resetar watermark da mesma Session ao abrir outra janela.
6. Seleção exige AVAILABLE, endpoint coerente e prova válida; conflito de
   endpoint/papel/IDs torna inelegível. O prazo e a geração selecionados acompanham
   a tentativa. Uma observação mais nova não amplia silenciosamente esse prazo.
7. Revalidar isolamento, lifecycle e prova exata antes de lançar resolução e
   novamente no callback, **antes do dial**, mesmo sem tick intermédio. Revalidar
   antes de REPAIR_HELLO e da promoção a ACTIVE. Se expirou durante DNS, não abrir
   TCP; se o TCP já existia ao expirar, não autorizar HELLO/Up tardios com essa prova.
   Recurso tardio pertence ao contexto antigo e não elimina o vencedor atual.
8. A tentativa conserva o orçamento 10 s limitado pelo TTL original, as reservas,
   backoff, desempate e no máximo uma saída autónoma do IMP-035. Ausência de
   candidato não provoca DNS/dial de fallback nem consulta adicional ao bootstrap.
9. Cache 128 IDs × 4 fontes, expiração antes de admitir, saturação sem desalojar
   observações válidas. Uma consulta lógica por sessão, duas consultas e duas
   respostas lógicas por nó, quatro tickets físicos; cancelar não liberta antes
   da conclusão física. Frequências/cooldowns herdados, sem bursts ou novas filas.
10. Preservar duas admissões reparadoras de entrada pendentes, grau ACTIVE até
    min(maxConnections, 63), entradas dinâmicas até min(maxConnections, 16), um
    TCP por par e as sessões saudáveis. Um destino saudável pode atender o isolado
    sem apagar S–R1, sem aprendizagem recíproca e sem abandonar HELLO configurado.
11. O shutdown fecha a aprendizagem antes de consumir eventos de fecho locais,
    invalida trabalho lógico e conserva o mesmo orçamento restante de terminação.
    Não reclama sucesso físico apenas por timeout/cancelamento lógico.

Os controlos acima são invariantes do domínio e do contrato herdado/proposto;
não demonstram que uma determinada API já os suporta. Em ADR deve conferir-se
especialmente a transmissão do contexto local e da prova selecionada até ao
callback de resolução, dentro dos dois caminhos de produção previstos. Qualquer
necessidade de ampliar âmbito será apresentada **antes** de código.

## 9. Cenários narrativos

**Losango S–R1/R2–C.** Começar com cache sem S em C e quatro adjacências
confirmadas. Parar o bootstrap. Perder R1: C observa2→1 e consulta R2 depois da
perda; R2 divulga S apenas se R2–S ainda estiver ACTIVE. C aceita S com essa
proveniência, mas não abre C–S. Perder R2 dentro do TTL: C observa1→0 e pode
iniciar a reparação local para S. Repetir trocando os relays. A mera existência
da aresta final não prova quem selecionou/iniciou; observar RepairStarted em C.
Em saídas simultâneas manter o desempate aprovado, sem substituir ACTIVE; testar
também a ordem de deteção que prova a iniciativa de C isoladamente.

**Assimetria S–R1–R2/R3–C.** Perder R2: C aprende R1 através de R3 enquanto
R3–R1 está ativa. R1 perdeu uma de três adjacências, mantém duas e pode não ter
janela nem candidato C. Perder R3: C fica isolado e inicia R1–C; R1 ainda tem S
e pode admitir unilateralmente, preservando o connectionId de S–R1. Exercitar
ambas as ordens de IDs, sem impor menor ID à iniciativa de REPAIR_HELLO.

**Sem aprendizagem entre perdas.** Se o último sobrevivente cai antes de uma
resposta válida, se já não tem adjacência ao alvo, se há conflito/saturação ou o
TTL expirou, não há sucesso prometido. C fica explicitamente isolado e limitado,
sem fabricar candidato de uma resposta saudável/pré-perda nem recorrer ao bootstrap.

## 10. Oráculos propostos V-035 / M01–M24 — não executados

| Caso | Observação futura |
| --- | --- |
| M01 | Arranque com0 ACTIVE/cache vazia não inventa candidato; isolamento não abre aprendizagem. |
| M02 | Arranque com1 ACTIVE mantém janela fechada, mesmo após vários ciclos; Up0→1 não é perda. |
| M03 | Arranque saudável com2 ou mais: sem aprendizagem prévia/oculta nem promoção posterior de resposta já recebida. |
| M04 | Graus3→2→1: apenas a segunda perda abre; topologia diferente do losango, papéis e sessões configuradas/reparadas. |
| M05 | Down de conexão antiga, sessão a negociar ou duplicata não muda grau/contexto da sessão corrente. |
| M06 | Causas Q-C-61: perda confirmada abrupta e NODE_LEAVE remoto; suspeita e erro antes de ACTIVE não contam. |
| M07 | Shutdown local/ordens loss-stop não lançam nova aprendizagem ou reparação nem quebram orçamento. |
| M08 | Query nova após a perda, ligada ao sobrevivente/token/SourceKey/contexto; testar empate de clock sem timestamp fabricado. |
| M09 | Consulta anterior à perda e resposta antiga durante pendência nova não aprendem nem consomem a nova; D07e intacto. |
| M10 | Down1→0 fecha janela; resposta em voo recusada; observação anteriormente aceite retida só até TTL. |
| M11 | Regresso de redundância fecha janela; resposta tardia inerte, TCP saudável e reservas físicas preservados. |
| M12 | Nova perda2→1 na mesma Session: novo contexto/consulta, watermark e TTL antigos não resetados. |
| M13 | Substituir o único sobrevivente não transfere crédito; Up0→1 ou troca1→1 sem perda elegível mantém fechado. |
| M14 | Janela/refresh Q-C-62 respeitam5 s/250 ms/2 s/30 s e capacidades; cancelamento não cria quota física nem burst. |
| M15 | Respondente com aprendizagem fechada/cache vazia responde com adjacências diretas ACTIVE, nunca retransmite cache. |
| M16 | Snapshot completo inválido, geração antiga/MAX e identidade/framing: rejeições herdadas, mesma conexão saudável quando aplicável. |
| M17 | TTL exato60 s desde query, prazo lógico2 s, omissão, perda da fonte, conflito e cache 128×4; não rejuvenescer. |
| M18 | Zero ACTIVE sem candidato válido: zero resolução/dial inválidos, isolamento explícito e zero novo bootstrap. |
| M19 | Selecionar válido, suspender DNS, expirar/invalidar prova e concluir antes do tick: zero novo TCP. Prova nova não amplia a seleção antiga. |
| M20 | TCP já pendente quando expira prova/perde contexto: zero REPAIR_HELLO/ACTIVE tardios, só cleanup próprio. |
| M21 | Saturação lógica/física, callback de escrita antigo, substituição de Session e desligamento; limites/tentativas/sessões saudáveis intactos. |
| M22 | Losango TCP/JVMs reais, bootstrap parado, R1/R2 em ambas as ordens; query depois da primeira perda, cache em C, zero dial com1ACTIVE e RepairStarted local na segunda. |
| M23 | Grafo assimétrico/IDs nas duas ordens; C aprende R1 entre mortes e repara, mesmo sem cache recíproca; S–R1 conserva connectionId/zeroDown. |
| M24 | V-033/V-034, admissão unilateral/saídas simultâneas, reconexão configurada, transporte/bootstrap/codec/caps/shutdown e regressão JDK21; migrar só pré-condições temporais, preservar garantias. |

Os casos com relógio/owner/transporte controlados e os casos TCP/JVMs reais
serão identificados separadamente. No positivo, comprovar consulta posterior à
perda, aceitação antes da segunda morte e seleção pelo iniciador local; não
confundir uma tentativa remota com prova de escolha em C. Interromper processos
reais no manual aplicável futuro, guardar negativos e usar artefacto fixado.
As contagens de zero dial referem-se à reparação autónoma; reconexões de
vizinhos configurados continuam pelo contrato existente e são identificadas
separadamente. Nada nesta tabela foi executado, nem os 1721 testes históricos
foram repetidos.

## 11. Âmbito, riscos e checkpoint

Produção futura prevista no ADD: **NeighborManager.java e NeighborDiscovery.java**.
Testes previstos: NeighborDiscoveryTest, NeighborManagerTest e OverlayRecoveryTest;
docs/07 acompanha o contrato. Ajustes adicionais só para consumidores que dependem
do momento antigo, com apresentação prévia de qualquer necessidade fora do âmbito.
Não alterar CandidateCache, OverlayRecovery, codecs, configuração, bootstrap,
monitorização, routing ou vídeo por inferência. A guarda antes do dial é requisito,
mas a forma de a obter depende da conferência futura das APIs reais em ADR.

Riscos assumidos: intervalo entre perdas pode não admitir resposta; sobrevivente
pode perder a adjacência antes de capturar snapshot; TTL não prova alcance IP;
o laboratório continua cooperativo. A janela não ultrapassa quotas para fabricar
sucesso. Retenção de observações após regressar redundância deve distinguir-se
de aprendizagem saudável nova nos diagnósticos e testes.

Para o checkpoint: aprovar ou ajustar **Model, Q-C-61 e Q-C-62**. Só depois de
autorização explícita se avança para Design. G-EXTRA-ADR mantém revisão do contrato
temporal obrigatória antes de Implement; não se soma gate externo.
V-035/M01–M24, V-033/V-034 pertinentes, regressão JDK21, manual humano aplicável,
revisão técnica final e integração permanecem futuros. Não atribuir revisor novo
por inferência. Fechos históricos PHASE-02/PHASE-04/PHASE-05 preservados; este
seguimento inicia apenas o trabalho adicional da unidade002-overlay.
R17 e recusa original de Play permanecem sem causa exata estabelecida.
Sem Design/ADR/Implement/Test, Java, Maven, GUI/CORE, commits, push ou outro IMP.

## IMP-036-LOCAL-01 — validação documental herdada, pendente

O V-ADD da árvore real abortou em parsing (`Extra data:line1column2char1`).
Uma cópia isolada dos documentos de entrada, anteriores ao Model, reproduziu
esse erro. Três metadados históricos de 028/unidade 005/história 006 usam IDs
numéricos prefixados sem aspas e coleções YAML em bloco; a serialização é
válida em YAML, mas incompatível com o leitor atual do validador. Normalizar
somente a representação, conservando todos os valores e corpos, revela ainda
`014-core: blocks flag mismatch`, também herdado da entrada após o fecho028.

[Diagnóstico](../../../experiments/construction/036-overlay/model-01/validation-diagnosis-01/result.json)
e [patch documental proposto](../../../experiments/construction/036-overlay/model-01/validation-diagnosis-02/resolution-proposal.patch)
para quatro caminhos, **não aplicado**. A proposta preserva o estado complete
histórico e mantém014 planned, corrigindo apenas o seu blocks derivado para false.
Passou `git apply --check`; numa cópia isolada com o Model e essa proposta,
V-ADD encontrou 0 erros. Isto não aprova a validação da árvore real nem executa
V-035. Não se alterou o validador, código ou fixtures para contornar a falha.
Resolver documentalmente antes do fecho, sem acrescentar gate externo.

## Aprovação de Model — 2026-12-03T11:38:28Z

Model e recomendações Q-C-61/62 aprovados explicitamente pelo utilizador.
As menções a propostas/pendências acima preservam o checkpoint histórico.
Apenas Design autorizado; revisão ADR/G-EXTRA-ADR permanece antes deImplement.
Patch documental exclusivo autorizado, LOCAL-01 só após V-ADD real.
