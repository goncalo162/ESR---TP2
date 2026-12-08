# V-026-A — A5 com o oráculo revisto

Luis aprovou a revisão do oráculo nos quatro auxiliares propostos. Continuaram fixos o JAR aprovado, o perfil `a5-single-parent`, o XML, OSPF, as janelas e os prazos. As três repetições CORE terminaram em `PASS`, todas na classe `IP_CHANGE_AND_RECONFIRMED_OVERLAY`. Os `FAIL` originais conservam os seus veredictos. [Revisão aprovada](../test-a5-oracle-proposal-01/proposal.md) · [Matriz consolidada](matrix.json)

## Prova das três repetições

O tempo é relativo à conclusão do corte. As duas rotas IP do novo tuplo TCP e do tráfego de dados ficaram observadas antes do ACK que completou o handshake. Os PCAPs de R3/`eth1` e R3/`eth0` registaram o handshake, e os logs correlacionaram os `NeighborDown` originais com os `NeighborUp` novos em R1 e R2. Depois da nova ligação confirmada, as capturas associaram todos os fragmentos do frame da mesma época às duas interfaces de R3 e à receção em C1. A sessão de acesso C1↔R2 foi acompanhada separadamente.

| Repetição | Desvio do novo tuplo nos dois sentidos | Handshake completo | Primeira sequência provada em C1 | Primeiro avanço de `presented` |
| --- | ---: | ---: | --- | ---: |
| [A5-r01](A5-r01/run/analysis.json) | 108,63 ms | 3 619,52 ms | `868`, 11 fragmentos, aos 14 489,97 ms | 124,47 ms |
| [A5-r02](A5-r02/run/analysis.json) | 1 036,39 ms | 3 755,06 ms | `760`, 9 fragmentos, aos 4 292,18 ms | 142,85 ms |
| [A5-r03](A5-r03/run/analysis.json) | 1 041,20 ms | 3 470,15 ms | `786`, 9 fragmentos, aos 6 323,09 ms | 38,10 ms |

As rotas bidirecionais do par de dados ficaram observadas aos 1 008,92 ms, 1 007,77 ms e 1 025,76 ms, respetivamente. A primeira amostra de apresentação após o frame provado ocorreu aos 15 085,52 ms, 5 136,48 ms e 7 167,19 ms. O primeiro avanço do contador indicado na tabela fica como métrica de apresentação. A prova de trânsito vem da sequência dos fragmentos e dos tempos dos PCAPs. Os dois lados de C1↔R2 mantiveram as sessões e o tuplo original nas 30 amostras de cada janela de corte.

## Controlos e fecho

Antes do CORE, os controlos offline validaram as duas classificações e recusaram a falta de socket R1↔R2, os IDs antigos associados ao novo tuplo, `NeighborUp` em falta, ordem de IP e TCP ambígua, uma travessia TCP incompleta e frames de outra época ou com fragmentos em falta ou metadados incompatíveis. A suite A1–A6 passou 20 testes, incluindo os subcasos da revisão. Os 13 controlos de D22 ficaram verdes. A primeira repetição tinha sido lançada antes de acrescentar a verificação de metadados comuns entre fragmentos. A releitura dos seus PCAPs com o analisador final produziu o mesmo `PASS`, a mesma classe e os mesmos 11 fragmentos de `868`. [Controlos A1–A6](offline-final-a1-a6.log) · [D22](offline-final-d22.log) · [Releitura A5-r01](r01-final-parser-check.json)

Os três restauros e fechos foram confirmados. Os quatro pontos de captura tiveram zero descartes de kernel e da interface em cada repetição. Preservaram-se as capturas, as análises e os hashes. V-026-A está tecnicamente consolidado. O manual pessoal, a aprovação de Test, G-CORE, Waheed e integração continuam pendentes. [Fecho](staging-cleanup.json) · [Inputs finais](final-inputs.sha256) · [Roteiro pessoal](../test-01/manual.md)
