# IMP-021-LOCAL-01 — Correção documental proposta

Patch preparado para revisão; não aplicado nem autorizado por esta proposta.
[Patch](resolution.patch), [inputs exatos](document-inputs.json),
[manifesto/ensaio](proposal.json). Negativos de Model e ensaios intermédios
preservados. O validador não é alterado; a working tree real continua a falhar
parse e não tem V-ADD aprovado.

A validação controlada substitui apenas leituras de documentos pelos bytes
exatos do patch proposto; não altera regras/checks ou outros inputs. É ensaio
sobre documentos propostos, não execução real após aplicar o patch. O controlo
sem substituição preserva o negativo. Estado/resultados finais no manifesto.

## Âmbito concreto: oito documentos, nenhum Java

1. `memory-bank/intents/001-ott-streaming/units/005-video/stories/008-emitir-fontes-com-pacing-e-procura.md`: normalizar apenas representação dos metadados; mesmos valores, corpo intacto.
2. `memory-bank/bolts/026-video/bolt.md`: mesma normalização, mantendo etapas/datas/status/corpo.
3. `memory-bank/bolts/012-video/bolt.md`: normalizar metadados e trocar os quatro marcadores de etapa concluída ✅ por `[x]`; mesmas aprovações e texto.
4. `add.md`: conservar todos os nove critérios detalhados de IMP-020 e acrescentar os quatro rótulos legados exatos como aliases rastreáveis, igualmente cumpridos.
5. `memory-bank/intents/001-ott-streaming/units/005-video/stories/003-reencaminhar-e-replicar-datagramas-pela-arvore-ativa.md`: separar a frase de aprovação do texto exato do critério legado de V-021, conservando ambos.
6. `.specsmd/aidlc/skills/inception/bolt-plan.md`: fechar corretamente a fence exterior do exemplo com fence interior; nenhuma instrução mudada.
7. `.specsmd/aidlc/skills/operations/deploy.md`: igual correção de fences no exemplo de histórico.
8. `.specsmd/aidlc/templates/construction/bolt-types/ddd-construction-bolt.md`: apresentar um caminho fictício de exemplo como literal, sem link para bolt inexistente; checkpoints inalterados.

O patch não reabre fechos, apaga aprovações, enfraquece critérios/testes ou
altera o validador. Os três documentos locais `.specsmd` são ignorados no
repositório: a proposta fica preservada neste patch; não se faz force-add.
A flag blocks=false do bolt ativo027 foi atualizada independentemente como
estado derivado das dependências já concluídas e não integra o patch histórico.

## Evidência e alcance

- [Controlo original](control-original-inputs.log): saída1, erro original de parse.
- [Primeiro ensaio](trial-proposed-documents-in-memory.log): saída1; superar o primeiro parse não resolveu o segundo, cujo [diagnóstico](trial-second-parse.json) identifica `model` nos metadados de012.
- [Ensaio intermédio](trial-complete-proposal.md):10 erros estruturais após as três normalizações; preservado como negativo. Um era a flag derivada de027, os outros motivam a proposta completa acima.
- [Ensaio da correção completa](trial-final-documentary-correction.md): saída0 e0 erros, **apenas com os oito documentos propostos substituídos em memória**.
- `git apply --check resolution.patch`: saída0. Não foi executado git apply para modificar ficheiros.

Só os documentos propostos foram substituídos nas leituras do ensaio; checks,
validador, fixtures e restantes inputs mantiveram-se. O SHA-256 do validador
e de cada documento original/proposto está no [manifesto](proposal.json).
Metadados normalizados têm a mesma representação semântica YAML.

**V-ADD real continua não aprovado.** A autorização futura para aplicar esta
correção documental e a execução normal posterior continuam pendentes antes
do fecho. O ensaio não satisfaz essa execução, F01–F20/V-022, regressão Java,
manual humano, revisão Waheed ou integração. LOCAL-01 não foi fechado.
