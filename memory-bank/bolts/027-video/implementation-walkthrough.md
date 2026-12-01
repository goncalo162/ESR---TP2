---
unit: "005-video"
bolt: "027-video"
stage: "implement"
status: "complete"
created: "2026-11-30T18:33:23Z"
updated: "2026-11-30T18:54:26Z"
---
# IMP-021 — Implement para revisão

**Implement aprovado pelo utilizador em 2026-11-30T19:23:43Z; apenas Test autorizado.**
O texto abaixo conserva o snapshot histórico de Implement anterior à aprovação.

**ADR A01–A06 aprovada; Implement preparado para aceitação no checkpoint original.** Não avançou
para Test/fecho. Apenas dois caminhos Java novos; componentes/testes históricos
e POM preservados. [Evidência](../../../experiments/construction/027-video/implement-01/README.md).

## 1. Comportamento e âmbito efetivos

- [FrameAssembler](../../../Projeto/src/main/java/pt/uminho/esr/ott/client/FrameAssembler.java)
  implementa uma janela de uma stream com contexto confiado explícito. Instalação,
  substituição e revogação distinguem revisão/identidade/época; contexto antigo
  é recusado antes de consultar clock/payload. Mesma época conserva horizonte e
  progresso; época nova só entra pelo método confiado de instalação.
- [FrameAssemblerTest](../../../Projeto/src/test/java/pt/uminho/esr/ott/client/FrameAssemblerTest.java)
  tem40 testes cobrindo F01–F20 com relógio controlado, bytes esperados
  independentes e malformados através de StreamPacket.decode real.

Nenhum App/player/scheduler foi alterado/ligado. O consumidor deve serializar
as chamadas e executar advanceTime com o handle do Deadline, mesmo sem novos
datagramas. nextDeadline/snapshot/failure leem uma única vista publicada sem
clock, callbacks ou manutenção escondida. ADMITTED é admissão local no sink;
não significa reprodução ou envio UDP. A callback tem contrato não bloqueante.

## 2. Concretização do Design/ADR

1. **M→D→O:** manutenção expira todos os residentes antes de drenar; repetir
   observação antes de horizonte/overflow/admissão e antes/depois de callbacks.
   A chave nova entra antes da drenagem libertada por uma expulsão, preservando
   uma sequência recém-chegada menor que READY já conhecido.
2. **Posições fixas:** um array deC posições, compactado ao remover, conserva
   a ordem das entradas vivas. Pesquisa/cabeça/expulsão percorrem atéC. A maior
   idade vence; empate usa a ordem de admissão, sem contador que possa fazer wrap.
   Esta é uma concretização das posições/ordem limitadas aprovadas, não nova política.
3. **Ring512:** intervalo verificado antes do índice, limpeza de até512 posições
   num salto, sem iteração pelo valor da sequência. H/lastOffered/revisão admitem
   MAX sem calcular +1 ou reiniciar a época implicitamente.
4. **Payload/coerência:** validar escalares antes de cópia/reserva, uma chamada
   a payload por entrada elegível; um buffer L por montagem, bitmap29longs,
   comparação de regiões por bytes. Metadados contraditórios ou mesmo índice
   com bytes diferentes finalizam a chave; repetição não a recria.
5. **Tempo:** firstSeen/D relativos, wrap raw permitido e retrocesso rejeitado.
   READY bloqueado também expira pelo próprio prazo. Sem datagramas, advanceTime
   é suficiente para expirar/drenar quando chamado; não existe timer próprio.
6. **Saída e falha:** remover/finalizar e publicar antes do sink. REFUSED não
   provoca retry; reentrada mutante marca poison, mesmo engolida pela callback.
   Primeiro Runtime/Error preservado, referência secundária limitada e sem
   autosupressão. Close não relança automaticamente a falha anterior.
7. **Memória:** residentes+buffer em callback atéC×2097152bytes; ring512bytes,
   bitmap atéC×232bytes e descritores atéC. Não reter StreamPacket/payload por
   fragmento. Cópias do codec e frames guardados pelo consumidor estão fora
   desse orçamento; não se declara limite de toda a JVM.

secondaryFailure é uma query da referência secundária prevista na ADR. Todos
os tipos auxiliares são aninhados/static, conforme os dois caminhos aprovados;
nenhum helper Java adicional ou dependência foi criado. CODESTYLE.md foi
consultado; métodos/blocos usam a organização e chavetas Allman do projeto.

## 3. Verificações atuais, separadas por execução

| Execução | Resultado observado | Evidência |
|---|---|---|
| Foco inicial JDK21 |37 testes,0 falhas/erros/skips | [focused-01](../../../experiments/construction/027-video/implement-01/focused-01/result.json) |
| Foco final JDK21 |40 testes,0 falhas/erros/skips | [focused-02](../../../experiments/construction/027-video/implement-01/focused-02/result.json) |
| Regressão clean verify JDK21 |1652 testes,0 falhas/erros/skips;28 XML; BUILD SUCCESS | [regression-01](../../../experiments/construction/027-video/implement-01/regression-01/result.json) |

Maven3.6.3/OpenJDK21.0.13.1 fixados por JAVA_HOME/PATH; ambiente e logs completos
guardados. A diferença para os1612 históricos é exatamente a nova classe de40
testes; nenhuma classe de teste histórica foi modificada ou removida.

Os três testes acrescentados após o primeiro foco cobrem READY contraditório,
watermark depois de rebind da mesma época e a âncora de admissão após callback
que avançou o clock. O fonte de produção manteve-se igual entre as execuções.
Não se repetiu simplesmente para obter verde: o primeiro foco já passou e a
segunda execução validou os novos casos. Não houve falha nova de execução a
atribuir a uma causa; os negativos anteriores permanecem preservados.

F02 rejeita wire malformado no codec público antes de entrar no assembler;
conflitos usam StreamPacket publicamente válido. Sem reflexão/Unsafe, decoder
substituto ou fixtures alteradas. F19 demonstra poison engolido e ausência da
oferta seguinte; F20 usa uma callback bloqueada por latch apenas para testar
sobreposição, libertando-a no finally. Não é uma alegação de sink bloqueante
suportado em produção ou de prazo de shutdown para uma callback que não coopera.

Cada família F01–F20 tem pelo menos um caso atual PASS, ligado ao XML novo:
[matriz de resultados](../../../experiments/construction/027-video/implement-01/F01-F20-results.json).
Isto é verificação de Implement; **V-022 consolidado e aceitação Test continuam
pendentes**, assim como manual humano aplicável, revisão Waheed e integração.

## 4. Preservação, artefactos e remoções

Não foram removidos ficheiros, testes, asserções ou prazos históricos. Nenhum
componente externo foi corrigido por inferência. Os hashes dos71 fontes/POM
preexistentes e dos artefactos anteriores são conferidos na
[verificação final](../../../experiments/construction/027-video/implement-01/verification.json).
Os dois únicos caminhos Java acrescentados são os autorizados acima.

Maven usa Projeto/target: a propriedade tentada no primeiro foco não mudou o
diretório efetivo e isso ficou registado. Foram guardados relatórios antes do
clean. O build regenerou dois ficheiros versionados maven-status; as variantes
geradas foram preservadas e repostos os bytes originais (nenhum target estava
sujo na entrada). [Registo](../../../experiments/construction/027-video/implement-01/tracked-build-restoration.json).
Não são alterações de código/contrato nem remoções de testes.

O JAR incidental de clean verify foi copiado/hashado junto da regressão para
reprodutibilidade. Não é uma versão fixada/aceite de Test ou de manual humano.
LOCAL-01 permanece resolvido pela execução real anterior; originais e ensaios
negativos de Model/Design/ADR são preservados sem reescrita. R17 inicial mantém
causa desconhecida; os resultados atuais não são prova causal dessa falha.

## 5. Checkpoint

current_stage=implement, só Model/Design/ADR em stages_completed. Implement
aguarda revisão do utilizador, sem aprovação presumida, Test ou fecho.
Sem commits/push/outro IMP. História não complete/implemented=true, TASK-022
e PHASE-05 continuam em progresso; não se fecha TASK-020 ou PHASE-06/07.
Mantêm-se V-022 consolidado, manual humano aplicável antes de aprovar Test,
revisão final Waheed e integração, sem gates externos adicionais.
