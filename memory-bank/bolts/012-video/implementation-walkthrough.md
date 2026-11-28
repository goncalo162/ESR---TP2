---
unit: "005-video"
bolt: "012-video"
stage: implement
status: approved
approved: 2026-11-28T22:45:21Z
created: "2026-11-28"
---
# IMP-020 — Implementação para revisão

## Implementado até ao checkpoint atual

O trabalho está limitado aos três caminhos de produção allowlisted:

- `Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java`
- `Projeto/src/main/java/pt/uminho/esr/ott/transport/UdpTransport.java`
- `Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java`

O transporte de vídeo OTT1 usa UDP próprio; controlo continua em TCP e
`Transport.java` não foi alterado. `StreamForwarder` valida contra snapshots,
encaminha bytes OTT1, aplica deduplicação, FIFO egress partilhada e counters.
`UdpTransport` mantém resolução DNS fora dos percursos de ingress e envio.
`OttApplication` integra o transporte e o forwarder e faz warmup dos hosts
pertencentes às confirmações visíveis.

## Q-C-52 — política aprovada

Por hostname ativo: tentativa imediata, retries após 500 ms e 1 s, jitter até
10% com teto de 5 s; três tentativas totais e cooldown de 5 s antes de novo
ciclo. Erros DNS são por host, não encerram o resolver nem tornam o serviço ou
controlo TCP fatais. O warmup usa `visibleAt(clock.getAsLong())`, remove do
cache/retry hosts que saem de todas as rotas visíveis e ignora resultado de
lookup obsoleto; se o host reaparecer, inicia ciclo novo. Perdas durante warmup
são fail-closed e não contam como prova V-021.

## Limites e validação pendente

O utilizador aprovou o checkpoint de Implement após revisão em
2026-11-28T22:45:21Z. Implement está fechado; Test não foi autorizado nem
iniciado e `current_stage` permanece `implement`. Não foram executados testes,
build ou V-021, e não se alega qualquer resultado de validação. V-021 verificará
datagramas em sinks UDP reais; não se alega consumo ou reprodução local, cuja
integração permanece pendente.

Nenhuma alteração foi autorizada fora dos três ficheiros de produção e quatro
ficheiros de teste allowlisted. `Projeto/target/.../createdFiles.lst` não faz
parte do âmbito e não foi alterado.
