# Proveniência:factos históricos e limites

[014-core Test](../../../../memory-bank/bolts/014-core/test-walkthrough.md) regista
JDK gráfico21.0.13.1 e libXtst.so.6 compatível no volume,a imagem headless sem
libawt_xawt.so e cookieX11 separado. [manual-ready](../../014-core/test-01/manual-ready.json)
repete a versão e«from host»,sem URL,publisher,buildID ou hashes destes arquivos.
O manifesto de13entradas do cenário cobreXML,JAR,config/media e manifesto,não
os arquivosJDK/libXtst. Os hashes deJAR,vídeos e excertos não são hashes doJDK.

Pesquisa no históricoGit por arquivosjdk/libxtst não encontrou artefactos
versionados. CORE/volume só temREADME/curl-static;busca limitada em/tmp,TMPDIR,
Downloads,~/.cache eLibrary/Caches não encontrou nomes/sizes candidatos.
[Inventário host](host-cache-readonly-inventory.json). Não é uma alegação de busca
exaustiva em qualquercache privado/arquivo de nome e tamanho desconhecidos.

[Inventário Docker](docker-readonly-inventory.json):9contentores existentes,todos
parados,nãoCORE;8imagens inspecionadas por metadados,nenhuma candidataCORE;
cache de build0. [Volumes](volume-name-inventory.json):21nomes,nenhum candidato
CORE/runtime por nome;nenhum volume com label projetoCORE. O compose deCORE
usava bind deCORE/volume,agora semruntime. Não acedemos aos dados internos das
bases de dados alheias,nem criámos contentor para extrair arquivos das imagens.
Sem imagemCORE/contentor/arquivo antigo disponível,não se recuperam hashes
históricos por inferência. A plataformaLinuxamd64 é o alvo doDockerfile/daemon
atual,não uma inspeçãoELF preservada do artefacto histórico.

A proposta fixa ficheiros oficiais disponíveis da mesma versãoJDK documentada
eSONAME6 compatível comUbuntu22.04. Não prova mesma distribuição/build/binário
de014-core. Aprovar esta proposta significa autorizar esses candidatos identificados,
com novo preflight;se se exigir identidade binária histórica,é necessário fornecer
origem/hash/arquivo original e manter a preparação pendente até lá.
