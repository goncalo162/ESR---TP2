# Reposição Linux — proposta concreta,não executada

Sem download de binários,extração,instalação,sessão ou reconstrução de imagem.
Só metadados/checksums oficiais foram consultados e guardados. DockerDesktop
já aberto e daemon disponível. [Limites da proveniência histórica](historical-provenance.md).

## Artefactos exatos propostos

| Artefacto | Versão/arquitetura | Bytes | SHA-256 esperado do ARQUIVO |
| --- | --- | --- | --- |
| OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz |Temurin HotSpot21.0.13.1+2,Linuxx64|207869899|bb8a93f9ae6e7a693b2b721e85dbeff26ae1a77447985a8d7afcdd9c7cf6222e|
| libxtst6_1.2.3-1ubuntu0.22.04.1_amd64.deb |Ubuntu22.04 security,2:1.2.3-1ubuntu0.22.04.1,amd64|13436|1cda20d06d364fbe534755cfbe60e387fcecac537e7ab5b8c7a9e83bffd911f8|

JDK URL:
https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz

libXtst URL (HTTPS,HEAD200/13436bytes conferidos):
https://security.ubuntu.com/ubuntu/pool/main/libx/libxtst/libxtst6_1.2.3-1ubuntu0.22.04.1_amd64.deb

Fontes:[release oficial](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13.1%2B2),
[API oficial](https://api.github.com/repos/adoptium/temurin21-binaries/releases/tags/jdk-21.0.13.1%2B2),
[checksum publicado](https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz.sha256.txt),
[pacote Ubuntu/checksum](https://packages.ubuntu.com/jammy/amd64/libxtst6/download).
O digest da API e o checksum textual doJDK coincidem. Estes são hashes dos
arquivos distribuídos,não dejava/libXtst extraídos nem do que foi usado em014.
[Metadados normalizados](proposed-artifacts.json).

## Destinos e comandos propostos

[prepare-linux-artifacts.sh](prepare-linux-artifacts.sh) é a proposta completa,
**não executada**. Depois de autorização específica,correria da raiz:

```bash
bash experiments/construction/029-core/linux-artifacts-01/prepare-linux-artifacts.sh --authorized
```

Cria pasta única temporáriaCORE/volume/ott/imp025-linux-XXXXXXXX. Downloads em
`downloads/`;JDK extraído em`runtime/jdk/`;payload de.deb em`runtime/libxtst6/`.
Não se usa apt/dpkg-i,pacote global,Homebrew,JAVA_HOME permanente ouDockerfile.
O arquivo.deb é extraído comar/tar,não instalado. Não se executa oJDKLinux noMac.
As ferramentascurl/ar/tar/file/shasum devem existir;se codec de.tar do.deb não
for suportado,parar,preservar negativo e propor separadamente,nunca instalar.

O script confere ambos os SHA ANTES deextrair,verifica formatoELF64/x86-64 e
presença delibawt_xawt.so/libXtst.so.6,regista versões/fontes e hashes dos binários
extraídos. Dependências nativas só poderão ser verificadas comldd numLinux
compatível,depois de contentor restaurado e mediante autorização própria.
`LD_LIBRARY_PATH` seria aplicado apenas à invocação,no volume novo,sem cópias
para/usr/lib nem alterações globais. Se faltar outra.so,não obter pacotes
adicionais ou abrir sessão;apresentar nova proposta com nomes/origens/hashes.

## Fronteira da autorização solicitada

Autorizar apenas estes2downloads e preparação temporária emvolume permitiria
preparar os ficheiros. NÃO autoriza criar/reconstruir/importar imagem,criar/iniciar
contentorCORE,mudarX11/firewall/cookieglobal ou executar sessões/medições.
Imagem/contentorCORE continuam ausentes;os2artefactos não resolvem esse bloqueio.
A proposta anterior de infraestrutura continua separada e não executada.

Não há prova da origem/hash exatos doJDK/libXtst históricos. Estes candidatos
precisam de aceitação como reposição compatível por versão/arquitetura/ABI,
não devem ser registados como arquivos originais recuperados. Implement continua
aberto;G-CORE,V-025-B,manual humano,Denji e integração pendentes. Sem staging,
commits,push ou fecho.
