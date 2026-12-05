# Proposta de reposição — não executada,fora da autorização atual

## Decisão necessária IMP-025-ENV-01

O utilizador autorizou abrirDockerDesktop e leitura/preparação,mas proibiu
instalações e alterações de infraestrutura. Esse Desktop está aberto. A imagem
nomeada e o contentor antigos faltam. Recriá-los ou obter arquivosLinux ultrapassa
essa autorização;nenhuma operação abaixo foi executada.

1. **Restauro de artefactos conhecidos — opção preferida sem instalação de pacotes.**
   Identificar uma imagem local existente por ID verificado ou um arquivo exportado
   da imagem anterior;obter também arquivo JDK21 gráficoLinuxamd64 e libXtst.so.6
   Linux compatível,com origem,SHA-256 e lista de dependências. Se o arquivo da
   imagem existir,proposta:docker image load --input ARQUIVO_VALIDADO.tar;inspecionar
   o ID/digest earquitetura antes de criar o contentor. Sem arquivo/ID disponível,
   esta opção não é concretamente executável;não se inventa o artefacto ou hash.
   LinuxJDK/libXtst seriam extraídos SÓ numa pasta novaCORE/volume/ott/.../runtime,
   preservando originais/links internos,sem pacotes nohost/imagem e semdownloads
   automáticos. Os bináriosMacOS encontrados não são substitutos.

2. **Reconstrução do Dockerfile existente — exige autorização adicional explícita.**
   Não há imagem CORE nomeada encontrada para reutilizar. Alternativa:reconstruir
   CORE/container/Dockerfile inalterado,sobre a base declarada
   ghcr.io/eivarin/coreemu:9.2.1,com tag nova e sem alterar código/compose. Isto pode
   descarregar imagens/pacotes e executar apt dentro da NOVA imagem;não está
   autorizado por «sem instalações». Tag/apt não fixam o binário antigo;resultado
   será ambiente novo,a validar integralmente,não identidade com o014-core.
   Antes de executar,é preciso aprovar essa exceção operacional,conferir origem,
   disponibilidade,digest e espaço e fixar o conjunto de inputs. Não se escolheu
   este caminho por inferência,nem foi iniciado pull/build.

## Contentor proposto,depois de haver imagem aprovada

Criar APENAS core,com imagem identificada porID,samearchLinuxamd64,comando
core-daemon,privileged e três binds já previstos pelo serviçoMac existente.
Exemplo de comando PARA REVISÃO,com placeholders que impedem execução direta:

```bash
docker run --name core --detach --interactive --tty --privileged \
  --env DISPLAY=DISPLAY_LINUX_VALIDADO \
  --mount type=bind,src=ABS_CORE/volume,dst=/volume \
  --mount type=bind,src=ABS_CORE/.bashrc,dst=/root/.bashrc \
  --mount type=bind,src=ABS_CORE/topologies,dst=/root/.coregui/xmls/topologies \
  IMAGE_ID_CONFIRMADO core-daemon
```

Este comando CRIA infraestrutura:requer aprovação e imagem/runtime concretos.
Não invocar o launcher/compose por defeito enquanto a imagem faltar:podem tentar
construir/obter uma imagem ou colidir com o contentor. Depois de criado e verificado,
usaria docker exec no core existente paraCOREGUI/coletor,não umcomposeup extra.
Nenhum bind do projeto inteiro,porto host novo,DB/serviço alheio,volume apagado,
sistemaJava,Homebrew ou configuraçãoDocker seria alterado nesta proposta.

Display/cookie/forwarder são uma intervenção separada se exigirem alteração do
estado existente:primeiro diagnosticar,não usarxhost+,não abrirTCP6000global ou
editar preferências doXQuartz por inferência. A autorização pode limitar-se a
restaurar imagem/contentor/arquivos e deixar display pendente até haver proposta
com endpoints/cookie/alcance exatos. Sem janela real,não se presume GUI válida.

Não há arquivo de imagem ou origem/hashes doLinuxJDK/libXtst confirmados nesta
retoma. Para tornar a opção1 executável,é preciso indicar esses recursos;para
opção2,aprovar em separado a reconstrução e obtenção dos artefactos. Até lá,
preflight de aplicação e mediçõesCORE continuam interrompidos,Implement aberto.
