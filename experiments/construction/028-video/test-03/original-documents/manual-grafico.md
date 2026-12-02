**REPETIÇÃO SUSPENSA: Test não aprovado após a run20261202T211349Z-7c60f7b7. Aguarda revisão contratual/ampliação de âmbito Q-C-60 antes de nova execução. O roteiro abaixo é a versão histórica Test02,preservada.**

# IMP-023 — repetição humana I23/G-GUI

Estado: **Test02 preparado;repetição humana nova pendente**. Implement corrigido aprovado,apenas Test autorizado. A run negativa174313 e a versãoTest01 são históricas,preservadas. Nenhuma conclusão foi alterada. Test depende
da tua repetição e das pendências aplicáveis. Nenhum ensaio headless satisfaz
G-GUI. A prova anterior do IMP-022 usa portas controladas e não substitui esta.

## Pré-requisitos e artefacto

Terminal interativo numa sessão gráfica real, JDK21, Python3 e as fontes/JAR
fixados em [fixed-artifact.json](../../../experiments/construction/028-video/test-02/fixed-artifact.json).
JAR SHA-256 `f3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb`.
O clean verify aprovado de Implement executou1719 testes sem falhas/erros/skips;
não foi repetido, porque fontes/POM79 e JAR ficaram iguais e foram reconferidos.

Os quatro binários completos já estão em
`experiments/construction/025-video/test-02/media/`. A verificação exige os hashes
aprovados,índices independentes e500/5965/8880/7342 frames; recusa ponteiros LFS,
fixtures ou truncaturas. O scan integral é independente, em Python. A reprodução
integrada verifica amostras desses ficheiros através do VideoSource/pacer,
controlo/árvore TCP e UDP reais,assembler/tick,presenter e Swing de produção.
Não se alega reprodução integral dos22687 frames nem nova auditoria de descodificação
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
no relatório. Opcionalmente, `--port-base 24000` fixa um bloco de12 portas.
`--media-dir /pasta/dos/quatro/binarios` só muda a localização; mantém hashes.
Os perfis usam a pasta real como media.base; não há symlinks que contornem a
admissão de paths. Não alterar configuração de produção,wire,Java ou JAR.

## Oito etapas — aguarda cada pedido antes de responder

Duração estimada:8–15min,dependendo do tempo de observação dos vídeos.
O roteiro lança B,S1,S2,R,C1,C2 como JVMs reais do JAR fixado e envia os comandos
CLI documentados. Só C1 abre uma janela; podes mover a janela para ver o terminal.
As confirmações pedem exatamente `sim` ou `nao`; Enter nas instruções de ação
não é uma confirmação de etapa. Qualquer falha/recusa preserva o relatório.

1. **Fixar entradas.** Conferir versão21,JAR,79 fontes/POM e hashes/contagens/EOF
   de A/B/C/D. Responder `sim` apenas se os quatro MEDIA_INTEGRITY_PASS estão certos.
2. **Catálogo e overlay.** Ver a janela real C1 e as quatro entradas do catálogo.
   O roteiro verifica o catálogo nas duas JVMs cliente e ligação ACTIVE ao relay.
   A/B pertencem aS1,C/D aS2. Inspecionar e confirmar.
3. **Quatro conteúdos.** O roteiro envia Play A,B,C,D ao CLI de C1,um de cada vez.
   Aguarda até reconhecer conteúdo em movimento na janela; descreve o que viste
   quando o terminal pedir cada descrição. Não basta escrever `sim`,o título ou
   olhar apenas para VIDEO phase=PLAYING. Espera se o início tiver créditos ou
   imagem preta. Descrição vazia ou `nao` termina a run sem qualificação;aguarda a imagem antes de escrever. A:recurso docente; B:Big Buck Bunny; C:Sintel; D:Tears of Steel.
   Os UUID são os abaixo. Confirmar só depois dos quatro vídeos identificáveis.
4. **Botões reais.** Clicar Stop na janela C1 e depois Enter no terminal. O roteiro
   espera IDLE/admitted=NONE,confirmando a retirada observável. Depois selecionar
   B(final0002) no catálogo da janela,clicar Play e Enter no terminal. Verificar
   reprodução e confirmar. Nesta etapa não substituas os botões por comandos CLI.
5. **Recuperação sem novo Play.** O roteiro seleciona A emC1 e D emC2,depois mata
   a JVM deS1 com SIGKILL. Não clicar Play/Stop durante esta etapa. C1 tem de
   mostrar UNAVAILABLE mantendo UUID/admissão/consumidor;D/S2 tem de continuar.
   O roteiro reinicia S1 com as mesmas portas e aguarda A voltar a PLAYING e
   receber novos frames,sem outro Play e com o mesmo token de consumidor.
   A origem reinicia com época nova;este ensaio não preserva a Session/época/grant.
   Essa fronteira específica fica no teste determinísticoI07,explicitamente separado.
   Observar A voltar a mover-se na janela e confirmar. O log inicial S1.log
   e S1-restarted.log são distintos;nenhuma evidência da JVM morta é sobrescrita.
6. **Partilha.** O roteiro liga C1/C2 à mesma A,confere época comum e tokens de
   consumidor distintos. Depois Stop C1 deve deixar C2 com novos frames da A;
   Stop C2 retira a última seleção deste ensaio. Inspecionar `sharing` no relatório
   ou events.jsonl e confirmar. A contagem exata de cópias por aresta é a prova
   separada TreeSharingIntegrationTest; este manual não a inventa a partir da GUI.
7. **Isolamento.** C1 reproduz B/S1 enquanto C2 reproduz C/S2. O roteiro confere
   UUID,épocas diferentes e hash JPEG pertencente ao ficheiro esperado. Stop C2
   não pode parar B na janela C1. Observar o vídeo C1 continuar e confirmar.
8. **Fecho físico.** Só quando solicitado,fechar a janela C1 pelo X e pressionar
   Enter. O roteiro espera a saída normal de C1 e envia quit aos restantes.
   Exige exit0 das seis JVMs finais,readers terminados e bind das11 portas TCP/UDP. A JVM S1 original morreu por falha injetada na etapa5 e tem exit-9 esperado,registado separadamente;existem sete processos no total,seis simultâneos.
   A linha SHUTDOWN phase=closing-output isolada não prova fecho; exit0 é conferido
   depois da limpeza da App. TIME_WAIT não é um processo nem um listener pendente.
   Conferir e confirmar a etapa8. Não usar kill para produzir um resultado positivo.

| Alias | UUID | Origem | Binário aprovado |
| --- | --- | --- | --- |
| A | 00000000-0000-4000-8000-000000000001 | S1 | a.Mjpeg,500frames |
| B | 00000000-0000-4000-8000-000000000002 | S1 | b.Mjpeg,5965frames |
| C | 00000000-0000-4000-8000-000000000003 | S2 | c.Mjpeg,8880frames |
| D | 00000000-0000-4000-8000-000000000004 | S2 | d.Mjpeg,7342frames |

## Resultado e limites

Cada execução cria um diretório novo em
`experiments/construction/028-video/test-manual-runs/<UTC>-<id>/`.
No fim copia o caminho `REPORT=.../report.json`. O relatório conserva operador,
oito confirmações,quatro descrições,hashes,perfis/portas/comandos/PIDs,
observações de vídeo/retirada/recuperação/partilha/isolamento e terminação física.
Os logs por JVM e events.jsonl ficam no mesmo diretório. Podes guardar capturas
manualmente nesse diretório,sem modificar os originais gerados.

Um positivo humano exige WRAPPER_EXIT=0,technical_complete=true,
manual_human_complete=true,G_GUI_human_evidence_complete=true,quatro descrições
e oito confirmações. Test_approval continua pending: a execução não aprova Test
nem resolve automaticamente TASK-020/LOCAL-01,manual/revisão Denji da parteC.
Revisão final Waheed e integração continuam obrigatórias para DONE.
R17 histórico permanece sem causa conhecida. Sem CORE,fecho,commits,push ou outro IMP.

Se falhar, conserva a run e indica a primeira falha; não aumentes prazos,
retires asserções,substituas os conteúdos ou repitas até obter verde. O cleanup
tenta parar os processos que lançou; uma morte forçada nunca qualifica a etapa8.

## Evidência Test02 antes da repetição humana

[Ensaio automático](../../../experiments/construction/028-video/test-02/automated-consolidation.json)
passou as oito etapas técnicas,sem preencher qualquer confirmação humana.
A cadência corrigida mantém150ms entre consultas,mesmo sob notificações;
UNAVAILABLE é observado e nunca convertido em sucesso. Hashes/fontes/JAR antigos
ficam preservados emtest-01. Não repetir a run174313 nem editar o seu resultado:
a nova execução cria outro diretório UTC+UUID e marca test_version=test-02.
