**Q-C-60 aprovado apenas para Implement;Test continua não aprovado e a repetição permanece suspensa. Ver [Implement](implementation-walkthrough.md).**

---
stage: test
bolt: "028-video"
status: in-progress
created: "2026-12-02T20:48:31Z"
---
**TEST NÃO APROVADO: execução211349 preservada como incompleta,com relatos de cortes. Manual suspenso. [Diagnóstico e Q-C-60 por aprovar](../../../experiments/construction/028-video/test-diagnosis-01/README.md). O relato abaixo conserva a preparação Test02;positivo parcial de recuperação não aprova Test/G-GUI.**

# IMP-023 — Test02 fixado;I23/G-GUI humano pendente

## Summary

Implement corrigido aprovado pelo utilizador,apenas Test autorizado.
[Manifesto novo](../../../experiments/construction/028-video/test-02/fixed-artifact.json):
JAR754103bytes,SHA-256
`f3ff885e36ef5a796af1dcb5f74e77140d409ccd60edd7c0096f6b5e61448cbb`,79 fontes/POM.
O clean verify JDK21 aprovado1719/0/0/0,33XML foi reconferido e arquivado,
sem novo build porque as fontes e o JAR são os mesmos. Test01/JAR/manifesto e
run humana20261202T174313Z-660a6ae6 preservados,sem alterar conclusões.

## Test Files

- [x] [V-024/I01–I24](../../../experiments/construction/028-video/test-02/V-024-I01-I24.md),23 famílias com evidência automatizada,I23 humano pendente.
- [x] [Regressão aprovada fixada](../../../experiments/construction/028-video/test-02/accepted-build-reference/result.json):1719/0/0/0,33XML;3novos I07/contexto e3oráculos do auxiliar verdes.
- [x] [Roteiro novo](manual-grafico.md):runner aponta paraTest02 e exige8etapas,4descrições,TTY eGUI real C1.
- [x] [Ensaio automático Test02](../../../experiments/construction/028-video/test-02/automated-consolidation.json):quatro binários completos,scan independente500/5965/8880/7342frames eEOF;playback de amostras,TCP/UDP reais.
- [x] [LOCAL-01](../../../experiments/construction/028-video/test-02/local-01-reconciliation.json):OPEN,sem confirmação do manual aplicável/Denji em falta.

## Acceptance Criteria Validation

- [x] Artefacto/fontes fixados;manifesto e JAR anteriores não sobrescritos.
- [x] Catálogo,amostras dos quatro UUID,seleção,Stop,partilha/isolamento na App.
- [x] Morte real deS1,C1UNAVAILABLE mantendo intenção/consumidor,D/S2continua;
  reinício deS1 e retoma A sem novo Play. Época muda;recuperação com mesmo grant
  é prova determinística separada,não se confundem as duas fronteiras.
- [x] S1 inicial morto intencionalmente com exit-9 e reader terminado;substituto
  registado separadamente. Seis JVMs finais exit0,readers parados e11portas reutilizáveis.
- [ ] Oito etapas humanas,quatro descrições visuais,seleção/Play/Stop na GUI e
  fecho peloX. Headless/CLI automáticos não satisfazem I23/G-GUI.
- [ ] Test aprovado após repetição humana e resolução das pendências aplicáveis.
- [ ] TASK-020/LOCAL-01,manual aplicável da parteC/revisão Denji com evidência real.
- [ ] Revisão final Waheed e integração da versão antes de DONE.

## Issues Found

A run negativa174313 do JAR anterior conserva timeout de video,duas etapas
confirmadas e nenhuma aprovação manual/Test. A correção subsequente é a versão
Implement agora aprovada;mesmo grant recuperando contexto tem oráculo I07
com relógio/owner/UDP controlados,sem outro Play/intenção/T/A,watermark preservado
e callback antigo rejeitado. Nenhuma biblioteca ou Java/POM foi alterado emTest02.
O auxiliar manteve a cadência150ms e os predicados/prazos;três verificações de
cadência controlada passaram na preparação nova.

## Notes

Não se alega playback integral dos22687frames,perceção humana dos vídeos na
run automática,execução CORE ou causa do R17 histórico. Fixtures JUnit,binários
completos usados no automático e prova gráfica humana ficam distinguidos.
[Comando e oito etapas](manual-grafico.md). Test/I23/G-GUI pendentes;TASK-020/
LOCAL-01,Waheed,integração pendentes. Sem fecho,commits,push,outro IMP ou gate novo.
status=in-progress,current_stage=test,stages_completed=[plan,implement],completed=null.
