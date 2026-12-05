# IMP-025 /029-core — WIP local autorizado,sem fecho

[RESUME](../../../../memory-bank/bolts/029-core/RESUME.md),[entrada](entry.json),
[autorização dos candidatos Linux](linux-candidates-authorization.json),
[processos próprios](process-check.json),[allowlist exata](allowlist.txt),
[manifesto SHA-256](manifest.json),[diff antes do staging](worktree.diff),
[numstat fontes/docs](worktree.numstat),[V-ADD](v-add.md).

Base8f88fd2a,ramomain. Apenas WIP deIMP-025;Implement aberto,stages_completed
sóPlan. Test,G-CORE,V-025-B,manual humano,Denji e integração pendentes.
CandidatosLinux autorizados para execução depois da retoma,mas nenhum arquivo
binário descarregado,extraído ou runtimepreparado. Metadados e checksums foram
obtidos antes;essa distinção é preservada. Nenhuma sessão/medição nova.
Nenhum processo doexperimento ativo;DockerDesktop partilhado não foi terminado.

O pacote inclui os oito metadados de acompanhamento,oPlan/walkthrough/RESUME,
ferramentas/fixtures próprias,CSV sócomcabeçalho e evidência relevante029-core.
Exclui target/,arquivos runtime/deb/tar/JAR/vídeos,caches,.git/config/hooks/objetos,
CORE/infraestrutura/topologias/configpreexistentes,Java/POM/testes antigos,demo e
alteraçõesalheias. Os manifestosanteriores foram preservados,sem reescreverhistória.
Apenas o hash deste manifesto éexterno. Verificação staged/postcommit fica em
prova posterior separada,não alarga a allowlist durante ocommit porinferência.
Sem push,upload,fecho ououtroIMP. Ocommit não está noutrocomputador atétransferência
posterior expressamente autorizada.
