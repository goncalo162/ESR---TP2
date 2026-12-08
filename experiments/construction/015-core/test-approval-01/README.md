# 015-core — aprovação de Test e arquivo de evidência

Luis aprovou Test, dispensou a repetição manual completa, aprovou G-CORE e confirmou o parecer favorável de Waheed sobre a versão com o oráculo revisto de A5. A aprovação posterior fica registada separadamente do relatório pessoal. A tentativa humana de A1 confirmou o canvas, teve os dois pedidos de Play aceites e terminou por interrupção durante o baseline, antes do corte. O resultado permanece `INCONCLUSIVE`. A sessão foi removida e as somas de verificação do relatório original conferiram. [Aprovação](approval.json) · [Relatório pessoal](../../../scenario-2/failures/runs/imp026-20261208T162132Z-4f7f1adc/run/manual-report.json) · [Matriz técnica](../test-a5-oracle-01/matrix.json)

O arquivo `captures.tar.zst` contém os 93 PCAPs técnicos e pessoais, incluindo os negativos, com os caminhos originais e os bytes verificados por SHA-256. Os logs, manifestos e relatórios permanecem disponíveis individualmente. As cópias extraídas dos PCAPs ficam disponíveis no espaço de trabalho. [Verificação do arquivo](archive-verification.json) · [SHA-256 do arquivo](captures-archive.sha256) · [SHA-256 dos PCAPs](captures.sha256)

Para recuperar os PCAPs a partir de uma cópia do repositório, correr na raiz:

```bash
proof=experiments/construction/015-core/test-approval-01
zstd --long=27 -dc "$proof/captures.tar.zst" | tar --skip-old-files -xf -
sha256sum -c "$proof/captures.sha256"
```
