# V-026-A — ensaios técnicos no CORE

O cenário usa o `cenario2.xml` existente, seis namespaces, sete JVMs, o JAR normal aprovado em V-025-B e os conteúdos completos A/B. S difunde A a 10 FPS com loop. O montador verifica os hashes antes de abrir o cenário. O baseline dura 60 s após 10 s de estabilização. Cada falha tem uma janela fixa de 30 s, com 60 s para o bloqueio UDP, e a reposição é observada por mais 30 s. Há um orçamento de 20 s por prontidão/admissão e 600 s por repetição, incluindo a reserva de cleanup. [Plan aprovado](../../../memory-bank/bolts/015-core/implementation-plan.md) · [Manifesto do cenário](../config/manifest.json)

## Preflight e lançamento

Executar na raiz do repositório, num terminal da sessão gráfica X11. O auxiliar usa o contentor `core` existente. Copia para uma pasta nova do volume o JDK 21 gráfico e a biblioteca X11 já verificados por hash. O preflight verifica a sessão e a identidade dos seis namespaces, os percursos IP com endereço de origem explícito, o volume, o `nft` disponível e uma janela Swing em C1 e C2. Verifica e remove a sua sessão no fim.

```bash
python3 -B experiments/scenario-2/failures/prepare-core.py
```

Com Implement revisto, uma repetição técnica de A1 pode ser iniciada com o comando abaixo, trocando a condição conforme a série. O protocolo pede três repetições independentes de A1 até A6. Cada comando cria um identificador de execução, sessão, instâncias e capturas próprios e devolve o resultado. Guardar os negativos de cada condição e a sua razão antes de uma nova execução. A confirmação de um ensaio individual fica associada a essa execução.

```bash
python3 -B experiments/scenario-2/failures/prepare-core.py --case A1
```

## A1–A6

| Caso | Evento | Evidência pedida |
| --- | --- | --- |
| A1 | Morte da JVM do relay que entrega a C1 e regresso posterior | Identidade do processo e saída 137, encaminhamento IP preservado, `NeighborDown` da sessão anterior, frames pelo relay sobrevivente, avanço em C1 na mesma stream/época/consumidor e nova sessão após o regresso. |
| A2 | Destruição da ligação TCP identificada e bloqueio das novas ligações dessa aresta | Tuplo TCP e PID do cliente, regras de controlo isoladas, sessão anterior perdida, retoma pelos datagramas do outro relay e nova sessão após remoção das regras. |
| A3 | Isolamento de C1 dos demais endpoints OTT | Sessões perdidas, falta de autoridade, `UNAVAILABLE` sem avanço de apresentação e continuidade de C2. Registo da reposição. |
| A4 | Bloqueio do vídeo UDP na direção parent→C1 | Contador da regra, ausência de datagramas em C1, contagem de frames, sessão TCP igual, amostras RTT frescas e progresso de C2. A limitação observada e a reposição ficam registadas separadamente. |
| A5 | Corte do enlace físico selecionado entre Router1 e Router2 ou Router3 | Estado dos extremos, rotas IP nos dois sentidos antes/durante/depois, sessão e origem dos datagramas. A classificação de reconvergência IP exige continuidade da sessão. Mudança de sessão é correlacionada separadamente com nova entrega. |
| A6 | Stop de C1 | Stop confirmado e progresso de C2 na mesma stream/época/consumidor. A origem dos frames imediatamente antes do Stop é registada, incluindo mais de um ramo observado na janela curta. |

Em A2, as listagens `ss` aceitam IPv4 e IPv4 mapeado. O filtro exato é conferido contra o tuplo e o PID antes de destruir o socket. As listagens após o corte verificam que o alvo desapareceu e que o tuplo alternativo permanece estabelecido. O manifesto guarda ambas as identidades em `tcp_cut`.

Em A5, `events.json` regista o intervalo de cada consulta IP por direção, a observação da sessão de overlay em C1, a chegada do snapshot de vídeo ao logger e as fronteiras de corte e restauro. Continua a aplicar-se a classificação do oráculo existente.

Para o perfil aprovado de A5, seleciona `a5-single-parent` explicitamente. O manifesto mantém o XML e o JAR aprovados e retira apenas a aresta overlay R3–C1. O relatório acrescenta `a5_profile_evidence`, com as rotas IP nos dois sentidos, os tuplos TCP e `connectionId` de R1↔R2 e C1↔R2, e o primeiro frame novo de R2 após a observação das duas rotas. O veredicto continua a ser o do oráculo atual.

```bash
python3 -B experiments/scenario-2/failures/prepare-core.py --case A5 --profile a5-single-parent
```

`routes` e `trace` registam a seleção e o diagnóstico. A receção de frames completos e o estado de vídeo com autoridade identificam a entrega efetiva. Um corte por relay exige um único parent identificado nos três segundos prévios. Em A6, o evento incide sobre C1 e o oráculo admite frames de R2 e R3 quando ambas as sessões estão ativas. O resultado de recuperação distingue a interrupção de receção observada no PCAP do intervalo de apresentação amostrado em `video`. Em A1/A2, a meta inicial de 10 s é reportada com os limites permitidos pela amostragem.

O auxiliar arquiva `manifest.json`, `events.json`, `counter-snapshots.json`, `analysis.json`, `manual-report.json`, `cleanup.json`, PCAP, logs e SHA-256. A remoção externa da sessão fica em `close-observed.json`. As regras e os enlaces da execução são restaurados, as JVMs próprias recebem `quit` e o auxiliar verifica saídas, portas e captura. Um resultado inconclusivo mantém os artefactos que chegaram a ser recolhidos.

## Repetição humana

Na etapa Test, corre o auxiliar para cada condição aplicável com `--kind human --operator Luis`. Exemplo de A6:

```bash
python3 -B experiments/scenario-2/failures/prepare-core.py --case A6 --kind human --operator Luis
```

Mantém visíveis o canvas e as duas janelas de vídeo. O auxiliar controla Play, Stop, falhas e reposição. Nos prompts `OPERATOR`, confirma o canvas, a reprodução inicial, a reação à condição e ao restauro, e por fim a análise e o fecho. Descreve o que observaste ou escreve `FAIL` com o motivo. Em A4 observa também se C2 continua e se C1 retoma após reposição. Em A5 consulta a mudança das rotas e o estado das sessões no relatório. Em A6 observa a paragem de C1 e a continuidade de C2. Guarda o caminho impresso em `EVIDENCIA=` para o registo pessoal.

O subensaio técnico V-035/D22 tem perfil, comando e evidência próprios. Em Test, executar as três repetições de D22 em separado das 18 repetições de A1–A6. A apresentação decorre com a aplicação em operação normal. [V-035/D22 no CORE](d22.md)
