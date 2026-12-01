# V-023 — consolidação atual

U01–U19:34 testes automáticos aprovados. U20/G-GUI e aprovação Test pendentes.

| Caso | Critério | Oráculos automáticos | Estado |
| --- | --- | ---: | --- |
| U01 | Catálogo, UUID e revisão | 1 | PASS |
| U02 | Seleção idempotente | 1 | PASS |
| U03 | Admissão/confirmação sem vídeo não são PLAYING | 1 | PASS |
| U04 | Troca espera retirada, seleção rápida coalescida | 2 | PASS |
| U05 | Stop antes/depois de confirmação | 1 | PASS |
| U06 | Fecho idempotente e recursos | 1 | PASS |
| U07 | Época/revisão/watermark/MAX | 2 | PASS |
| U08 | Indisponibilidade e recuperação autoritativa | 1 | PASS |
| U09 | Headless recusa GUI | 1 | PASS |
| U10 | JPEGs independentes e pixels | 1 | PASS |
| U11 | Limites/formato e recuperação | 2 | PASS |
| U12 | Reader/cleanup/primária e secundária | 5 | PASS |
| U13 | Decode fora do EDT; EDT real | 1 | PASS |
| U14 | Mailboxes e reserva física | 1 | PASS |
| U15 | Despacho coalescido e wakeup | 1 | PASS |
| U16 | Contexto/resultado antigo inerte | 3 | PASS |
| U17 | UNWIRED/falhas inesperadas e fatalidade | 4 | PASS |
| U18 | Prazo global e prova física de fecho | 3 | PASS |
| U19 | Recusa/correlação/retirada de intenção | 2 | PASS |
| U20 | Janela real, quatro conteúdos e manual pessoal | 0 | PENDENTE: manual/janela real |

Os dois novos oráculos de cleanup sob U12 cobrem também U17. [Nomes/XML/fontes](V-023-consolidated.json). O ensaio automático do roteiro não satisfaz U20.
