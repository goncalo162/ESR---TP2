# IMP-036 — revisão ADR estática

Registo 2026-12-03T12:08:23Z. Design aprovado; apenas A01–A08 nas APIs reais.
[Revisão](../../../../memory-bank/bolts/036-overlay/adr-review.md),
[ADR-037 proposta](../../../../memory-bank/bolts/036-overlay/adr-037-aprendizagem-pos-perda.md).
[Entrada/hashes](entry-state.json),[inventário](API-inspection.json),
[50 excertos](source-excerpts.md),[assinaturas compiladas](compiled-API-inspection.json).

Guardas/owner/prova/quotas/lifecycle verificados por leitura; não testes.
Q-C-63 sobre watermark/filtros e Q-C-64 sobre observação limitada/três testes
são propostas antes de código; permanecem só dois caminhos de produção.
A CLI App não fornece hoje a barreira de aceitação de candidatos; vídeo/sleep
não são prova. Falta a guarda imediatamente após DNS/antesconnect no gestor.
Nenhuma produção/teste/POM/fixture/validador alterados nesta etapa.
V-035/D01–D24, regressãoJDK21, manual humano, revisão final e integração futuros.
G-EXTRA-ADR temporal ainda não satisfeito;LOCAL-01 validada resolvida.
Originais/negativos preservados, R17/recusa original sem causa exata.
Sem Implement,fecho,commits,push ou outro IMP.

## Verificação final

[V-ADD real corrigido](v-add-corrected.md):0 erros. Primeiro negativo de24 links
com convenção inadequada preservado em v-add-final.md/log; só os links do novo
documento foram corrigidos, sem alterar validador. [Verificação](verification.json):
79 fontes/POM e80 ficheiros de evidência anteriores intactos; git diff --check
PASS, HEAD/index preservados. Sem testes Java ou implementação das propostas.
