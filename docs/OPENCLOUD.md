# OpenCloud no Aurora Server

O OpenCloud 9.1.1 usa o provedor de identidade interno e é acessível via Tailscale, na porta HTTPS 9200. `compose.opencloud.yaml` fixa a imagem por digest e liga a porta HTTP interna ao loopback. O Tailscale Serve termina o TLS. Para validar as sessões OIDC, o contêiner resolve `AURORA_PRIVATE_HOST` para `AURORA_OPENCLOUD_BRIDGE_IPV4`, o gateway da rede Docker dedicada. O socket `aurora-opencloud-oidc.socket` escuta nessa interface e encaminha o TLS para a rota Tailscale. Se a rede Docker for recriada, confira o gateway e a interface do socket antes de reiniciar o OpenCloud.

Use a conta do OpenCloud para entrar no navegador ou no cliente de sincronização. A pasta **Backups / Impressora 3D** contém o conteúdo migrado do compartilhamento Samba `Prints`. A pasta **Arquivo / Manyfold** reserva o destino dos modelos. O inventário da biblioteca original estava vazio durante a migração.

A importação foi feita pelo WebDAV com um token temporário da conta de destino. `scripts/migrate_opencloud.py` compara tamanho e SHA-256 da origem e relê cada arquivo pelo WebDAV para comprovar a cópia. Os manifestos ficam fora do Git. Os backups gerais do Aurora ficam no armazenamento protegido.

O serviço é iniciado como projeto independente pelo modo `--package --bootstrap-overlay` do implantador. Esse modo valida o manifesto e a configuração, exige backup restaurável da instalação atual e aguarda o healthcheck antes de confirmar a etapa. O número da versão geral é atualizado no fechamento da release.

Para o backup do OpenCloud, preserve juntos `data/opencloud/config` e `data/opencloud/data`, incluindo permissões e atributos estendidos. Fale com o serviço pelo WebDAV para importação e conferência. [Migração via WebDAV](https://docs.opencloud.eu/docs/admin/maintenance/migrate/) · [Backup e restauração do OpenCloud](https://docs.opencloud.eu/docs/admin/maintenance/backup/).
