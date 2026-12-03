# 014-core — confirmação pessoal na sessão CORE 1

A sessão já está aberta. O canvas `CORE Session(1) cenario1.xml`, os
terminais R e C1 e as duas janelas OTT estão no monitor principal. A janela
OTT mais à esquerda dessas duas é C1. Os terminais S, BOOT e C2 estão no outro
monitor. Os títulos dos terminais começam por `014-core`.
[Estado antes da repetição](manual-ready.json) · [Canvas](core-canvas.png)

1. **Topologia e terminais.** No canvas, identificar Servidor, Router1,
   Cliente1 e Cliente2. BOOT e S correm no Servidor. No terminal
   `014-core R — Router1`, escrever `neighbors`. Confirmar que o terminal
   aceita o comando, que a resposta é legível e que apresenta S, C1 e C2
   como `ACTIVE`. Confirmar `READY` nos cinco terminais.
2. **Vídeo em movimento.** No terminal `014-core C1 — Cliente1`, escrever
   `routes` e conferir um candidato para A por R com custo numérico e
   `expired=false`. Escrever uma vez
   `play 00000000-0000-4000-8000-000000000001` e conferir
   `requested=true`. Observar a janela C1 e escrever `video` duas vezes
   com alguns segundos de intervalo. Espera-se imagem em movimento e aumento
   de `frames` e `presented`. Se houver recusa, imagem parada ou perda
   de autoridade, registar a linha e o que se viu. O catálogo pode mostrar
   `UNAVAILABLE` antes de Play, mesmo com candidato não expirado.
3. **Stop e fecho.** Em C1, escrever `stop`, confirmar que a reprodução
   parou e escrever `quit`. Em C2, escrever `quit`. Depois, escrever
   `quit` em R, S e BOOT, por esta ordem. Verificar que as duas janelas
   OTT fecham e que cada terminal mostra `java_exit=0 awk_exit=0`.
   Os terminais ficam abertos para a leitura do resultado.
4. **Registo.** Indicar o que foi observado na topologia, nos terminais, no
   vídeo e no fecho. Anotar qualquer divergência. Manter a sessão CORE
   aberta até conferir os portos da aplicação após o fecho.

Os excertos filtrados da sessão ficam no volume local em
`CORE/volume/ott/scenario1-20261203T170120Z/runtime/manual-01/`. O ensaio
automático anterior está arquivado em separado.
[Resultado automático](diagnosis-01/result.json) ·
[Guia de arranque](../../../scenario-1/environment.md)
