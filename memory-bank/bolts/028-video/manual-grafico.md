# IMP-023 — roteiro I23/G-GUI cumprido e aprovado

As nove etapas de Luis estão aprovadas em I23/G-GUI, com o JAR
`990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
Na continuidade: 41 amostras em 6 s, anúncios 28/29/30, duas retiradas reais,
`PLAYING` e `authorityValid=true`, mesma seleção/admissão/consumidor/época/grant;
frames 401→459, sem novo Play. Os tempos internos da lease não foram
serializados e não se alega monitorização contínua entre amostras.
A recuperação após matar/reiniciar S1 conservou o consumidor, mudou época/grant
e manteve Play 6→6; D/S2 continuou. Partilha/isolamento e Stop passaram.
Seis JVMs finais terminaram com exit 0/readers fechados e 11 portas reutilizáveis;
a S1 original tem exit -9 por falha injetada, em log separado.

Test global continua pendente de TASK-020/LOCAL-01: faltam evidência humana
aplicável do produtor da parte C e aprovação final Denji dessa versão.
Os testes históricos de 026 e a sua integração não comprovam essas duas
obrigações. Waheed e integração da versão IMP-023 permanecem para DONE.
Recusa original e R17 continuam sem causa exata estabelecida.
Não repetir I23 sem alteração relevante de código/artefactos ou nova falha.
Sem fecho, commits, push, outro IMP ou gates externos adicionais.

[Registo de Luis e nove etapas](../../../experiments/construction/028-video/test-03/human-acceptance-01/README.md).
O roteiro abaixo fica como referência da execução; não é um pedido de repetição.

## Pré-requisitos e artefacto

Terminal interativo numa sessão gráfica real, JDK21, Python3 e as fontes/JAR
fixados em [fixed-artifact.json](../../../experiments/construction/028-video/test-03/fixed-artifact.json).
JAR SHA-256 `990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0`.
O clean verify aprovado de Implement executou 1721 testes sem falhas/erros/skips;
não foi repetido, porque 79 fontes/POM e JAR ficaram iguais e foram reconferidos.

Os quatro binários completos já estão em
`experiments/construction/025-video/test-02/media/`. A verificação exige os hashes
aprovados, índices independentes e 500/5965/8880/7342 frames; recusa ponteiros LFS,
fixtures ou truncaturas. O scan integral é independente, em Python. A reprodução
integrada verifica amostras desses ficheiros através do VideoSource/pacer,
controlo/árvore TCP e UDP reais, assembler/tick, presenter e Swing de produção.
Não se alega reprodução integral dos 22687 frames nem nova auditoria de descodificação
integral de VideoSource; a evidência histórica específica continua separada.

## Comando único

Na raiz do repositório, com o display real acessível:

```bash
JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 python3 -B experiments/construction/028-video/test-manual-tools/run-checks.py --kind human --operator Luis
```

Usa o nome real do operador se for diferente. Não redireciones stdin nem envies
`sim` por pipe. O modo human exige TTY e cria uma janela real C1; se o arranque
gráfico falhar, o relatório fica negativo. Nunca recorre silenciosamente a
headless. O cliente C2 é explicitamente headless para observar a partilha e o
isolamento; só a janela C1 satisfaz a componente gráfica.

As portas são escolhidas livres e escritas explicitamente nos perfis por nó e
no relatório. Opcionalmente, `--port-base 24000` fixa um bloco de 12 portas.
`--media-dir /pasta/dos/quatro/binarios` só muda a localização; mantém hashes.
Os perfis usam a pasta real como media.base; não há symlinks que contornem a
admissão de paths. Não alterar configuração de produção, wire, Java ou JAR.

## Nove etapas — aguarda cada pedido antes de responder

Duração estimada: 8–15 min, dependendo do tempo de observação dos vídeos.
O roteiro lança B, S1, S2, R, C1, C2 como JVMs reais do JAR fixado e envia os comandos
CLI documentados. Só C1 abre uma janela; podes mover a janela para ver o terminal.
Antes de novo Play, ELIGIBILITY_WAIT espera por rota elegível sem enviar Play.
A espera, a resposta e a reprodução partilham 20 s; depois envia Play uma única vez.
requested=false encerra como recusa, nunca espera PLAYING nem repete Play.
Observações posteriores de elegibilidade não são a causa atómica da recusa.
As confirmações pedem exatamente `sim` ou `nao`; Enter nas instruções de ação
não é uma confirmação de etapa. Qualquer falha/recusa preserva o relatório.

1. **Fixar entradas.** Conferir versão 21, JAR, 79 fontes/POM e hashes/contagens/EOF
   de A/B/C/D. Responder `sim` apenas se os quatro MEDIA_INTEGRITY_PASS estão certos.
2. **Catálogo e overlay.** Ver a janela real C1 e as quatro entradas do catálogo.
   O roteiro verifica o catálogo nas duas JVMs cliente e ligação ACTIVE ao relay.
   A/B pertencem a S1, C/D a S2. Inspecionar e confirmar.
3. **Quatro conteúdos.** O roteiro envia Play A, B, C, D ao CLI de C1, um de cada vez.
   Aguarda até reconhecer conteúdo em movimento na janela; descreve o que viste
   quando o terminal pedir cada descrição. Não basta escrever `sim`, o título ou
   olhar apenas para VIDEO phase=PLAYING. Espera se o início tiver créditos ou
   imagem preta. Descrição vazia ou `nao` termina a run sem qualificação; aguarda a imagem antes de escrever. A:recurso docente; B:Big Buck Bunny; C:Sintel; D:Tears of Steel.
   Os UUID são os abaixo. Confirmar só depois dos quatro vídeos identificáveis.
4. **Continuidade durante anúncios.** O roteiro escolhe A uma vez e observa no
   máximo 12 s:pelo menos 6 s, três gerações distintas de STREAM_ANNOUNCE e novos frames.
   Não clicar Play/Stop durante a observação. O VIDEO deve conservar PLAYING,
   authorityValid=true, mesma seleção/admissão/consumidor/época/grant. A autorização
   válida é revalidada pela App contra confirmação/lease atuais; os tempos internos
   da lease/contexto não são serializados individualmente pelo CLI.
   Se autoridade se perder de verdade, o resultado é classificado separadamente;
   nunca é contado como um corte só de catálogo nem convertido em sucesso.
   Observar pessoalmente a imagem e responder `nao` se houver cortes. A janela
   automática Test03 teve 4 gerações, 41 amostras, frames 32→92 e nenhuma retirada de
   anúncio; retirada forçada com grant válido é prova determinística I07 separada.
5. **Botões reais.** Clicar Stop na janela C1 e depois Enter no terminal. O roteiro
   espera IDLE/admitted=NONE, confirmando a retirada observável. Depois selecionar
   B(final0002) no catálogo da janela, clicar Play e Enter no terminal. Verificar
   reprodução e confirmar. Nesta etapa não substituas os botões por comandos CLI.
6. **Recuperação sem novo Play.** O roteiro seleciona A em C1 e D em C2, depois mata
   a JVM de S1 com SIGKILL. Não clicar Play/Stop durante esta etapa. C1 tem de
   mostrar UNAVAILABLE mantendo UUID/admissão/consumidor; D/S2 tem de continuar.
   O roteiro reinicia S1 com as mesmas portas e aguarda A voltar a PLAYING e
   receber novos frames, sem outro Play e com o mesmo token de consumidor.
   A origem reinicia com época nova; este ensaio não preserva a Session/época/grant.
   Essa fronteira específica fica no teste determinístico I07, explicitamente separado.
   Observar A voltar a mover-se na janela e confirmar. O log inicial S1.log
   e S1-restarted.log são distintos; nenhuma evidência da JVM morta é sobrescrita.
7. **Partilha.** O roteiro liga C1/C2 à mesma A, confere época comum e tokens de
   consumidor distintos. Depois Stop C1 deve deixar C2 com novos frames da A;
   Stop C2 retira a última seleção deste ensaio. Inspecionar `sharing` no relatório
   ou events.jsonl e confirmar. A contagem exata de cópias por aresta é a prova
   separada TreeSharingIntegrationTest; este manual não a inventa a partir da GUI.
8. **Isolamento.** C1 reproduz B/S1 enquanto C2 reproduz C/S2. O roteiro confere
   UUID, épocas diferentes e hash JPEG pertencente ao ficheiro esperado. Stop C2
   não pode parar B na janela C1. Observar o vídeo C1 continuar e confirmar.
9. **Fecho físico.** Só quando solicitado, fechar a janela C1 pelo X e pressionar
   Enter. O roteiro espera a saída normal de C1 e envia quit aos restantes.
   Exige exit 0 das seis JVMs finais, readers terminados e bind das 11 portas TCP/UDP. A JVM S1 original morreu por falha injetada na etapa 6 e tem exit -9 esperado, registado separadamente; existem sete processos no total, seis simultâneos.
   A linha SHUTDOWN phase=closing-output isolada não prova fecho; exit 0 é conferido
   depois da limpeza da App. TIME_WAIT não é um processo nem um listener pendente.
   Conferir e confirmar a etapa 9. Não usar kill para produzir um resultado positivo.

| Alias | UUID | Origem | Binário aprovado |
| --- | --- | --- | --- |
| A | 00000000-0000-4000-8000-000000000001 | S1 | a.Mjpeg, 500 frames |
| B | 00000000-0000-4000-8000-000000000002 | S1 | b.Mjpeg, 5965 frames |
| C | 00000000-0000-4000-8000-000000000003 | S2 | c.Mjpeg, 8880 frames |
| D | 00000000-0000-4000-8000-000000000004 | S2 | d.Mjpeg, 7342 frames |

## Resultado e limites

Cada execução cria um diretório novo em
`experiments/construction/028-video/test-manual-runs/<UTC>-<id>/`.
No fim copia o caminho `REPORT=.../report.json`. O relatório conserva operador,
nove confirmações, quatro descrições, hashes, perfis/portas/comandos/PIDs,
observações de vídeo/retirada/continuidade/anúncios/recuperação/partilha/isolamento e terminação física.
Os logs por JVM e events.jsonl ficam no mesmo diretório. Podes guardar capturas
manualmente nesse diretório, sem modificar os originais gerados.

Um positivo humano exige WRAPPER_EXIT=0, technical_complete=true,
manual_human_complete=true, G_GUI_human_evidence_complete=true, quatro descrições
e nove confirmações. Test_approval continua pending: a execução não aprova Test
nem resolve automaticamente TASK-020/LOCAL-01, manual/revisão Denji da parte C.
Revisão final Waheed e integração continuam obrigatórias para DONE.
R17 histórico permanece sem causa conhecida. Sem CORE, fecho, commits, push ou outro IMP.

Se falhar, conserva a run e indica a primeira falha; não aumentes prazos,
retires asserções, substituas os conteúdos ou repitas até obter verde. O cleanup
tenta parar os processos que lançou; uma morte forçada nunca qualifica a etapa9.

## Evidência Test03 antes da repetição humana

[Ensaio automático](../../../experiments/construction/028-video/test-03/automated-consolidation.json)
passou as nove etapas técnicas, sem preencher qualquer confirmação humana.
A cadência corrigida mantém 150 ms entre consultas, incluindo o monitor de
continuidade; notificações não antecipam envio.7 controlos de resposta/elegibilidade,
3 de cadência e2 de continuidade passaram. Recusa, false ou perda de autoridade não
são mascarados. O manifesto da ferramenta fixa o hash do manifestoTest03 e JAR.
Test01/Test02 e as runs negativas não foram substituídos; cada execução autorizada
cria outro diretório UTC+UUID e marca test_version=test-03. A causa exata da
recusa original e R17 continua desconhecida. Sem fecho, commits, push ou outro IMP.

A repetição humana identificada no topo já está aprovada em I23/G-GUI.
TASK-020/LOCAL-01 e Test global continuam pendentes; não usar as instruções
acima para repetir este manual sem a justificação expressa no topo.
