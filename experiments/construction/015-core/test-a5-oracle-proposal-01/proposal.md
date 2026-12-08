# A5 — proposta de revisão do oráculo

**Revisão e âmbito aprovados por Luis.** A ligação afetada é R1↔R2. O oráculo anterior verificava `NeighborDown` e a identidade de sessão a partir de C1, que está ligado a R2 pelo enlace de acesso. A estabilidade de C1↔R2 é uma observação independente sobre a entrega ao cliente. A revisão usa a ligação efetiva de R1↔R2 para distinguir as duas formas de recuperação. [Oráculo](../../../scenario-2/failures/oracles.py) · [Perfil CORE](../test-completion-01/a5-profile-proposal.md)

## Evidência histórica

Os três ensaios do perfil isolado mantêm `FAIL`. `ip route get` mostrou o desvio R1↔R3↔R2 nos dois sentidos para os endereços anunciados `10.0.0.1` e `10.0.4.1`. `ss` mostrou que o socket original de R1 tinha origem em `10.0.2.2`, no enlace cortado. Ambos os lados registaram `NeighborDown` com `TRANSPORT`, seguido de uma sessão nova com um tuplo recíproco que usava `10.0.3.1` e outro porto efémero em R1. A última amostra com o tuplo original foi posterior à primeira observação das duas rotas revistas nas três execuções. C1↔R2 manteve o seu tuplo e os seus `connectionId` durante as janelas observadas. [Prova técnica original](../test-a5-profile-01/report.md)

Os PCAPs existentes contêm UDP à entrada de C1 e C2. Em C1, a sequência `733` da época original de cada execução chegou completa de R2 depois da observação das duas rotas revistas, mas antes da última amostra que ainda mostrava o TCP original de R1↔R2. Uma leitura adicional dos PCAPs já arquivados confirmou também frames completos de R2 na mesma época após a primeira observação recíproca da ligação de substituição. Os tempos abaixo são relativos à conclusão do corte. [Leitura dos arquivos, sem nova execução](archived-findings.json)

| Execução | Primeiro avanço de `presented` | Última amostra com o TCP original R1↔R2 | Primeira amostra com o TCP de substituição R1↔R2 | Primeiro frame completo em C1 após essa amostra |
| --- | ---: | ---: | ---: | --- |
| A5-r01 | 10,43 ms | 3 091,21 ms | 4 072,55 ms | `799` aos 7 617,38 ms |
| A5-r02 | 5,80 ms | 3 190,87 ms | 4 090,37 ms | `779` aos 5 667,68 ms |
| A5-r03 | 4,57 ms | 3 076,02 ms | 5 062,40 ms | `775` aos 5 813,86 ms |

Faltam PCAPs no desvio R3 para demonstrar o trânsito do TCP e dos fragmentos específicos de R1 a R2. Os arquivos atuais dão a ordem das observações de rota, sockets e receção em C1. A localização do tráfego no percurso revisto e a ordem exata entre o desvio e o estabelecimento da ligação de substituição ainda carecem dessa prova. `presented` mede a apresentação local. Um avanço pode corresponder a um frame que já estava em fila e fica registado como métrica, sem inferência sobre a rota.

## Contrato proposto

### Provas comuns

1. **Fixar a ligação original.** Antes do corte, identificar nos JVMs de R1 e R2 um único socket estabelecido com endereços e portos recíprocos. Fixar os dois `connectionId` locais e os eventos que identificam as sessões. Guardar a projeção de C1↔R2 separadamente.
2. **Demonstrar o desvio.** Registar as consultas IP nos dois sentidos com origem e destino explícitos. Incluir os endereços efetivos do tuplo R1↔R2, original ou de substituição conforme o ramo, e o tuplo de dados R1→R2. Guardar respostas de rota inalcançável como evidência. Provar o trânsito no caminho R1↔R3↔R2 por capturas nas duas interfaces de R3, `eth1` para R1 e `eth0` para R2. Correlacionar o TCP por tuplo exato, flags, sequência e ACK e distinguir retransmissões. Nas consultas e nos PCAPs, a verificação de rota para o endereço anunciado pode coexistir com a perda do socket que usava o endereço do enlace cortado.
3. **Provar o frame.** Na janela de falha, seguir um frame com sequência superior ao máximo completo observado antes do corte, na mesma stream e época. Correlacionar todos os fragmentos OTT1 nas duas interfaces de R3, no sentido R1→R2, e à entrada de C1, vindos de R2. Usar stream, época, sequência, número e índice de fragmentos e hash da carga útil. Exigir a ordem entrada em R3 → saída para R2 → receção em C1 e os limites de relógio e integridade de captura atuais. C1 deve manter a identidade da intenção e mostrar avanço de apresentação após a prova de entrega. Guardar também, à parte, o primeiro avanço amostrado de `presented` e o seu intervalo.
4. **Datar as observações.** Usar o tempo de captura para o tráfego e intervalos para consultas e snapshots. Registar `NeighborDown` e `NeighborUp` por observador e correlacioná-los pelo `connectionId` e pelos tuplos recíprocos. O instante em que o logger recebeu um evento é uma observação. Uma ordem só fica provada quando os limites de observação a separam. Repor o enlace e verificar a observação e o fecho nas janelas existentes.

Para a ordem da reconexão, o limite superior da observação de IP é o fim da segunda consulta que confirma o desvio nos dois sentidos. Confrontá-lo com o ACK que completa o handshake do novo tuplo visto no desvio, considerando a incerteza dos relógios. As consultas aos pares de endereços configurados e aos endereços candidatos das interfaces sobreviventes começam antes de conhecer o porto efémero novo. Só conta o par que aparecer no tuplo efetivo. A prova de entrega do frame começa depois da confirmação das duas sessões novas, sem contar os frames completos que chegaram entretanto a C1.

### Classificação e veredicto propostos

| Classificação | Evidência exigida na janela de falha |
| --- | --- |
| `IP_RECONVERGENCE_SAME_SESSION` | O mesmo tuplo original tem tráfego TCP bidirecional pelo desvio, com os dois `connectionId` originais ainda ativos e sem `NeighborDown` correspondente durante a janela. A prova de entrega do frame ocorre após o desvio confirmado e com a ligação original preservada. |
| `IP_CHANGE_AND_RECONFIRMED_OVERLAY` | Os `NeighborDown` correspondem à ligação original. O desvio bidirecional é confirmado antes de completar a ligação de substituição. O handshake atravessa o desvio e os `NeighborUp` dos dois lados identificam os novos `connectionId`, associados ao novo tuplo recíproco. A prova do frame usa fragmentos que atravessaram o desvio após confirmar a nova ligação. |

Proponho que cada classificação conte como `PASS` de A5 quando a sua prova inteira estiver demonstrada, com a classe explícita no relatório. A reconexão fica identificada como tal. Uma ordem ambígua, a ausência de prova do caminho de um frame ou uma quebra de sessão sem reconexão comprovada deixam `FAIL` quando o corte foi executado e a recolha técnica é válida. As regras vigentes para ausência de precondições e erro de recolha continuam a aplicar-se.

## Âmbito aprovado

A revisão proposta abrange apenas `collect.py`, `a5_profile.py`, `oracles.py` e os controlos offline em `test-oracles.py`, sob `experiments/scenario-2/failures/`. A prova adicional usa capturas próprias limitadas no CORE e o cleanup existente. Preserva o perfil, XML, OSPF, JAR, aplicação, número de repetições, cadência, prazos e janelas. Os outros casos e os arquivos históricos conservam os seus critérios e veredictos. Os controlos propostos exercitam os dois resultados positivos, C1↔R2 estável com a ligação afetada perdida, tuplo trocado com sessão antiga, eventos ausentes, ordem ambígua e frame incompleto ou de outra época. Um `presented` precoce é aceite como observação nos controlos das duas classes, com a prova do percurso dependente dos fragmentos capturados.

Luis aprovou os quatro auxiliares e três novas repetições após os controlos offline. Os veredictos e as evidências originais mantêm-se. V-026-A, o manual e G-CORE permanecem pendentes. O fecho de 015-core exige revisão de Waheed e integração.
