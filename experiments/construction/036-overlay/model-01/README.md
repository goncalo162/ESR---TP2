# IMP-036 — evidência documental de Model

Registo 2026-12-03T11:26:54Z. Início autorizado pela seleção1, apenas Model.
[Artefacto](../../../../memory-bank/bolts/036-overlay/ddd-01-domain-model.md).
[Entrada e alterações pré-existentes](entry-state.json); documentos originais em
original-documents. Q-C-61/62 são propostas, não aprovações.

M01–M24/V-035 não foram executados. Não se leram/analisaram fontes Java ou
os testes; assinaturas e viabilidade ficam para ADR. Não foram executados
Maven/Java/aplicações/GUI/CORE, builds, commits ou push. Nenhum histórico
negativo ou fecho foi reescrito. Eventual V-ADD é só verificação documental.
Aguardar aprovação antes de Design; G-EXTRA-ADR mantém revisão antes deImplement.

## Validação documental

[Primeira falha e baseline](validation-diagnosis-01/result.json): parsing já
presente na entrada; normalização de três metadados revela blocks de014-core.
[Proposta final](validation-diagnosis-02/result.json): quatro caminhos,
sem alterar os valores históricos exceto blocks derivado. Patch não aplicado;
git apply --check passou, V-ADD com proposta isolada0 erros. V-ADD da árvore real
continua não aprovado. Nenhuma execução de V-035/M01–M24 ou regressão Java.
