# V-022 — matriz consolidada

20/20 famílias, 40/40 testes; aprovação Test pendente do manual pessoal.

| Família | Critério | Testes no XML | Manual (subconjunto) |
| --- | --- | ---: | --- |
| F01 | Permutações e bytes exatos | 1/1 | 2 |
| F02 | Fronteira real do codec e tamanho máximo | 2/2 | Só oráculo JUnit |
| F03 | Duplicados sem renovação de prazo | 1/1 | 5 |
| F04 | Payload conflitante | 1/1 | Só oráculo JUnit |
| F05 | Metadados contraditórios, incluindo READY | 2/2 | Só oráculo JUnit |
| F06 | Fronteira exata do deadline | 1/1 | 3 |
| F07 | Expiração sem novas entradas | 1/1 | 3 |
| F08 | Manutenção global e prazo próprio de READY | 2/2 | 4 |
| F09 | Entrada a meio sem reservar lacunas | 1/1 | 4 |
| F10 | Sequência máxima e reinício por época confiada | 1/1 | 7 |
| F11 | Overflow, desempate e ordem M→D→O | 3/3 | 5 |
| F12 | Capacidade 1/8 e reservas de payload | 2/2 | 5 |
| F13 | Horizonte terminal de 512 e MAX | 2/2 | 7 |
| F14 | Stream/época errados inertes | 1/1 | 6 |
| F15 | Isolamento de streams | 1/1 | Só oráculo JUnit |
| F16 | Instalação confiada de época | 1/1 | 6 |
| F17 | Rebind/revogação sem perder finais | 3/3 | 6 |
| F18 | Imutabilidade e projeções | 1/1 | 2 |
| F19 | Recusa/falha/reentrância no sink | 5/5 | 7 |
| F20 | Relógio, exclusão, limites e fecho | 8/8 | 3, 7 |

As famílias ligam aos nomes exatos e ao XML em [V-022-consolidated.json](V-022-consolidated.json). O manual é um subconjunto ilustrativo; não substitui os 40 oráculos.
