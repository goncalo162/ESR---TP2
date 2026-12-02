# IMP-023 — diagnóstico e proposta antes de nova repetição

Test não aprovado. Nenhuma fonte Java,POM,teste aprovado,auxiliar em uso,
manifesto/JAR de Test ou decisão aceite foi alterado nesta investigação.
Apenas evidência,propostas isoladas e documentação. Nenhuma run humana nova.

## Execução preservada e positivo parcial

A run20261202T211349Z-7c60f7b7 permanece integralmente no local original e em
preserved-human-run-20261202T211349Z-7c60f7b7. Hashes no entry-state.json e
manifesto de preservação;relatório/logs/copias de ferramentas não reescritos.
Cinco etapas confirmadas,quatro relatos explícitos de cortes,wrapper_exit1.
Não se convertem essas confirmações em aprovação Test/I23/G-GUI.

[Recuperação após reinício](positive-restart-recovery.json):positivo parcial real,
confirmado por Luis na etapa5. Mesmo consumidor antes/UNAVAILABLE/depois,mesmoUUID,
5 pedidosPlay antes e5 depois;época deS1 muda e D/S2 continua. Preservado
separadamente do timeout posterior e dos cortes durante reprodução.

## 1. Cortes — factos e limites

[Correlação original](run-correlation.json) conserva linhas deSTREAM_WITHDRAW,
STREAM_ANNOUNCE eACTIVATE_ACK deA,com Session/requestId/época/subscriptionId.
As descrições de Luis referem cortes emA/B/C/D;há PLAYING intercalado com
UNAVAILABLE. Quando volta aPLAYING,cada consumidor conserva o grantRevision
até à seleção seguinte. O logvideo não serializa o grant do owner,a confirmação
e o instante monotónico da lease em cada corte. Não se pode afirmar,apenas
pelos logs originais,que todos os cortes ocorreram com a lease válida.

[Reprodução determinística](catalog-probe/trace.json) no JAR aprovado,sem alterar
fontes:3ciclos de retirada/reanúncio com relógio0,mesmaSession/época/intenção,
mesmo ClientGrant(rev1),confirmação igual e lease ancorada em0 com6s remanescentes.

| Situação | Catálogo elegível | Grant válido | Lease restante | Contexto | Fase |
| --- | --- | --- | --- | --- | --- |
| Inicial | sim | sim | 6s | rev0 | PLAYING |
| Retirada1/2/3 | não | sim | 6s | ausente | UNAVAILABLE |
| Reanúncio1/2/3 | sim | sim | 6s | rev1/2/3 | PLAYING |
| Expiração real em6s | sim | não | 0 | ausente | UNAVAILABLE |

Houve uma só admissão/ACTIVATE. Os frames legítimos não são apresentados durante
as três retiradas,apesar da autorização válida. O controlo de lease expirada
revoga corretamente. O executável de diagnóstico termina com AssertionError
intencional HEALTHY_CONTINUITY_NEGATIVE,após guardar todos os oito snapshots.
É demonstração do acoplamento,sem afirmar outra causa para R17 histórico.

O contrato atual de StreamingClient.publishCatalog invalida o contexto ao perder
elegibilidade. ClientRuntime também exige elegibilidade para conservar o contexto.
O fix anterior recuperou o contexto depois do novoANN;preserva cortes a cada
oscilação. Alterar apenas o adaptador não elimina o comportamento da biblioteca.

## Proposta Q-C-60 — revisão explícita,por aprovar

Rever a fronteira catálogo/autorização da ADR-036/ADD/Design/contratos:

- Catálogo limita descoberta e novas seleções;sem elegibilidade não criar nova intenção.
- Na composição integrada,a continuidade de uma seleção já admitida e confirmada
  depende do grant atual,confirmação,Session/época/linhagem e lease válida. Perder
  só o anúncio não apaga uma imagem/contexto saudável,não cria Play,intenção,T/A,
  nem reinicia/extende a lease.
- Lease expirada,grant revogado/substituído,Session/época/path inválido,Stop/fecho
  ou falha efetiva continuam a revogar antes de novas ofertas. Sem mascarar a
  indisponibilidade da autorização;watermark e callbacks antigos mantêm-se.
- Modo explícito CatalogPolicy.TRUST_CONFIRMED_CONTEXT na composição. Todos os
  construtores/factories antigos mantêm REQUIRE_CATALOG e a semântica conservadora.
  O chamador do modo novo assume a prova/revogação da autoridade;ClientRuntime
  já revalida o grant no caminho de dados e pelo prazo do owner.
- StreamingClient e VideoPlayer recebem sobrecargas aditivas;Runtime de produção
  escolhe explicitamente o modo novo. O construtor de ensaio legado conserva o
  modo anterior;novos oráculos exercitam separadamente a composição nova.

[Patch concreto de biblioteca/adaptador/testes](proposal/library-contract.patch),
git apply --check passou,**não aplicado**. Âmbito proposto:10→13entradas,
acrescentando exclusivamente:

1. Projeto/src/main/java/pt/uminho/esr/ott/client/StreamingClient.java.
2. Projeto/src/main/java/pt/uminho/esr/ott/client/VideoPlayer.java.
3. Projeto/src/test/java/pt/uminho/esr/ott/client/VideoPlayerTest.java.

Runtime e ClientRuntimeTest já estão autorizados. Os testes antigos U08/I07 não
são apagados nem enfraquecidos;conservam o modo legado. Novos testes cobrem
continuidade,revogação real,watermark e callbacks antigos no modo integrado.
O patch propõe ainda authorityValid/clientDetail limitados no diagnóstico video,
para distinguir falta de autoridade de timeout de dados/apresentação.

[Validação isolada da proposta](proposal/validation-02/validation.json):javacJDK21
para classes dentro da evidência e5métodos de asserção,novos e legados,passaram.
Não é aplicação,regressão completa,JAR novo ou aceitação Implement/Test.
A alteração global silenciosa que quebraria U08 legado foi rejeitada.
ADD,índices normativos,Design e contratos só mudam depois de aprovação explícita.

## 2. Auxiliar — resposta ao Play

Na run original,21:17:14.173524Z é enviadoPlayA;C1.log:1646 responde
requested=false. A linha seguinte é IDLE,selectionNONE,admittedNONE. O auxiliar
ignora a resposta,envia consultasvideo por cerca de20s e termina com timeout de
PLAYING. Isso é uma recusa anterior à admissão,não prova de falha de ativação.
A causa atómica da recusa não está exposta pelo booleano;falta temporária de
elegibilidade é hipótese plausível,não causa estabelecida da resposta original.

[Reprodução do auxiliar](helper-response-result.json) confirma que o código em uso
inicia espera porPLAYING mesmo com respostafalse. A proposta separada:

- Envia Play uma vez e aguarda a resposta exata do UUID. requested=false nunca
  inicia espera porPLAYING nem retry silencioso de Play.
- Uma data-limite total de20s cobre resposta,diagnóstico e espera;consultas mantêm
  intervalo150ms. Não se reinicia orçamento em cada passo.
- Recusa é categoria própria. Estado fechado/falho é distinguido de evidência
  posterior de elegibilidade temporariamente ausente;sem prova,categoria
  REFUSED_UNCLASSIFIED. Catálogo/routes observados depois não são causa atómica.
- requested=true não significa admissão/ativação confirmada. Sem admissão no
  prazo,ADMISSION_NOT_CONFIRMED;com admissão mas sem autoridade,
  ACTIVATION_UNAVAILABLE_BY_DEADLINE;com autoridade mas sem vídeo,
  DATA_OR_PRESENTATION_TIMEOUT_WITH_AUTHORITY. São estados observados,não
  atribuição de causa à rede/codec. clientDetail fica disponível para diagnóstico.
- Falha do diagnóstico secundário nunca substitui a recusa original.

[Patch exclusivo do auxiliar](proposal/auxiliary.patch),**não aplicado**,
apply--check passou. Os4controlos isolados cobremfalse,true,timeout de ativação
e diagnóstico secundário falhado,sempre com prazo único. A atualização do manifesto
da ferramenta terá de acompanhar a aplicação autorizada;os originais já estão
preservados. Nenhuma espera extra ou oráculo enfraquecido.

## Próximo checkpoint

Aguardar aprovação explícita da revisão contratual,ampliação10→13 e patches
propostos antes de aplicar. Depois:novos testes completos de modo integrado,
regressão JDK21,novo JAR/fontes por hash e revisão Implement;repetição humana só
quando autorizada numa versão nova/diretório novo. O roteiro atual fica suspenso.
Test/I23/G-GUI,TASK-020/LOCAL-01,Waheed,integração pendentes;R17 sem causa conhecida.
Sem fecho,commits,push,outro IMP ou gate externo adicional.
