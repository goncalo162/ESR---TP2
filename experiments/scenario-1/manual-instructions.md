# V-025-B — manual humano preparado,por executar

Para o ensaio pessoal do 029-core com o JAR revisto, usa o roteiro fixado
em Test. O procedimento genérico abaixo documenta as verificações e a
montagem original do cenário.
[Roteiro de Luis e comando do JAR revisto](../construction/029-core/test-01/manual.md)

Usar apenas após aprovação de Implement/autorização de Test e ambiente CORE
real disponível. As execuções de Implement têm registos técnicos próprios.
[Plano de medição](measurement-plan.md),[ambiente herdado](environment.md).
O manual deLuis em014-core não é este manual. Revisor final previsto:Denji,
sem aprovação presumida. G-CORE e TASK-025 continuam pendentes de evidência nova.

## Preparação pelo operador

1. Disponibilizar o CORE9.2.1 existente,sem instalação ou alteração de imagem.
   Conferir contentor/imagem,versão real,display/cookie e JDK21 gráfico compatível.
   O JDK headless da imagem e o volume temporário antigo não são presumidos prontos.
   Não executar setup.sh,compose build/up ou mudar xhost/firewall para contornar
   falha. Perante falta de recurso,guardar diagnóstico e parar a prova afetada.
2. Na raiz do projeto,escolher uma pasta NOVA do volume existente. Com paths reais:

   ```bash
   python3 -B experiments/scenario-1/tools/measure-run.py stage \
     --repo "$PWD" --destination "$PWD/CORE/volume/ott/NOVA_PASTA_DO_OPERADOR"
   ```

   NOVA_PASTA_DO_OPERADOR é uma escolha ainda por fazer,não uma run existente.
   Conferir resolved-sources.json e SHA256SUMS;não copiar ponteiros LFS. A/B
   provêm dos caminhos equivalentes aprovados,só após hashes conferirem.
3. Abrir uma NOVA sessão do cenario1.xml na GUI CORE,como no guia herdado.
   Registar o ID REAL e observar os quatro nós. Abrir os quatro terminais de nó,
   incluindo o segundo deServidor paraBOOT. Cada terminal pode revelar o PID do
   shell com echo $$;registar namespace por readlink /proc/self/ns/net.
   Não reutilizar sessão de outra pessoa nem PIDs de relatório antigo.
4. Preparar um JSON de prefixos argv verificados,sem strings de shell:BOOT eS
   entram no namespace Servidor,R emRouter1,C1 emCliente1,C2 emCliente2.
   Uma opção com ferramentas já existentes é nsenter --target PID_REAL --net
   --mount --uts --ipc --,com PID do terminal CORE correspondente;confirmar
   existência de nsenter e os resultados ip addr/route/readlink antes de usar.
   Os cinco prefixos podem incluir env com DISPLAY/LD_LIBRARY_PATH/XAUTHORITY
   efetivos,sem expor o cookie. O coletor exige PID/time namespace partilhado
   e quatro namespaces de rede distintos. Não adivinhar sockets vcmd ou IDs.
   Guardar o JSON em preflight/namespace-prefixes.json da evidência de preparação.
5. Guardar preflight/environment.json com dados reais:core_version,session_id,
   fresh_session=true,operator_verified=true,image_id e image_inspect (objeto
   JSON da inspeção real da imagem,com Id correspondente). Recolher versão CORE
   e inspeção Docker por comandos em leitura no ambiente já disponível. Estes
   campos não têm valores de exemplo a passar por factos. Se não conferirem,
   parar. Guardar stdout original das inspeções em preflight/.

## Execução de cada repetição

Executar o coletor num shell do contentor CORE já disponível,não no Mac nem no
namespace isolado de um cliente. Usar paths ABSOLUTOS reais e output inexistente:

```bash
python3 -B /volume/ott/PASTA_REAL/tools/measure-run.py run \
  --runtime /volume/ott/PASTA_REAL \
  --output /volume/ott/PASTA_REAL/RUN_ID_NOVO \
  --prefixes /volume/ott/PASTA_REAL/preflight/namespace-prefixes.json \
  --environment /volume/ott/PASTA_REAL/preflight/environment.json \
  --session-id ID_REAL --core-session-confirmed \
  --java /CAMINHO_REAL_JDK21_GRAFICO/bin/java \
  --operator NOME_REAL --kind human
code=$?
printf 'COLLECTOR_EXIT=%s\n' "$code"
```

Substituir todos os placeholders;nenhum número/identidade é presumido.
Não preencher variáveis HOME/JAVA_HOME por inferência. O JDK e as libs devem
já estar disponíveis no volume,compatíveis com a imagem,sem instalar nesta tarefa.
Cinco JVMs e três capturas são iniciadas pelo coletor no contexto verificado;
o operador mantém canvas e janelas visíveis e responde aos sete prompts com
observação própria (ou FAIL):

1. Canvas,mapa,versão e preflight reais.
2. SóC1 recebe/apresentaA;janela W1 de60s.
3. C1 eC2 recebem a MESMA A;janela W2 de60s.
4. StopC1 conserva imagem emC2;W3 de60s e ramoC1 podado.
5. ÚltimoStopC2;sinalização/silêncio medidos,sem matar origem/relay para obter zero.
6. Análise das capturas válida,contadores PCAP identificados,limites/drops conferidos.
7. Cleanup dos processos próprios,saídas e portas;remover só a sessão criada.

O budget600s inclui as respostas humanas. Uma resposta em falta/FAIL não é
aprovação. Nenhum ensaio automático fornece notas humanas. O coletor não troca
silenciosamente um Play recusado por outro:nova tentativa exige run nova com
negativo preservado. Não alterar fps,perda,banda,durações ou prazos para passar.

O programa recolhe Java_exit explícito e wrapper_exit em cleanup.json;não são
saídas de um wrapper gráfico não observado. Capture/collector PASS é só o âmbito
de dados/cleanup:manual-report.json mantém Test_approved=false e Denji pendente.
Se algum PID/start-time,estatística de drops,relógio ou interface não conferir,
classificar inconclusivo e parar a prova afetada. Não inventar WRAPPER_EXIT.

## Prova posterior e conservação

Depois dequit/capturas concluídos,remover a sessãoCORE própria pela GUI e guardar
prova de sessão ausente e processosOTT ausentes,distinta do cleanup do coletor.
Este não remove sessão alheia e deixa CORE_session_removed=false até essa prova
externa ser consolidada. Sem ela,G-CORE/cleanup final permanecem pendentes.
Recolher a pasta completa para experiments/scenario-1/runs/RUN_ID_NOVO,sem
sobrescrever anterior;conferir SHA256SUMS do cenário e checksums.sha256 da run.
Assegurar que não se copiam cookies,libs/JDK,media duplicados ou ficheiros alheios
para a allowlist versionada. Conservar qualquer negativo e saída crua.

Repetir tecnicamente três vezes com novas runs/sessões/épocas,sem reutilizar
PCAP ou confirmação antiga. Se o humano cobrir só uma run,identificar essa
run no conjunto;as restantes são técnicas,nunca apresentações humanas inventadas.
O analisador pode ser repetido offline,com output novo,sem alterar os PCAPs:

```bash
python3 -B experiments/scenario-1/tools/analyze-captures.py CAMINHO_RUN \
  --output PASTA_NOVA_DA_ANALISE
```

Publicar metrics.csv apenas com dados reais verificados,via --metrics-output,
um RUN-ID uma só vez;preservar manifestos/status negativos. O ficheiro atual
só tem cabeçalho,não resultados. Guardar relatório e observações;submeter à
aprovação deTest. Depois continuam necessários Denji,integração e conferência
final deA+B antes de fechar TASK-025. Sem commits/push/upload por estes comandos.
