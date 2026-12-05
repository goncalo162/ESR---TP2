# IMP-025 — proposta dos artefactos Linux,não executada

[Proposta exata:URLs,versões,arquitetura,SHA e comandos](download-proposal.md),
[proveniência histórica e limites](historical-provenance.md),
[artefactos propostos emJSON](proposed-artifacts.json),
[script para revisão,não executado](prepare-linux-artifacts.sh),
[caches pesquisados](host-cache-readonly-inventory.json),
[contentores/imagens/cacheDocker](docker-readonly-inventory.json),
[volumes](volume-name-inventory.json),[âmbito](scope.json),
[manifesto desta evidência](manifest.json),[V-ADD](v-add.md).

DockerDesktop já aberto. Não encontrados artefactos originais nos locais
pesquisados. Os registos de014-core contêm versão21.0.13.1 eSONAME libXtst.so.6,
mas não publicador,build,URL ou hash binário históricos. Não se fabricou essa
proveniência. Foram consultados apenas metadados oficiais e checksums;nenhum
arquivoJDK.tar.gz oulib.deb foi descarregado. HEAD consultou só cabeçalhos.

Candidatos propostos:Temurin21.0.13.1+2 Linuxx64 eUbuntuJammysecuritylibxtst6
amd64,hashes publicados fixos. Exigem aceitação como reposição compatível,não
identidade histórica. TLS normal via curl do sistema;errosPythonSSL e sandbox
preservados,não se desativou validação ou alterou truststore/configuração.

Nenhuma extração,instalação,sessão,JVM,imagem nova ou reconstrução foi feita.
Não se usaram bináriosmacOS nem dados decontentoresDB. Código/pacoteoffline
aceite e manifests anteriores preservados. Implement aberto;G-CORE,V-025-B,
manual humano,Denji e integração pendentes. Sem staging,commits,push ou fecho.
