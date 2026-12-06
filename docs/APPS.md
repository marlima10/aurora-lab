# Aplicativos adicionais — AuroraLAB

Mealie e Actual Budget são módulos opcionais com overlays separados. O Manyfold foi retirado na 6.0. O armazenamento de arquivos agora usa o [OpenCloud](OPENCLOUD.md).

## Instalação em servidor existente

1. Faça e valide um backup externo do ambiente existente. Preserve .env, secrets/, data/, backups/ e deploy-state/.
2. Execute como root `python3 docker/server/apps/prepare_apps.py`. O script valida `OPENGYM_ORIGIN`, acrescenta os overlays do Mealie e Actual ao `COMPOSE_FILE` e gera segredos apenas se ausentes.
3. Valide `docker compose config --quiet` e baixe as imagens fixadas com `docker compose pull mealie actual`.
4. Inicie os serviços com `docker compose up -d --wait mealie actual`. As portas ficam no loopback do Debian.
5. Antes de publicar, execute `python3 docker/server/apps/bootstrap_apps.py`: inicializa somente a instalação nova preparada e grava o marcador privado de conclusão. Não imprime senhas. Senhas geradas ficam em secrets/apps23-initial.json; nunca copie para o Git ou para um chamado público.
6. Execute `python3 docker/server/apps/publish_apps.py` para publicar as portas 9925 e 5006 no Tailscale Serve existente.
7. Recrie somente monitor e backup para incorporar os volumes/flags dos overlays; recarregue Nginx após validar a configuração. Confirme atalhos, HTTPS e autenticação.
8. Confira um backup novo e sua restauração isolada com os dois bancos. Copie o backup para outro equipamento e compare SHA-256.

Os aplicativos ficam no mesmo hostname HTTPS privado dos demais serviços. Use os atalhos `/mealie` e `/actual` do portal.

## Dados e contas

O Mealie usa `data/mealie` e o Actual usa `data/actual`. Os bancos ficam separados no SSD. As contas iniciais constam nas [notas da versão 23](releases/RELEASE-23.md).

O titular cria o orçamento no Actual e escolhe a moeda e o conteúdo. Receitas e extratos podem ser importados pelas interfaces dos aplicativos.

## Atualização e retorno

Siga ATUALIZACAO.md, selecione versões estáveis oficiais e atualize tag e digest em conjunto. Faça backup antes de migrations. Voltar a imagem não desfaz alterações do banco.

Para desativar os dois aplicativos, pare `mealie` e `actual`, preserve seus dados e retire seus overlays e encaminhamentos Serve.
