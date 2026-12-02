---
stage: test
bolt: "028-video"
status: in-progress
created: "2026-12-02T17:29:39Z"
---
**Test não aprovado; suspenso pelo utilizador e Implement reaberto para correção. Relato abaixo é o checkpoint anterior; runs originais preservadas.**

# IMP-023 — Test consolidado,manual humano pendente

## Summary

Implement aprovado pelo utilizador,incluindo I24/Q-C-58 e patches exclusivos.
Só Test autorizado;sem fecho,commits,push ou outro IMP. A fase Test permanece
por aprovar: I23/G-GUI humano e TASK-020/LOCAL-01 continuam pendentes.

[Fontes/JAR fixados](../../../experiments/construction/028-video/test-01/fixed-artifact.json):
79 fontes/POM,SHA-256 do JAR
`cae16b3563408011409ce6f1d0d2765f8e2fb6864ba206233a1901a6854ff94f`,753780bytes.
Reutilizado o clean verify JDK21 aprovado de Implement:1716/0/0/0,33XML.
Fontes/JAR reconferidos iguais;nenhum rebuild sem alteração/necessidade.
[Referência arquivada](../../../experiments/construction/028-video/test-01/accepted-build-reference/result.json).

## Test Files

- [x] [Matriz V-024/I01–I24](../../../experiments/construction/028-video/test-01/V-024-I01-I24.md) e oráculos/XML exatos:23 famílias com evidência automatizada,I23 humano pendente.
- [x] [Ensaio automático com os quatro conteúdos aprovados](../../../experiments/construction/028-video/test-01/real-media-automatic-consolidation.json):seis JVMs,TCP/UDP reais,catálogo e amostras de quatro UUID,Play/Stop,partilha/isolamento e fecho normal.
- [x] [Roteiro/runner humano](manual-grafico.md):sete etapas,janela real C1,ações GUI,quatro descrições,hashes/portas/recursos;aguarda repetição pessoal.
- [x] [LOCAL-01](../../../experiments/construction/028-video/test-01/local-01-reconciliation.json):reconciliação factual atual,mantida OPEN;manual/revisão Denji não confirmados.

## Acceptance Criteria Validation

- [x] Quatro binários completos com hashes aprovados e índices independentes;
  scan integral22687frames,contagens500/5965/8880/7342,EOF. É verificação de bytes,
  não playback integral/descodificação de todos os frames no novo JAR.
- [x] Amostras reais de A/B/S1 e C/D/S2 atravessam VideoSource/pacer,árvore TCP,
  UDP/assembler/tick/presenter da App. Hash JPEG observado pertence ao ficheiro
  esperado. No automático,clienteheadless não satisfaz G-GUI.
- [x] Referências de consumidores distintas na mesma época;Stop deC1 deixa C2
  receber mais frames. B/S1 continua após Stop deC/S2. Umacópia poraresta é
  oráculo de TreeSharingIntegrationTest com fixture,sem alegar nova contagem no manual.
- [x] Seis JVMs exit0,readers terminados e11portas TCP/UDP com bind após o fecho.
  SHUTDOWN phase=closing-output não foi usado isoladamente como prova física.
- [ ] I23/G-GUI:repetição humana,conteúdo identificável de quatro UUID,botões
  Play/Stop e fecho peloX na janela real. Ensaio automático só usou CLI/quit.
- [ ] TASK-020/LOCAL-01:reconciliar manual humano aplicável/revisão final Denji
  da parteC com evidência real;aprovação atual não as confirma.
- [ ] Test aprovado pelo utilizador após a repetição e pendências aplicáveis.
- [ ] Revisão final Waheed e integração da versão antes de DONE.

## Issues Found

Primeira run do roteiro preservada negativa:usou java -jar,mas o JAR aprovado
não tem Main-Class. README usa java -cp JAR pt.uminho.esr.ott.app.OttApplication.
Corrigido apenas o runner de evidência;nenhum Java,POM,teste,protocolo ou JAR
alterado. A segunda run passou em diretório novo;nenhuma falha foi apagada.
[Diagnóstico](../../../experiments/construction/028-video/test-01/manual-launch-negative.json).

Negativos de Implement,I24,regressão1716/1/0/0,janela controlada,sucessos isolados,
históricos,manuais/capturas/hashes anteriores preservados. R17 inicial continua
sem causa conhecida;estas execuções não a explicam. Fixtures de JUnit ficam
explicitamente distintas dos quatro ficheiros completos e da prova humana.
Nenhuma execução CORE,desempenho medido ou integração no repositório é alegada.

## Notes

Comando e sete etapas no [manual](manual-grafico.md). Nenhuma confirmação
humana foi preenchida por Codex. Após a repetição,conferir report.json original,
sete confirmações,quatro descrições,mesmos hashes e cleanup;não presumir Test.
TASK-020/LOCAL-01 continuam abertas,sem dispensas inferidas ou gates novos.
status=in-progress,current_stage=test,stages_completed=[plan,implement],completed=null.
