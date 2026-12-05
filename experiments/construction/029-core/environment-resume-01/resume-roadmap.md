# IMP-025 — roteiro de retoma do ambiente014-core

Implement continua aberto. Preparação offline aceite,não integração real do
coletor. Docker Desktop foi aberto por autorização explícita;daemon acessível
após aprovação de acesso em leitura ao socket. Sem instalação ou alteração de
imagem/contentor,sem sessãoCORE,JVM ou captura. [Estado real](resource-status.json).

## Inventário:disponível versus temporário a repor

| Recurso | Estado observado agora | Próxima verificação/ação |
| --- | --- | --- |
| Docker Desktop/CLI | Instalados;Desktop aberto,daemon responde | Conservar desktop-linux;sem reset/update/settings. |
| Contentor core | docker inspect:No such object | Recriação depende de autorização de infraestrutura. |
| Imagem core-core:latest | docker image inspect:No such image | Restauro por artefacto/ID conhecido ou reconstrução autorizada separadamente. |
| Imagens com nomesCORE consultados | Listagem vazia | Não concluir que um ID não etiquetado foi identificado;imagem original não provada disponível. |
| CORE9.2.1 | Declarado no Dockerfile/histórico | Versão executável atual só verificável após contentor reposto;tag não é digest. |
| JAR normal aprovado | Existe no repositório,hash conferido no candidato | Conferir67c59771b93e3fd17ce98d1e2c0d3ae00827f15b4b2461dc045fd48e8a1edb81 antes de copiar. |
| Topologia/perfis/filtro | Existem,inalterados,hashes no manifesto do cenário | Copiar para run nova e conferir13linhas deSHA256SUMS. |
| A/B completos | Existem nos resources,hashes já conferidos | Usar LOCAL-01 aprovada e registar resolved_source;sem descarregar/reencodar. |
| Runtime antigo CORE/volume/ott/scenario1-20261203T170120Z | Ausente | Criar pasta de sessão nova;jamais reconstruir provas antigas por cima. |
| JDK gráfico Linux21.0.13.1 usado emA | Não encontrado no volume/temporários inspecionados | Arquivo Linux amd64 completo compatível,com origem/hash a fornecer/validar. |
| libXtst.so.6 Linux usada emA | Não encontrada no volume aprovado | Repor ELF Linux amd64 compatível e dependências,sem usar dylib do host. |
| Java21/libXtst do host | file identifica Mach-O(macOS),nãoELF | Não copiar para Linux como se fosse runtime compatível. |
| X11/Xquartz/xauth/xdpyinfo | Ferramentas presentes em/opt/X11 | Não prova servidor acessível ou GUI;DISPLAY só é configuração. |
| Cookie/display da sessãoA | Temporários,não arquivados como credenciais | Autorização por sessão a repor,depois verificar janela;sem logar cookie nem xhost+. |

[Compatibilidade dos binários](host-binary-compatibility.json),
[referências históricas](historical-resource-references.json),
[diagnóstico Docker sem permissão sandbox](docker-version.log),
[consulta aprovada do daemon](docker-version-approved.log),
[contentor](core-inspect.log),[imagem](core-image-inspect.log),[listagem](core-images.log).
O erro permission denied da primeira leitura é da sandbox,não prova de daemon
indisponível;após aprovação,o daemon respondeu. O bloqueio atual é falta do
contentor/imagem nomeada/runtimeLinux,não o erro de socket anterior à abertura.

## Retoma operacional,sem executar enquanto faltar autorização

1. Escolher e autorizar a [proposta de reposição](recreation-proposal.md). Nenhum
   pull/load/build/run/create,start decontentor,mount novo ou forwarderX11 foi feito.
2. Conferir os artefactos:arquivo/digest da imagem Linuxamd64,origem/hash de cada
   arquivoJDK/libXtst e compatibilidade. Não há hashes históricos suficientes do
   JDK/libXtst para alegar identidade binária;uma versão equivalente exige validação
   nova,sem reescrever a aceitação deA. Não assumir disponibilidade do registry.
3. Repor somente o contentorCORE previsto,preservando os três bind mounts do
   serviçoMac do compose:CORE/volume→/volume,CORE/.bashrc→/root/.bashrc e
   CORE/topologies→/root/.coregui/xmls/topologies. Privileged é o estado previsto
   pelo compose existente,mas criar esse contentor precisa da autorização pedida.
   Não iniciar/tocar nos contentores de bases de dados e restantes serviços do host.
4. Executar measure-run.py stage para uma pasta NOVA do volume existente,após
   hashes,com A/B completos eJAR aprovado. Este passo está no âmbito de dados já
   aprovado,mas nesta retoma não foi executado porque faltam os recursos de ambiente.
   O helper preserva os originais e regista resolved_source. A/B não entram
   duplicados na allowlist versionada. Repor JDK/Linuxlibs em pasta runtime
   separada aprovada;não alterarJAVA_HOME doDockerfile ou pacotes da imagem.
5. Display:abrir somente servidorX11 existente quando autorizado/necessário,
   verificar acesso/cookie por sessão,libsELF e java.desktop no JDKLinux. Não ativar
   escutaTCP global,desativar autenticação ou editar xhost/settings por inferência.
   Se o métodoX11 deA não puder ser refeito com o estado existente,parar e apresentar
   a intervenção exata. Não reutilizar o cookie da antiga sessão ou colocá-lo noGit.
6. Abrir nova sessão do XML existente;sem alterar links/interfaces/rotas por defeito.
   ConfirmarCORE9.2.1,imagem/digest,JDKreal,ifindex/IP/MTU,rotascomfrom,IPforwarding,
   sockets livres,baseline sem perda/duplicação e cinco perfis13hashes. Registar o
   IDreal e prefixos de namespace dos terminais,não IDs de relatórios antigos.
7. Só após tudo conferir,executar preflight do coletor e UMA prova técnica nova.
   Capturas válidas e janelas conformePlan;depois completar as três repetições
   autorizadas,se não surgir divergência. RecusaPlay,captura inválida ou ambiente
   divergente implica preservar negativo e parar a prova afetada;sem tuning ou
   alteração deJava para passar. [Manual preparado](../../../scenario-1/manual-instructions.md).
8. Conferir saídas próprias,PIDs/threads/sockets,fechar só a sessão criada e guardar
   prova de remoção. Reapresentar Implement com resultados reais. Não avançarTest,
   não preencher confirmação humana e não marcarG-CORE/V-025-B por preparação.

O manual humano antes de aprovarTest,revisão finalDenji,integração e conferência
A+B paraTASK-025 permanecem pendentes. Sem staging,commits,push ou fecho.
