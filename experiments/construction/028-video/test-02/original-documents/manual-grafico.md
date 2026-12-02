**MANUAL SUSPENSO: Test não aprovado e Implement reaberto após a run20261202T174313Z-660a6ae6. As instruções abaixo e o artefacto test-01 são históricos. Não repetir antes de aceitar o novo Implement,autorizar Test e fixar o novo JAR/fontes em evidência separada.**

# IMP-023 — repetição humana I23/G-GUI

Estado: preparada, **ainda não executada por humano nesta versão**. Test depende
da tua repetição e das pendências aplicáveis. Nenhum ensaio headless satisfaz
G-GUI. A prova anterior do IMP-022 usa portas controladas e não substitui esta.

## Pré-requisitos e artefacto

Terminal interativo numa sessão gráfica real, JDK21, Python3 e as fontes/JAR
fixados em [fixed-artifact.json](../../../experiments/construction/028-video/test-01/fixed-artifact.json).
JAR SHA-256 `cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f`.
O clean verify aprovado de Implement executou1716 testes sem falhas/erros/skips;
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

## Sete etapas — aguarda cada pedido antes de responder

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
   imagem preta. A:recurso docente; B:Big Buck Bunny; C:Sintel; D:Tears of Steel.
   Os UUID são os abaixo. Confirmar só depois dos quatro vídeos identificáveis.
4. **Botões reais.** Clicar Stop na janela C1 e depois Enter no terminal. O roteiro
   espera IDLE/admitted=NONE,confirmando a retirada observável. Depois selecionar
   B(final0002) no catálogo da janela,clicar Play e Enter no terminal. Verificar
   reprodução e confirmar. Nesta etapa não substituas os botões por comandos CLI.
5. **Partilha.** O roteiro liga C1/C2 à mesma A,confere época comum e tokens de
   consumidor distintos. Depois Stop C1 deve deixar C2 com novos frames da A;
   Stop C2 retira a última seleção deste ensaio. Inspecionar `sharing` no relatório
   ou events.jsonl e confirmar. A contagem exata de cópias por aresta é a prova
   separada TreeSharingIntegrationTest; este manual não a inventa a partir da GUI.
6. **Isolamento.** C1 reproduz B/S1 enquanto C2 reproduz C/S2. O roteiro confere
   UUID,épocas diferentes e hash JPEG pertencente ao ficheiro esperado. Stop C2
   não pode parar B na janela C1. Observar o vídeo C1 continuar e confirmar.
7. **Fecho físico.** Só quando solicitado,fechar a janela C1 pelo X e pressionar
   Enter. O roteiro espera a saída normal de C1 e envia quit aos restantes.
   Exige exit0,seis JVMs terminadas,readers terminados e bind das11 portas TCP/UDP.
   A linha SHUTDOWN phase=closing-output isolada não prova fecho; exit0 é conferido
   depois da limpeza da App. TIME_WAIT não é um processo nem um listener pendente.
   Conferir e confirmar a etapa7. Não usar kill para produzir um resultado positivo.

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
sete confirmações,quatro descrições,hashes,perfis/portas/comandos/PIDs,
observações de vídeo/retirada/partilha/isolamento e terminação física.
Os logs por JVM e events.jsonl ficam no mesmo diretório. Podes guardar capturas
manualmente nesse diretório,sem modificar os originais gerados.

Um positivo humano exige WRAPPER_EXIT=0,technical_complete=true,
manual_human_complete=true,G_GUI_human_evidence_complete=true,quatro descrições
e sete confirmações. Test_approval continua pending: a execução não aprova Test
nem resolve automaticamente TASK-020/LOCAL-01,manual/revisão Denji da parteC.
Revisão final Waheed e integração continuam obrigatórias para DONE.
R17 histórico permanece sem causa conhecida. Sem CORE,fecho,commits,push ou outro IMP.

Se falhar, conserva a run e indica a primeira falha; não aumentes prazos,
retires asserções,substituas os conteúdos ou repitas até obter verde. O cleanup
tenta parar os processos que lançou; uma morte forçada nunca qualifica a etapa7.
