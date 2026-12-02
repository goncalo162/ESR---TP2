# Q-C-60 — Implement para revisão

Revisão ADR-036/ADD/Design/contratos/índices e13entradas formalizadas antes de
Java,[registo](formalization-before-code.json),com snapshots integrais dos textos.
Só os patcheslibrary-contract.patch/auxiliary.patch autorizados foram aplicados;
[hashes/caminhos](application.json).5ficheiros Java exatos,auxiliar exato e hash
atualizado do manifesto da ferramenta como metadado derivado. Nenhum outro Java,
POM,teste,configuração,wire,thread/fila ou biblioteca foi modificado.

## Comportamento e compatibilidade

Catálogo continua obrigatório para novas seleções. Modo integrado explícito
TRUST_CONFIRMED_CONTEXT conserva reprodução já confirmada quando só o catálogo
oscila;Runtime revalida o grant atual,confirmação,Session/época/path elease antes
de ofertas e por prazo. Revogação real,Stop,substituição de contexto efecho
continuam efetivos. Não prolonga lease,não reinicia watermark nem duplica T/A.
Construtores/factories e testes U08/I07 antigos mantêm REQUIRE_CATALOG.
Novos oráculos exercitam o modo integrado separadamente.

Auxiliar aguarda resposta exata ao Play. requested=false não inicia espera por
PLAYING nem novoPlay. Evidência posterior de elegibilidade é distinguida de
razão atómica,não inventada. Recusa fica primária mesmo se diagnóstico falhar.
Uma data-limite20s e150ms entre consultas;falta de admissão,ativação indisponível
no prazo e timeout de dados/apresentação são observações distintas.
A causa exata da recusa original continua desconhecida.

## Verificações novas

- Controlos do auxiliar:6passaram,mais3de cadência,em logs/JSON separados.
- Primeiros testes pertinentes:150testes,0falhas,1erro emU13 legado,
  [negativo preservado](pertinent-01/result.json).30/30ClientRuntime,
  31/31Activation,54/54App;VideoPlayer34/35 sem erros de asserção,1erro callback.
- [Clean verify JDK21 pedido](regression-01/result.json):**1721/0/0/0,33XML**,
  1686históricos+35novos;2novos neste incremento.79fontes/POM por hash,
  imutáveis durante build. Não houve repetição de focado até verde.
- [JAR](regression-01/ott-streaming-1.0-SNAPSHOT.jar):755852bytes,
  SHA-256 `78a07160070d2cf6a4b03ed224485deca70a930dc73f94db1c084c81e14cc2d8`. Apenas proveniente do build completo exit0.
- [Oráculos atuais](I01-I24-results.json). Não é aprovação de Implement/Test.

## U13:resultado não apagado pela regressão verde

O teste tenta responder ao índice1 logo após close(),mas outra thread pode ter
reservado RELEASE e ainda não ter chamado/registado o callback na fixture.
[Janela controlada](u13-diagnostic/result.json) no JAR anterior,sem alterar
produção:closeReturned=true,registeredCallbacks1,release não registado;após
libertar a chamada,o callback regista-se e o cliente termina fisicamente.
A janela está provada;o trace exato do escalonamento da falha original não existe.
Não há prova de causalidade com Q-C-60 ou com o R17 histórico.

[Patch concreto adicional](u13-proposal/resolution.patch),git apply--check0,
**não aplicado**. Só U13:CountDownLatch após registo físico deRELEASE antes de
reply(1);mantém asserções,partilha os2s originais de cleanup entre espera do
registo e terminação,sem orçamento extra e sem afetar produção/outros testes.
Exige autorização adicional porque a autorização de código foi limitada aos
dois patches exatos deQ-C-60,embora o ficheiro já esteja no âmbito13.

## Preservação e próximos passos

Runs211349/174313,positivo parcial da recuperação real após reinício,relatos de
cortes,diagnósticos negativos e fontes/JARs/manuais anteriores preservados.
Nenhum manual humano ou execução do roteiro foi repetido nesta iteração.
Artefactos fixados deTest01/Test02 não foram substituídos;os seus guards rejeitam
as fontes agora diferentes. Só após revisão deImplement e nova autorizaçãoTest
pode ser preparada uma versão nova para o manual.

Implement pendente;U13 adicional aguarda decisão. Test/I23/G-GUI,TASK-020/LOCAL-01,
Waheed,integração pendentes. R17 e recusa original sem causa exata estabelecida.
Sem Test,fecho,commits,push,outro IMP ou gate externo adicional.
