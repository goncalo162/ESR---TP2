# IMP-036 — evidência documental de Design

Registo 2026-12-03T11:47:26Z. Model e recomendações Q-C-61/62 aprovados pelo utilizador;
Design apenas. [Artefacto](../../../../memory-bank/bolts/036-overlay/ddd-02-technical-design.md).
[Entrada e originais](entry-state.json) preservam alterações pré-existentes,
Model anterior e os quatro caminhos do patch antes da aplicação.

[Patch exclusivo aplicado](authorized-patch-application.json): hashes finais
iguais aos propostos, corpos e valores históricos preservados, só blocks de014
corrigido. [V-ADD real após patch](v-add-after-authorized-patch.md):0 erros.
LOCAL-01 só foi resolvida após essa execução; negativos de Model preservados.

Design fixa contexto de perda/consulta no owner e guarda pós-DNS sem depender
do tick, conservando âncora/TTL/watermark e reservas físicas. Contratos internos
são propostos; A01–A08 emADR conferirão as APIs reais antes deImplement.
Nenhuma leitura/análise de Java ou testes, Maven/build/aplicação/GUI/CORE.
V-035/M01–M24/D01–D24 e regressões não executados; Design não aprovado.
G-EXTRA-ADR pendente; sem fecho,commits,push,outro IMP ou gate externo novo.
