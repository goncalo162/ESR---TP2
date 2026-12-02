---
stage: design
bolt: "028-video"
status: complete
accepted_at: "2026-12-02T21:46:30Z"
created: "2026-12-02T21:46:30Z"
---
# Q-C-60 — revisão de Design aceite antes de Implement

Q-C-60 aceita: CatalogPolicy.REQUIRE_CATALOG conserva construtores/factories e testes legados. O modo integrado explícito TRUST_CONFIRMED_CONTEXT mantém reprodução já admitida/confirmada apenas com ClientGrant atual,confirmação,Session/época/path e lease válidos. Catálogo continua obrigatório para novas seleções;perda de catálogo isolada não revoga autoridade válida,não cria Play,intenção,T/A nem prolonga lease/reinicia watermark. Revogação real,Stop,substituição deSession/época/path e fecho continuam efetivos. O adapter revalida antes de ofertas e por prazo. Diagnóstico video aditivo authorityValid/clientDetail,limitado e sem nova fila/thread. Auxiliar confirma resposta exata ao Play:requested=false não esperaPLAYING;recusa,evidência posterior de elegibilidade e ativação no prazo são estados distintos,sem inventar causa atómica. Uma só data-limite20s e consultas150ms;diagnóstico secundário não substitui recusa. Nenhuma aprovação Test/I23/G-GUI,LOCAL-01,Waheed,integração ou causa R17/recusa inferida.

## APIs e ownership

StreamingClient acrescenta enumCatalogPolicy e sobrecarga de construção explícita;
construtores públicos/readerFactory anteriores delegam em REQUIRE_CATALOG.
VideoPlayer acrescenta openOnEdt(control,budget,policy),mantendo a factory antiga.
ClientRuntime de produção escolhe TRUST_CONFIRMED_CONTEXT em GUI/headless;
construtor controlado anterior conserva o modo legado,com sobrecarga explícita
para novos oráculos. Sem alteração de Snapshot,wire,caps,configuração,T/A,owner
ou bibliotecas restantes. StreamingClient continua a confiar no adaptador para
confirmar/revogar autoridade;ClientRuntime prova grant/lease em dados e tick.

## Fronteiras

publishCatalog atualiza o catálogo sempre. Em modo integrado,contexto corrente
confirmado conserva imagem/watermark apesar de catálogo indisponível. Sem
contexto válido,indisponibilidade continua explícita. confirm integrado pode
receber autoridade nova para intenção já admitida sem exigir catálogo;seleção
nova continua a exigir elegibilidade. Revogar contextos reais invalida ofertas
antigas;mudança de época só reinicia watermark pela regra anterior.

## Auxiliar

Play enviado uma vez,aguardar resposta exata dentro do prazo global20s.
False preservado como recusa,mesmo se diagnóstico posterior falhar;não se chama
esperaPLAYING. Diagnóstico depois da resposta é evidência temporal,não razão
atómica da recusa original. True continua separado de admissão/autorização:sem
admissão,sem autoridade ou timeout de dados/apresentação têm categorias próprias.
consultas150ms e uma data-limite,nunca um orçamento por subpasso.

## Âmbito e validação

Treze entradas:as dez anteriores maisStreamingClient.java,VideoPlayer.java e
client/VideoPlayerTest.java. Só os dois patches autorizados;manifesto da ferramenta
regista o hash atualizado como metadado derivado,sem substituir artefactos Test.
Preservar U08/I07 legados,acrescentar testes explícitos do modo integrado,executar
testes pertinentes,controlos do auxiliar,regressão JDK21 eJAR correspondente.
Nenhum manual antes de reapresentar Implement e obter autorização posterior.
Os diagnósticos/negativos e as runs humanas211349/174313 mantêm-se intactos.
