# IMP-023 — bloqueio de contexto e cadência do auxiliar

Implement reaberto por instrução expressa; Test não aprovado. Produção alterada
somente em ClientRuntime.java, já no âmbito; testes novos em ClientRuntimeTest.
StreamingClient,VideoPlayer,FrameAssembler e as restantes bibliotecas não mudam.
O auxiliar de evidência e o seu manifesto mudam só para corrigir a cadência.

## Execução humana preservada integralmente

A run20261202T174313Z-660a6ae6 permanece no caminho original e foi copiada inteira
para preserved-human-run-20261202T174313Z-660a6ae6. Entry-state.json identifica
todos os bytes anteriores e as79 fontes/POM. Confirmou apenas etapas1/2,sem
qualificar I23/G-GUI; vídeo foi visto uma vez em PLAYING e depois UNAVAILABLE.
Timeout de video,wrapper_exit1,sem processos próprios vivos no cleanup.
Nenhuma conclusão de Test/manual foi inferida. A run anterior de descrição
vazia e todos os negativos/hashes/manuais/capturas históricos continuam intactos.

## Reprodução controlada do bloqueio

[Negativo](negative-context-01/result.json):dois testes,uma falha,0erros/skips;
o controlo de anúncio novo mantendo catálogo disponível passou. Após ACK remoto,
reproduzir um frame,retirar o anúncio e voltar a anunciá-lo com geração posterior,
mesmaSession/época/grant válido,sem Play novo,o cliente ficaUNAVAILABLE,epochNONE,
frames1/presented1,admitted intacto egrantRevision1. Prazo de3s original do Rig,
sem novo orçamento ou falha interna artificial.

StreamingClient.publishCatalog invalida o contexto quando a entrada desaparece.
ClientRuntime.applyProjection compara só a identidade do grant e retorna cedo
quando a identidade é a mesma. Além disso,a revisão do contexto era a revisão
do grant; a biblioteca recusa confirmar novamente com revisão igual. A seleção
admitida e a autorização real sobreviveram,mas o contexto local ficou perdido.
A reprodução identifica esse bloqueio; não estabelece a causa do R17 histórico.

## Correção no adaptador

O adaptador exige elegibilidade no catálogo antes de manter/instalar contexto,
sem mascararUNAVAILABLE. Se o catálogo deixa de oferecer a stream,revoga o
contexto/assemblies,conservando intenção,grant de routing e watermark da época.
Quando a entrada disponível regressa,o mesmo grant válido pode originar uma
nova revisão local de binding,monotónica e separada da revisão do grant.
Presenter e assembler recebem a mesma revisão nova; APIs,bibliotecas e contratos
de ownership/reservas físicas permanecem os aprovados. Não se chama Play nem se
cria outra intenção,ACTIVATE,T/A ou temporizador de recuperação. Contexto vivo
com catálogo ainda disponível conserva a sua identidade. Revisão sem wrap.

Os três oráculos verificam recuperação automática,mesma seleção/token/geração,
Session/época/grant,um únicoACTIVATE e recibo de admissão,watermark preservado,
ACK antigo inerte e envelope antigo rejeitado como repetição. O terceiro bloqueia
controladamente o EDT,prepara uma imagem do contexto antigo,retira/reanuncia e
só depois liberta o callback gráfico:seq1 não é mostrada,seq2 é apresentada e o
watermark não recua. Nenhuma reflexão,fixture impossível ou alteração de biblioteca.

## Cadência do auxiliar

Na run humana:33602 consultasvideo em cerca de44s;32643 respostasUNAVAILABLE,
958WAITING e1PLAYING. Node.query aguardava Condition.wait(0.15),mas qualquer
notificação de log acordava a condição e antecipava a consulta seguinte.
O negativo determinístico simula notificações a cada1ms:1000 consultas em1s,
contra o limite esperado de7;os três oráculos falharam antes da correção.

Agora o próximo envio tem prazo monotónico próprio,com os mesmos150ms e a mesma
data-limite global da consulta. Notificações só permitem observar respostas mais
cedo;não autorizam novo envio. Predicados,UNAVAILABLE e prazos dos chamadores
não mudam. Três oráculos de relógio/condição controlados passaram:cadência sob
notificações,latência de resposta válida eUNAVAILABLE sem sucesso/retry em massa.

## Estado e limites

Testes pertinentes e clean verify JDK21 em diretórios novos; resultados/JAR
correspondentes na regressão deste incremento. A versão anterior fixa emtest-01
não é substituída e deixa de coincidir com as fontes; o seu guard impede uma
repetição inadvertida do manual com fontes/JAR diferentes. Só após nova aceitação
deImplement e autorizaçãoTest se prepara a repetição em diretório novo.

Não foi repetido o manual humano nem executada uma nova run de GUI/TCP/UDP do
roteiro nesta iteração. As integrações automáticas de regressão usam fixtures
identificadas,sem alegar G-GUI ou quatro conteúdos completos vistos por humano.
A correção não qualifica a experiência visual da lista do catálogo.
I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 inicial sem causa
conhecida. Sem Test,fecho,commits,push,outro IMP ou gate externo adicional.
