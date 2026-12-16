# Atualização, implantação e publicação

Este guia parte da raiz do clone. Ele atualiza uma instalação preservando seus dados. Para zerar os serviços e dados deliberadamente, use [REINSTALACAO.md](REINSTALACAO.md). A versão em código é a de `VERSION`; uma release publicada não instala nada no servidor automaticamente.

## 1. Registrar o estado

```sh
pwd
git status --short --branch
git log -1 --oneline
cat VERSION
sudo docker compose ps -a
sudo docker compose images
```

No servidor, esses comandos Compose pressupõem COMPOSE_FILE correto no `.env`, incluindo todos os overlays ativos e o override VPN host quando usado. Confira [AURORASERVER.md](AURORASERVER.md). Registre versões, imagens, IP, identidade VPN, caminhos dos dados e origem HTTPS openGym antes da mudança. Não compartilhe `.env` nem tokens nos relatórios.

Os caminhos desta instalação podem ser `E:\aurora-lab` no Windows e `~/srv/docker/aurora-lab` no Debian. São exemplos: verifique o diretório real em vez de copiar o caminho de outra implantação. Se o servidor recebeu arquivos por cópia e não tem `.git`, não execute comandos Git nele até confirmar a origem.

## 2. Backup antes de atualizar

Se o serviço backup já está operacional:

```sh
sudo docker compose restart backup
sudo docker compose logs --tail=100 backup
sudo cat data/backup-status/fitness-backup.json
```

Espere uma execução nova com `status: ok` e `verified: true`. O backup inclui os caminhos montados no Compose. O perfil do servidor grava no manifesto que o Fitness legado foi desativado. A restauração de arquivos antigos continua verificando o banco legado.

No diretório `backups/`, verifique o arquivo real e seu sidecar:

```sh
cd backups
sudo sha256sum -c NOME-REAL-DO-BACKUP.tar.gz.sha256
cd ..
```

Copie o arquivo e o SHA-256 para outro disco/máquina e valide a cópia. Os backups locais contêm credenciais e permanecem em diretório privado. Quando a cópia externa estiver configurada, confira o estado no card Backup e os [procedimentos de retenção e recuperação](AURORASERVER.md#cópia-externa-criptografada-via-tailscale). `deploy-state`, Tailscale instalado no Debian e novos aplicativos em `/DATA/AppData` exigem planejamento adicional; não aparecem automaticamente no escopo do backup. Se nenhum backup está funcionando, faça cópia consistente dos dados antes de alterar os serviços.

## 3. Preservar configurações e atualizar Git

Não substitua `.env`, `secrets/`, `data/`, `backups/` ou `deploy-state/` por exemplos. Preserve as configurações nativas CasaOS/Cockpit e o estado VPN. O Fitness portátil e o openGym usam armazenamentos independentes. Preserve o arquivo do banco legado do servidor.

Com o clone limpo, na branch que pretende atualizar:

```sh
git fetch origin
git pull --ff-only
git log -1 --oneline
```

Se houver alterações locais ou divergência, resolva-as antes de prosseguir; não use `reset --hard` ou `clean` como atualização. Para produção, escolha um commit/release da `main` conforme o processo de revisão. Para desenvolver na branch `rafael`:

```sh
git switch rafael
git fetch origin
git merge origin/main
```

Revise conflitos e o diff. `rafael` continua sendo outra branch de desenvolvimento, não um requisito universal. Não altere automaticamente a branch do servidor sem saber qual commit será implantado.

## 4. Preparar e validar

Consulte os [padrões de desenvolvimento](../skills/aurora-development/SKILL.md) e [visuais](../skills/aurora-visual/SKILL.md). Preserve contratos e dados; alterações de arquitetura devem atualizar [ESTRUTURA.md](ESTRUTURA.md).

```sh
sudo docker compose config --quiet
python3 -m unittest discover -s docker/server/garmin -p 'test_*.py' -v
```

Execute os testes pertinentes à mudança, não necessariamente todos os comandos em toda atualização. Testes Garmin usam dados sintéticos/API simulada. Login Garmin real e impressão física exigem validação separada do titular/operador.

## 5. Aplicar somente os serviços afetados

Faça build/recriação dos serviços alterados quando necessário. `restart` não incorpora mudanças de ambiente/volumes; recrie o serviço para isso. Avalie dependências antes de usar `--no-deps`. Não execute o instalador de CasaOS como rotina de atualização: ele recusa instalação existente. Scripts com operações no host precisam de revisão própria antes da reexecução.

Mantenha a mesma seleção de arquivos Compose para não criar órfãos nem reintroduzir o Tailscale concorrente. Não remova volumes ou dados como etapa de atualização. Não interrompa impressão, SSH/VPN ou backup sem planejar o efeito.

## 6. Conferir e registrar

Verifique status/logs, portal, redirects `/opengym` e `/garmin`, acesso HTTPS e autenticação de cada módulo. Confirme que os registros antigos permanecem acessíveis no armazenamento correto. Confira backup, Samba, monitoramento e os dispositivos presentes. Atualize cache PWA quando arquivos públicos versionados mudarem.

Registre data, commit anterior/novo, serviços/imagens, backup e cópia externa, testes executados, limitações e eventual retorno. Não registre como validado algo apenas descrito por uma implantação anterior.

## 7. Retorno e restauração

Preserve código e imagens anteriores antes da atualização. Voltar a imagem não desfaz migrations nem gravações; avalie compatibilidade dos dados. Preserve a imagem e os arquivos anteriores de cada serviço afetado para retorno.

Para restaurar, pare os escritores afetados, preserve o estado atual e extraia o backup para uma área temporária privada. Recoloque arquivos comuns e snapshots `sqlite-snapshots/` nos caminhos esperados por cada volume. Não sobreponha banco ativo nem misture WAL/SHM antigos com snapshots. Confira integridade, permissões e credenciais antes de reiniciar. Para openGym/Garmin, restaure de forma coerente perfil e registro de importações, preservando domínio e segredo de sessão.

## 8. Implantação seletiva

Em um checkout Git limpo no Linux, com a configuração Compose do ambiente e a versão de destino em `VERSION`, execute primeiro a simulação. Por exemplo, para o serviço `auth` na 5.5.0:

```sh
sh scripts/deploy.sh --dry-run auth 5.5.0
sh scripts/deploy.sh auth 5.5.0
```

O serviço `backup` precisa estar ativo. O script reinicia esse serviço e aguarda a nova restauração isolada e a conferência SHA-256. Cada serviço selecionado precisa ter build, tag explícita no Compose e healthcheck em um contêiner saudável. O script usa o healthcheck do próprio contêiner, guarda as imagens anteriores com tags de retorno e recria apenas os serviços selecionados. Copie o resumo para o HANDOFF. A versão informada deve coincidir com o checkout.

Para uma instalação montada por cópia de arquivos, como `/srv/auroralab`, prepare antes um checkout da release com o Compose e os caminhos de dados correspondentes. O script exige o checkout para verificar alterações locais.

## 9. Commit, push, PR e release

Na branch de desenvolvimento escolhida:

```sh
git status --short
git diff
git diff --check
git add CAMINHOS-REVISADOS
git diff --cached
git diff --cached --check
git commit -m 'Descreva a alteração'
git push -u origin rafael
```

Substitua os caminhos/mensagem e o nome da branch quando diferente. Revise também arquivos novos e remoções; nunca adicione bancos/credenciais. Abra ou atualize o PR da branch de trabalho para `main`, com alteração, validação e implantação descritas.

Crie a release oficial após o merge e a revisão aplicável ao projeto. Confira a última versão do repositório oficial, `VERSION`, [CHANGELOG.md](CHANGELOG.md) e o commit de destino. A partir da 5.4.0, use a [convenção de versões](VERSOES.md). Por exemplo, crie a tag com `git tag -a aurora-5.4.0 -m "Aurora LAB 5.4"` sobre o commit de destino e use o título **Aurora LAB 5.4** no GitHub. Mudança documental em andamento fica em **Não publicado**, sem inventar uma release já lançada.

Não reutilize tags nem substitua releases publicadas para representar conteúdo novo. A release precisa registrar testes realmente realizados e limitações; depois, a implantação no servidor segue este guia.


## Verificação de restauração (22.0.0)

O backup executa restore_check.py após gerar e verificar o arquivo. O resultado independente aparece em data/backup-status/restore-check.json e no portal. O teste extrai em diretório privado descartável, confere bytes/SQLite/JSON e nunca restaura sobre data/. Limite descompactado de 20 GiB, sem links ou caminhos inseguros. Garanta espaço para a cópia temporária.

Para um ensaio manual, use uma imagem Python de confiança já instalada com `--network none`, monte somente o arquivo de backup e o verificador em leitura e forneça o SHA-256 do comprovante. Não monte volumes de produção como destino, dispositivos USB ou Docker socket. O resultado não substitui o ensaio completo de todos os aplicativos e hardware; preserve o domínio de passkeys em uma recuperação definitiva. Consulte [as notas da release 22](releases/RELEASE-22.md) e o relatório privado da implantação para o ensaio adicional da API.

### Instalação por cópia de arquivos

No Aurora Server, a implantação seletiva pode receber um diretório de release com VERSION, os arquivos a substituir e um SHA256SUMS no formato de sha256sum. Preserve os caminhos relativos à raiz e inclua no manifesto apenas arquivos já existentes em docker/, site/ ou Compose e o VERSION. Entregue o SHA-256 do manifesto ao operador por uma fonte confiável junto com a release.

```sh
cd /srv/auroralab
sudo sh scripts/deploy.sh --dry-run --package /caminho/do/pacote --manifest-sha256 "$SHA256_DO_MANIFESTO" mealie actual 5.8.0
sudo sh scripts/deploy.sh --package /caminho/do/pacote --manifest-sha256 "$SHA256_DO_MANIFESTO" mealie actual 5.8.0
```

Use o número da release do pacote no lugar de 5.8.0. A simulação confere o manifesto, os arquivos de destino e o estado dos serviços atuais. A execução valida o Compose do pacote, verifica um backup novo com restauração isolada e tira uma cópia dos diretórios de dados com os serviços parados. Só depois dos healthchecks o VERSION é gravado. Em caso de falha, o script restaura configurações, imagens e dados pré-migração.

O modo por pacote atende serviços com build e healthcheck. Volumes graváveis devem ser diretórios próprios em data/. Mudanças de topologia ou de caminhos de dados exigem um procedimento de migração próprio. Os dados de retorno ficam no diretório privado informado durante a execução.

### Testes do deploy e conferência em produção

Os testes de implantação exigem Python 3.11 ou superior. A CI usa Python 3.12. Em Linux, rode `python -m unittest discover -s scripts -p test_deploy.py` na raiz do repositório.

O operador executa os comandos administrativos ou autoriza explicitamente seu uso pela sessão SSH. Quando a sessão está sem sudo, os agentes verificam apenas o que está acessível sem privilégios. Nesse caso, o operador confere o estado, os healthchecks e as imagens no Aurora Server após a implantação:

```sh
cd /srv/auroralab
cat VERSION
sudo docker compose ps
sudo docker compose images
```

## Operação do Aurora Server após o reforço de acesso

As alterações administrativas do Debian exigem a senha de `sudo`. O acionamento de uma implantação aprovada usa `sudo -n /usr/bin/systemctl start aurora-approved-deploy.service`. O administrador prepara antes o pacote em `/var/lib/aurora-deploy/approved/package` e grava `deploy.env` no mesmo diretório pai, com `AURORA_MANIFEST_SHA256`, `AURORA_SERVICES` e `AURORA_VERSION`. O diretório de aprovação é privado de root. Sem o arquivo de aprovação a unidade é ignorada. O `deploy.sh` continua verificando o manifesto, a cópia e a restauração antes de recriar serviços. Revogue a aprovação removendo o arquivo `deploy.env` após a implantação.

O backup principal cobre os dados e a configuração do Home Assistant e a cópia por snapshot do OpenCloud. O `restore_check.py` valida ambos na restauração isolada. Confira o relatório da nova cópia antes de aprovar uma implantação.

O OpenCloud e o Home Assistant têm projetos Compose independentes. O script `scripts/server-status.sh` reúne o status dos três projetos. Para consultar diretamente a partir de `/srv/auroralab`, use:

```sh
sudo docker compose ps
sudo docker compose -p auroralab-opencloud -f compose.opencloud.yaml ps
sudo docker compose -p auroralab-homeassistant -f compose.homeassistant.yaml ps
```

Para um serviço com build no projeto principal, use o fluxo normal de pacote. Para OpenCloud ou Home Assistant, selecione somente `opencloud` ou `homeassistant`. O instalador identifica o projeto pelo serviço e mantém a topologia existente. O pacote contém apenas `VERSION`, o arquivo Compose desse projeto e `SHA256SUMS`. O Compose pode alterar apenas a referência da imagem, fixada por digest.

```sh
sudo sh scripts/deploy.sh --dry-run --package "$PACOTE" --manifest-sha256 "$SHA256" opencloud "$VERSAO"
sudo sh scripts/deploy.sh --dry-run --package "$PACOTE" --manifest-sha256 "$SHA256" homeassistant "$VERSAO"
```

Use um pacote por projeto e rode primeiro a simulação correspondente. Na execução, o instalador verifica o backup principal e a restauração isolada, baixa a imagem fixada, para o serviço para copiar os dados e só grava `VERSION` depois de confirmar o healthcheck e o ID da imagem em execução. Se houver falha, ele restaura a configuração e os dados antes de recriar o serviço.

O firewall é administrado por `aurora-firewall.service` e usa `/etc/aurora-firewall.nft`. Na rede local, o portal responde na porta 80 e o SSH na 22. O Portainer usa HTTPS pela porta 9443 do Tailscale. Antes de alterar as regras, mantenha uma sessão de recuperação e confirme a mudança em uma segunda conexão. Para reverter as regras do Aurora durante um incidente, execute `sudo systemctl disable --now aurora-firewall.service` no console ou por uma sessão administrativa já aberta.

Para migrar o Monitor legado, o administrador instala primeiro o `scripts/deploy.py` validado da release no mesmo caminho da instalação. O pacote seleciona `monitor` e inclui o novo Compose, o código do Monitor e dos alertas e o arquivo `VERSION`. A implantação verifica uma coleta no contêiner antigo, preserva a imagem de retorno e exige o healthcheck na imagem versionada do pacote.


### Padronizar uma tag sem trocar a imagem

Na migração da 6.1 para a 6.1.1, o pacote de retag contém `VERSION` e um arquivo Compose. Selecione um serviço de cada vez e informe o ID SHA-256 completo da imagem aprovada no inventário.

```sh
sudo sh scripts/deploy.sh --dry-run --package "$PACOTE" --manifest-sha256 "$SHA256" --retag-image-id "$IMAGE_ID" "$SERVICO" 6.1.1
sudo sh scripts/deploy.sh --package "$PACOTE" --manifest-sha256 "$SHA256" --retag-image-id "$IMAGE_ID" "$SERVICO" 6.1.1
```

O instalador valida que a única mudança efetiva no Compose é a tag, verifica a imagem original e exige backup e restauração isolada. Ele guarda o Compose de retorno com SHA-256 em `/var/backups`, aplica a nova tag ao mesmo ID e recria somente o serviço selecionado. A tag anterior fica disponível para retorno. A versão só é gravada depois dos testes de saúde.

### Trilhas dos Insights no OpenCloud

No OpenCloud, compartilhe com uma conta dedicada de leitura o espaço que contém a pasta `Aurora/Insights/Trilhas`. Crie um token de aplicativo para essa conta e copie o URL WebDAV da raiz desse espaço. O token herda as permissões da conta. A integração só faz `PROPFIND` e `GET` na pasta de trilhas. As 12 faixas mensais usam nomes como `Março 2026.mp3`. A faixa anual usa `Ano 2026.mp3` ou `2026.mp3`.

No Aurora Server, prepare os diretórios e grave o segredo pelo terminal. Os dois valores sensíveis de acesso são lidos pelo programa diretamente do terminal. O token não aparece no histórico:

```bash
cd /srv/auroralab
sudo install -d -o 65534 -g 65534 -m 0700 data/insights
sudo install -d -o root -g 65534 -m 0750 secrets/insights
sudo python3 -I -c '
import getpass, json, os
os.umask(0o077)
values = {
    "space_url": input("URL WebDAV da raiz do espaço: ").strip(),
    "username": input("Usuário dedicado do OpenCloud: ").strip(),
    "token": getpass.getpass("Token de aplicativo: ").strip(),
}
if not all(values.values()):
    raise SystemExit("Preencha os três campos.")
target = "secrets/insights/opencloud_insights_token"
with open(target, "x", encoding="utf-8") as output:
    json.dump(values, output)
os.chown(target, 0, 65534)
os.chmod(target, 0o640)
'
```

O modo de criação exclusiva preserva um segredo que já exista. O Mirror API sincroniza na subida e a cada seis horas. Na tela Insights, **Atualizar trilhas** solicita uma sincronização como administrador. A cópia em `data/insights/trilhas` pode ser reconstruída a partir do OpenCloud. Após a implantação por pacote, valide o som mensal em **Semana** e **Mês atual**, a faixa anual em **Ano** e o botão **Silenciar**.

O Mirror API usa o relay HTTPS na rede dedicada do projeto OpenCloud. Configure `AURORA_OPENCLOUD_BRIDGE_IPV4` com o IPv4 do relay nessa rede. A URL WebDAV continua usando o nome HTTPS para validar o certificado.

## Acesso do MUSE ao openGym

O MUSE usa o openGym pela tailnet na porta HTTPS 8081. O gerador do gateway mantém duas rotas GET exatas para o token do openGym. A página inicial e as demais rotas seguem pelo SSO.

1. No openGym, abra **Configurações → Integrações → Tokens de API**, crie um token **MUSE** com **Treinos → Ver** e deixe as demais categorias desligadas. Escolha a validade e guarde o token no cofre do MUSE.
2. No conector do MUSE, use a origem HTTPS do openGym e envie o token do cofre em `Authorization: Bearer`. Faça GET em `/api/token/me` e `/api/token/data`. O resultado esperado é HTTP 200 nas duas rotas. Registre apenas os códigos e a confirmação de que o histórico está presente.
3. HTTP 401 em JSON indica credencial ausente, inválida, expirada ou revogada. HTTP 302 para `/auth/` indica que o caminho caiu no fluxo de SSO. Falha de DNS ou conexão pede a conferência do acesso à tailnet a partir do ambiente onde o MUSE roda.
4. Para renovar, crie outro token com o mesmo escopo, troque-o no cofre, teste ambas as rotas e revogue o anterior no openGym. Para interromper o acesso, revogue o token e remova-o do cofre.

Ao atualizar o gerador `docker/server/auth/render_gateway.py`, guarde cópia verificada do gerador instalado em `/var/backups`, renderize um candidato separado e valide-o com `nginx -t`. Compare as duas rotas e os limites de método, mantendo a configuração privada fora de logs e do Git. Se a configuração ativa já contiver as regras aprovadas, a atualização do gerador dispensa recarga. Se uma alteração futura exigir recarga e falhar, restaure a cópia verificada do arquivo de configuração, execute `nginx -t` e só então recarregue.
