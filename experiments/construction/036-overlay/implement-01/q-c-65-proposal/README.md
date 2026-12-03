# Q-C-65 — proposta exclusiva; não aplicada

`OttApplicationTest.java` é um **nono caminho Java**, apenas de teste, fora dos
8 aprovados. A produção permanece nos mesmos dois caminhos. Aguardar autorização
antes de aplicar [resolution.patch](resolution.patch); `git apply --check` passou,
o fonte real continua idêntico ao da entrada, por SHA-256 em [diagnosis.json](diagnosis.json).

O clean verify JDK21 terminou com **1736 testes, 1 falha, 0 erros, 0 ignorados**.
A falha única é D11a, linha797: aguarda a conjunção REQUIRED_DISCOVERY_MISSING,
NeighborUp e DISCOVERY_CACHE_REJECTION. Os dois primeiros existem, o terceiro não.
O XML captura N0 no timeout:1 diagnóstico de incompatibilidade,1Up saudável,
0Down,0DiscoveryAccepted e0rejeições da cache. Os logs finais incluem Down de
cleanup; não são a perda de uma segunda adjacência ACTIVE.

O peer N2 recebe HELLO e responde HELLO_OK com máscara alterada para0; o próprio
oráculo já confirmou rejeição pelos dois nós. N2 nunca chega a ACTIVE. Cada nó
fica com uma única adjacência inicial: **não ocorre ≥2→1**. ADR-037 proíbe a query
pré-perda que antes provocava a rejeição da cache por entrada configurada/self.
Esta é a causa sustentada **desta expectativa incompatível na nova regressão**;
não estabelece a causa das falhas históricas de D11a, R17 ou da recusa Play.

Patch proposto: retirar só essa condição pré-perda da espera e acrescentar
oráculos negativos de DiscoveryAccepted e DISCOVERY_CACHE_REJECTION, depois das
consultas CLI. Preserva todas as asserções existentes de handshake/máscara,
identidades, único Up, peers vivos, neighbors, recovery, ausência de FATAL,
bootstrap parado, help e shutdown. Preserva Timeout25s, await6s, prazos6/4/2/3/5s,
Sleep5ms e restantes testes. Não acrescenta uma perda artificial que alterasse o
sentido do cenário negativo. A resposta legítima de discovery sem autorização
de aprendizagem tem prova própria em NeighborDiscoveryTest.M03/D08 e no grafo
assimétrico; este D11a passa a exigir que a negociação recusada **não** crie crédito.

Depois de autorização: registar só este nono caminho no ADD/Design/contratos/índices,
aplicar o patch exclusivo, executar D11a, OttApplicationTest e clean verify JDK21
em novos diretórios. Apenas um clean verify aprovado pode fornecer um JAR novo.
Sem Test, manual, fecho, commit, push ou mudança de produção nesta proposta.
