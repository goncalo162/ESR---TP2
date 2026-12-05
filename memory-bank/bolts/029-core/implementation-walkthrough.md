---
stage: implement
bolt: "029-core"
status: pending-review
created: "2026-12-05T16:36:26Z"
---
# IMP-025 — Implement para revisão,prova CORE interrompida

## Summary

Plan e LOCAL-01/02 aprovados explicitamente. Ferramentas offline de preparação,
recolha e análise implementadas dentro da allowlist,sem Java/topologia/perfis/
infraestrutura alterados. Não se avançou para Test. A prova real afetada parou
antes de qualquer sessão/JVM/captura:docker ps no contexto desktop-linux falha
por inexistência do socket. O runtime temporário de014-core também está ausente.

## Structure Overview

O coletor usa o runtime aprovado e prefixos argv dos namespaces de uma sessão
CORE nova,preparada e confirmada pelo operador. Não instala nem inicia Docker,
não adivinha IDs/PIDs e não altera permissões/display/imagem. Os contadores por
ligação são derivados dos PCAPs,corroborados por deltas reais de frames/presented.
O analisador é independente do encoder Java e mantém os duplicados como erros.

## Completed Work

- [x] [measure-run.py](../../../experiments/scenario-1/tools/measure-run.py):staging
  de dados verificados com resolved_source,preflight limitado,cinco processos,
  três capturas,relógios/janelas/Stops,saídas explícitas e cleanup próprio.
- [x] [analyze-captures.py](../../../experiments/scenario-1/tools/analyze-captures.py):
  PCAP clássico Ethernet/SLL/SLL2/raw IPv4,OTT1,chaves/bytes,fronteiras fixas,
  perdas,Stop/poda,contadores PCAP e recusa de publicação sintética.
- [x] [test-analyzer.py](../../../experiments/scenario-1/tools/test-analyzer.py):49
  testes offline de parser/correlação/limites/fontes/saídas/cleanup. Fixtures de
  bytes literais próprios,não JPEGs/vídeo nem resultados CORE.
- [x] [golden bytes](../../../experiments/scenario-1/tools/fixtures/golden-ott1.hex)
  e [expectativas independentes](../../../experiments/scenario-1/tools/fixtures/golden-expected.json).
- [x] [Protocolo](../../../experiments/scenario-1/measurement-plan.md) e
  [manual preparado](../../../experiments/scenario-1/manual-instructions.md):
  procedimentos com dados reais a preencher,prazos/limites e sete confirmações.
- [x] metrics.csv criado apenas com o cabeçalho de docs09,zero medições.

## Resultados atuais e negativos

[Inventário](../../../experiments/construction/029-core/implement-01/test-inventory.json):
última execução offline49 testes,zero falhas/erros,OK. Não são1736testes Java
novos,nem V-025-B/G-CORE. Os logs anteriores permanecem sem sobrescrita:
28/2falhas;43/1falha+1erro;43/1falha;43/0;44/0;48/0;49/0.
Primeiro negativo:expectativas de diagnóstico/retorno ajustadas à API que devolve
INCONCLUSIVE em path inválida,sem enfraquecer a rejeição. Segundo:diretório
config explicitamente criado,pipe stdout fechado e PID só declarado terminado
quando start-time foi verificado (a ausência de /proc no Mac não é prova de fim).
Terceiro:expectativa de path canónica corrigida para alias /var→/private/var.
Logs/contagens preservados;as fontes exatas de cada tentativa negativa não foram
arquivadas individualmente. Código atual e hashes permitem repetir os testes atuais.

[Diagnóstico real do ambiente](../../../experiments/construction/029-core/implement-01/environment-readonly.json).
Nenhum processo CORE/Java/tcpdump foi iniciado nesta retoma. Os pequenos processos
Python dos testes de pipe/cleanup terminaram;nenhuma prova física CORE foi simulada
como real. Não foi feita cópia dos media para runtime nem publicada linha métrica.

## Key Decisions

- LOCAL-01/02 aprovadas:mesmos binários completos por SHA,origem efetiva registada;
  contadores PCAP nunca apresentados como contadores internos independentes.
- Três repetições,60s e meta7s permanecem aceites;7s não é SLA do enunciado.
- GrantRevision pode avançar por renovação saudável;consumidor,stream,epoch e
  autoridade continuam estáveis. Não se exigiu congelar uma revisão de lease.
- Clock mapping tem tolerância instrumental5ms;silêncio é verificado até ao cutoff
  conservador anterior a SIGINT,com flush separado. Não ignorar reaparecimento
  de tráfego posterior aos10s mínimos de ausência.
- A análise CLI Linux é processo separado com cap256MiB,para não impor esse
  limite ao espaço de endereços das JVMs. Sem dependências runtime novas.
- A sessão CORE foi criada externamente:remoção posterior depende de prova do
  operador;coletor não a declara removida por inferência nem apaga sessão alheia.

## Deviations from Plan e limitações

Sem alteração de âmbito. V-025-B real não pôde ser exercitado porque falta o
ambiente;capturas,integração real e três repetições permanecem por executar.
Prefixos/versão/imagem/JDK gráfico efetivos terão de ser verificados no CORE.
O analisador não suporta PCAPNG;coletor pede PCAP clássico tcpdump e interrompe
outro formato. Qdisc netem é conservadoramente recusado pelo preflight atual;
não se altera rede para contornar essa recusa. Remoção da sessão é externa.
Nenhuma conclusão de performance,multiplicidade real,poda real ou GUI é alegada.

## Dependencies Added

Nenhuma dependência Java/runtime,instalação,CI,linter ou cobertura percentual.
Python standard library é ferramenta offline de experiência. ADR-026 preservada.

## Developer Notes / checkpoint

G-CORE,V-025-B integral,manual humano antes de aprovar Test,revisão final Denji e
integração pendentes. Conferir os critériosA+B antes de fechar TASK-025;Luis emA
não é revisão Denji deB. Implement permanece para revisão/aceitação;stages_completed
contém apenasPlan. Sem staging,commits,push,uploads ou fecho.
[Pacote e preservação](../../../experiments/construction/029-core/implement-01/README.md).

Conferência final acrescentou casos de baseline semPlay,cronologia deStop inválida
e publicação atómica deCSV que preserva bytes anteriores. São49casos offline,
sem nova execução real. Baseline,Play e warm-up têm marcadores próprios emevents.csv.

A análise exige output novo e recusa sobrescrever resultados positivos ou negativos;
o caso adicional conserva os bytes do relatório anterior. Última execução49/0/0.
