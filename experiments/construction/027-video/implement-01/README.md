# IMP-021 / 027-video — Implement para revisão

ADR A01–A06 aprovada; apenas Implement nos dois caminhos. [Walkthrough](../../../../memory-bank/bolts/027-video/implementation-walkthrough.md).
FrameAssembler é biblioteca autónoma: contexto confiado, advanceTime/nextDeadline
e sink explícitos, sem ligação nova ao App/player/scheduler.

- [Entrada e hashes protegidos](entry-state.json).
- [Foco inicial37/0/0/0](focused-01/result.json), logs/XML/fontes de entrada preservados.
- [Foco final40/0/0/0](focused-02/result.json), incluindo três novos casos de fronteira.
- [F01–F20 atuais](F01-F20-results.json), ligados aos testes/XML reais.
- [Regressão clean verify1652/0/0/0](regression-01/result.json),28 XML, [log](regression-01/maven.log) e [ambiente JDK21](regression-01/environment.txt).
- [Reposição dos metadados gerados de build](tracked-build-restoration.json), originais/variantes preservados.
- [Verificação de âmbito/imutabilidade](verification.json).

40 testes novos,1612 históricos sem alteração. Vetores de frame/wire independentes,
codec real para malformados; sem objetos impossíveis por reflexão/Unsafe.
READY expirado, ring512/MAX, contexto antigo inerte, recusa e reentrância engolida
cobertos. Nenhum timeout/asserção/teste histórico retirado ou enfraquecido.

As execuções novas passaram. Negativos anteriores preservados; R17 inicial sem
causa estabelecida. LOCAL-01 resolvido pelo V-ADD real anterior, sem apagar os
seus negativos/ensaios. O JAR guardado é artefacto incidental da regressão de
Implement, não aceitação Test/manual. A primeira tentativa de mudar o diretório
de output Maven via propriedade não foi efetiva; o relatório regista target real.

current_stage=implement, Implement por aprovar. V-022 consolidado/Test, manual
humano aplicável, revisão Waheed e integração continuam pendentes; sem novo gate
externo. Sem commits/push/outro IMP, fecho ou alteração a componentes externos.
