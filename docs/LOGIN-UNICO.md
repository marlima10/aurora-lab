# Login único AuroraLAB

## Estado e responsabilidade

Implementação introduzida na release 24 e migrada/validada no AuroraServer na release 25. Em outras instalações, não é ativada ao atualizar o portal. É necessário validar cada integração antes de trocar os acessos ativos. `ready: false` bloqueia o aplicativo; não use `true` como atalho para pular testes.

O usuário entra com nome de usuário e senha no HTTPS principal. A sessão autoriza os aplicativos permitidos no mesmo hostname e dura até 12 horas. O administrador tem o atalho Gestão de usuários.

Os administradores cadastram usuários, definem senhas e revogam acessos. A conta inicial `aurora` gerencia as demais contas administrativas e a permissão do Cockpit. O banco guarda hashes scrypt com salt individual. A troca de senha invalida as sessões da conta. Sair encerra a sessão central do navegador atual.

## Perfis Individual e Tablet

No arquivo privado `secrets/sso/apps.json`, `_administrators` lista os nomes de usuário dos administradores adicionais. Dentro de `_family`, `members` associa os nomes de usuário aos nomes que aparecem no painel, `tablets` lista as contas que só acessam `/auth/familia`, e `mealAccounts` lista os membros cujos vínculos ativos com o Mealie podem fornecer refeições. Quando duas contas do Mealie consultam o mesmo cardápio, o painel exibe cada refeição uma vez. As configurações antigas `tablet` e `mealAccount` também são aceitas.

No Perfil individual, cada pessoa escolhe quais compromissos e treinos compartilha. No painel Família, o seletor **Pessoa** mostra os treinos compartilhados de uma pessoa ou o somatório de todos para **Hoje** ou **Semana**. O cardápio da casa continua visível ao filtrar por pessoa.

## Preparação sem ativação

1. Faça backup verificado, registre a configuração Compose/Tailscale e mantenha o SSH por chave funcionando. Não remova volumes nem substitua `.env`, `secrets/` ou `data/`.
2. Requer Compose com suporte a `!reset`/`!override` (2.24.4 ou posterior), HTTPS privado existente e as contas nativas dos aplicativos.
3. Crie como root um inventário privado fora do Git, com `apps` e `admin_grants`. O inventário contém os cinco aplicativos: `manyfold`, `mealie`, `actual`, `opengym`, `cockpit`.
4. Para cada aplicativo, `identities` é um objeto de identificadores existentes; `labels` contém nomes legíveis. Manyfold/Mealie usam e-mail existente; openGym usa IDs internos; Actual usa um identificador de acesso à instância compartilhada. Cockpit usa a conta Debian existente, sem mapear `root`.
5. Em `identities`, os valores podem repetir o identificador. `admin_grants` escolhe uma identidade existente em cada aplicativo. Conferir essas escolhas significa autorizar acesso àqueles dados.

Exemplo estrutural parcial (o inventário real deve incluir os cinco aplicativos):

```json
{
  "apps": {
    "opengym": {"identities": {"ID_EXISTENTE": "ID_EXISTENTE"}, "labels": {"ID_EXISTENTE": "Meu perfil"}},
    "mealie": {"identities": {"CONTA_INTERNA": "CONTA_INTERNA"}}
  },
  "admin_grants": {"opengym": "ID_EXISTENTE", "mealie": "CONTA_INTERNA"}
}
```

Execute na raiz real da instalação:

```sh
sudo python3 docker/server/auth/prepare.py --root "$PWD" --mappings /CAMINHO/PRIVADO/inventario.json
```

Em uma instalação nova, informe a senha inicial no terminal interativo quando solicitado. Para migrar uma instalação existente, use o novo server.py com --set-admin-password no banco da instalação antes de trocar o serviço ativo. Faça isso com a conta que executa auth e com um backup verificado. Depois, defina senhas das demais contas no painel.

A senha atual do Actual deve corresponder à credencial privada usada na preparação. Se ela foi alterada desde a instalação, revise a origem privada antes de preparar; não redefina a senha nem o orçamento para fazer o teste passar.

## Migração controlada

Construa as imagens e valide o Compose com **todos os overlays já usados**, acrescentando `compose.auth.yaml` por último. Não substitua a seleção existente por um exemplo incompleto. Preserve o override do Tailscale.

Antes de ativar:

- Confirme que a rede `172.31.248.0/29` e o grupo/GID `aurora-sso:64024` não colidem com recursos existentes.
- Manyfold: conferir o usuário e seus papéis com o middleware ativo em uma cópia isolada.
- Mealie: conferir usuário existente e acesso sem formulário de senha; cadastro automático deve continuar desativado.
- Actual: testar cabeçalho nativo no orçamento de ensaio. A imagem adaptada 25 corrige a descoberta de `header` nas duas rotas de métodos da revisão 26.10.0, sem alterar o banco; a verificação de hash recusa fontes diferentes. Confira também no navegador que não aparece um segundo formulário. Autorizar o aplicativo concede acesso à instância compartilhada.
- openGym/Garmin: confirmar o perfil e treinos existentes e uma chamada de sincronização sem criar perfil novo ou duplicar exercícios. Não teste importação escrevendo em banco pessoal sem backup.
- HomeBoard: testar `viewer` e `editor`, incluindo recusa de escrita para o primeiro.
- Cockpit: preparar o grupo e diretório `/run/auroralab-cockpit`; instalar as unidades revisadas de `secrets/sso/host/` e a configuração de `secrets/sso/cockpit/`. A unidade usa a conta local existente e `PAMName=cockpit`, com socket Unix 0660 e diretório 0750. Copie `secrets/sso/cockpit/cockpit.conf` para `/etc/auroralab-cockpit-sso/cockpit/cockpit.conf`: o subdiretório `cockpit/` é necessário dentro de `XDG_CONFIG_DIRS`. Esse arquivo não contém senha e precisa ser legível pela conta local, mantendo propriedade root. Executar tmpfiles antes de iniciar o socket. Não publicar esse socket por TCP, não desabilitar PAM, não usar root ou NOPASSWD. O gateway usa o mesmo GID 64024. O tmpfs do Nginx deve ser montado em `/run`, pois `/var/run` é um link para esse diretório na imagem; montar no link oculta o socket privado filho. Após validar o novo acesso, desative o socket/proxy TCP legado para impedir um caminho alternativo.

### Home Assistant

O HA em rede host deve deixar de escutar publicamente em 8123: configurar porta nativa **18123**, vinculada somente ao loopback e a **172.31.248.1**. Essa interface só existe após criar a rede dedicada. O intermediário `ha-sso`, **172.31.248.2**, é o único proxy confiável. Preservar todos os demais campos da configuração e validar a sintaxe com a imagem HA instalada antes de reiniciar.

Nas versões recentes do HA, como 2026.10, a configuração HTTP já migrada é mantida em `.storage/http`; um novo bloco `http:` no YAML pode ser ignorado. Faça backup, confira o esquema HTTP da versão instalada e ajuste os campos estáveis de porta, interfaces, `use_x_forwarded_for` e `trusted_proxies`, sem sobrescrever os demais campos. Não trate esse armazenamento como um contrato genérico entre versões. Nesta instalação foram usados `server_port: 18123`, `server_host: [127.0.0.1, 172.31.248.1]` e `trusted_proxies: [172.31.248.2]`. Valide as interfaces realmente abertas após reiniciar.

O provedor de autenticação continua no YAML, mesclado aos campos existentes sem duplicar chaves:

```yaml
homeassistant:
  auth_providers:
    - type: trusted_networks
      trusted_networks: [198.18.0.0/24]
      trusted_users:
        198.18.0.10: [UUID_EXISTENTE]
      allow_bypass_login: true
    - type: homeassistant
```

Confirme que não existe outra instância HA ocupando 8123. Na migração do AuroraServer, uma instância antiga em `/DATA/AppData` foi copiada e desativada, sem apagar seus dados.

O endereço do proxy não faz parte das redes de autenticação: ele encaminha o alias do usuário validado. Não confiar na LAN inteira. O intermediário verifica o proprietário do token em HTTP e WebSocket, usando um canal separado para a consulta interna de identidade, preservando os IDs crescentes do canal do navegador. A negociação de compressão WebSocket é independente e os formulários de renovação/revogação do navegador são preservados. Ele recusa tokens de outro usuário. Um navegador com sessão antiga de outro usuário pode precisar sair dessa sessão nativa uma vez durante a migração.

### Troca do gateway

Somente depois de validar cada integração, registre `ready: true` no arquivo privado daquele aplicativo. Recrie o auth para carregar o inventário atualizado. Não libere uma aplicação ainda não ensaiada.

O HTTPS principal passa a encaminhar ao gateway em `127.0.0.1:18080`. As portas HTTPS dos aplicativos encaminham às respectivas portas de loopback do novo gateway. Cockpit deve encaminhar **HTTP** ao gateway em `127.0.0.1:9090`, pois a terminação TLS fica no Tailscale; o proxy TLS antigo não pode manter a mesma publicação de porta.

Atualize somente os destinos necessários do Tailscale Serve. Não use reset global, não ative Funnel e não exponha o serviço `auth:7777`. HTTP nas portas 80/8088 só redireciona ao HTTPS fixo. Verifique de outro aparelho que nenhuma porta nativa/monitor permite contornar o gateway, incluindo HA 18123 e Cockpit nativo anterior. Preserve acesso local/SSH de recuperação.

## Validação de aceitação e retorno

Teste um navegador sem sessão, administrador e usuário comum; todos os oito aplicativos; recusa por falta de permissão; perfil correto; rotação, revogação e saída; energia sem chave adicional; backup e restauração isolada com `auth.sqlite3`.

No retorno, restaure a seleção Compose, portas nativas, configuração HA e destinos Serve registrados antes da migração. Desative apenas as novas unidades do socket SSO do Cockpit. Preserve o banco central e os segredos para investigar; nunca apague dados ou faça `down -v`. Os mecanismos nativos originais continuam disponíveis após restaurar a configuração anterior.

As fontes oficiais de referência são [Actual](https://actualbudget.org/docs/advanced/http-header-auth/), [HA](https://www.home-assistant.io/docs/authentication/providers/), [Cockpit](https://cockpit-project.org/guide/latest/cockpit-ws.8.html). Os adaptadores AuroraLAB são mantidos por este projeto e exigem nova revisão ao trocar as imagens fixadas.

No modo SSO, as páginas, scripts e API do Fitness legado ficam reservados ao administrador, pois usam registros compartilhados. O contrato dos dados permanece preservado.

## Monitoramento e migração 25


O cache PWA 25 verifica a sessão antes da instalação: usuários comuns não tentam guardar os arquivos Fitness reservados ao administrador. Redirecionamentos de login não são gravados como HTML ou JavaScript offline. `/auth/` continua fora do cache. A instalação portátil sem SSO continua compatível.

A [release 25](releases/RELEASE-25.md) registra a aceitação real e os limites da migração, sem publicar dados ou credenciais.

## Histórico — Gestão de usuários na release 27

Depois de cadastrar ou renovar, uma janela abre com a chave completa, e-mail destinatário, campo selecionável e botão Copiar chave. Fechar limpa o campo; a lista oferece Ver chave gerada enquanto essa página continua aberta. Recarregar, sair ou navegar limpa a memória da página. Chaves antigas não podem ser recuperadas do hash; use Gerar nova chave para substituí-las. O botão de renovação na lista mantém as permissões atuais e encerra a chave/sessões antigas. A confirmação na própria página permite cancelar antes de qualquer alteração.

Excluir usuário retira o cadastro da lista e encerra seu acesso central, sem apagar perfis ou dados dos aplicativos. A exclusão é lógica e auditada; cadastrar novamente o mesmo e-mail emite outra chave e recupera o cadastro. O administrador inicial é protegido. Rotas de cadastro, exclusão e geração são administrativas e exigem CSRF/origem correta. Não é possível consultar chaves históricas em texto puro.

## Listagem administrativa — release 28

Ao entrar como `aurora@server.local`, a lista aparece no topo, com a quantidade de cadastros e Atualizar lista. O administrador inicial também aparece, identificado e protegido. Para cadastrar, expanda Cadastrar usuário ou alterar permissões, preencha e-mail/permissões e confirme a geração. Um e-mail só entra na lista após o servidor confirmar o cadastro. Se o carregamento falhar, a mensagem informa a falha e permite tentar novamente; dados anteriores não são apagados da tela. Usuários comuns continuam sem acesso à listagem ou ao gerador.

## Cadastro sem bloqueio silencioso — release 29

Cockpit é reservado ao administrador principal pela política existente. Para outro e-mail, o formulário deixa essa opção desabilitada, desmarca uma seleção antiga e explica a restrição. Os outros aplicativos continuam disponíveis conforme o inventário. O servidor mantém a validação mesmo se alguém alterar a página manualmente.

Após confirmar, o formulário informa que está salvando e, no sucesso, abre a chave de 151 caracteres e atualiza a listagem. Se houver falha de permissão, sessão ou resposta, a mensagem aparece junto ao botão de cadastro. Uma espera acima de 20 segundos é interrompida com orientação para consultar a lista antes de repetir, pois o servidor pode ter concluído uma operação cuja resposta não chegou. Não há repetição automática nem armazenamento adicional de chaves.

O ensaio completo pode ser executado com `python docker/server/auth/checks/ui_fixture.py`. Use somente o endereço local informado; o administrador fictício usa a letra F repetida 151 vezes. Não reutilize essa credencial fora do ensaio. O servidor de teste usa dados temporários, identidades fictícias e não se conecta ao AuroraServer.

A migração 3 (39.0.0) elimina os grants do OctoPrint, preservando usuários, chaves, sessões e demais permissões. A configuração privada e o gateway deixam de oferecer o aplicativo.
