# IMP-025 /029-core — checkpoint Implement (preparação offline)

[Walkthrough](../../../../memory-bank/bolts/029-core/implementation-walkthrough.md),
[Plan aprovado](../../../../memory-bank/bolts/029-core/implementation-plan.md),
[entrada/autorização](entry.json),[ambiente em leitura](environment-readonly.json),
[inventário de testes reais](test-inventory.json),[preservação](preservation.json),
[diff](implement.diff),[numstat](implement.numstat),[manifesto](manifest.json),
[V-ADD](v-add.md).

Apenas Implement. Última execução49 testes offline OK;negativos01/02/03 e verde04
preservados. Não é regressão Java,nem sessão CORE,vídeo,GUI ou manual humanos.
Docker desktop-linux sem socket e runtime transitório ausente:prova afetada
interrompida antes do arranque. Sem instalação/infraestrutura de substituição.
O coletor/analisador ainda exigem integração real na bancada disponível.

metrics.csv só tem cabeçalho;nenhuma linha fictícia,PCAP real ou medição antiga
reutilizada. Originais de014-core e seus negativos/limitações intactos. Fontes,
JAR/media,configuração,XML,testes históricos,POM e demo preservados.
G-CORE,V-025-B,manual humano,Test,Denji e integração pendentes. TASK-025 só fecha
com conferência deA+B. Sem staging,commits,push,uploads ou fecho.

O diff/numstat apresenta os oito metadados tracked mais os dez novos documentos/
ferramentas/fixtures/CSV por no-index;exclui os próprios controlos de evidência
para evitar diff recursivo. [Allowlist de revisão](allowlist.txt) e manifesto
incluem também toda a evidência. Não autorizam staging. [Oráculos](oracle-status.json).
[V-ADD final](v-add-final.md). Baseline,Play e warm-up possuem eventos explícitos.
