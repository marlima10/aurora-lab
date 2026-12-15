# AuroraLAB 5.6.0

[![CI](https://github.com/marlima10/aurora-lab/actions/workflows/ci.yml/badge.svg?branch=rafael)](https://github.com/marlima10/aurora-lab/actions/workflows/ci.yml)

Portal de Home Lab com impressora 3D, monitoramento, backups e acesso a serviços independentes. O módulo de treinos atual é o **openGym**, com passkeys e importação opcional de atividades Garmin.

Este README acompanha a versão registrada em [`VERSION`](VERSION). Os guias operacionais ficam em [`docs/`](docs/); os padrões de trabalho, em [`skills/`](skills/).

## Aurora LAB em imagens

As capturas abaixo usam dados de demonstração. Veja também a [apresentação geral do Aurora LAB em PDF](docs/apresentacao/aurora-lab.pdf).

![Calendário semanal do MagicMirror com compromissos, lembretes, treinos e refeições em cores distintas](docs/images/magicmirror-agenda.png)

**MagicMirror** — A agenda da casa reúne rotina, treino e refeições.

| openGym | Monitor | Energia |
| --- | --- | --- |
| [![Tela Início em duas colunas com o painel Tempo e calorias](docs/images/opengym-inicio.png)](docs/images/opengym-inicio.png) | [![Resumo de serviços online, CPU, memória, disco e verificação de backup](docs/images/monitor-saude.png)](docs/images/monitor-saude.png) | [![Histórico de potência da bateria e do processador com simulação de custo mensal](docs/images/energia-historico.png)](docs/images/energia-historico.png) |
| Treinos e métricas em um painel. | Saúde dos serviços e dos backups. | Leituras do notebook e estimativa pela tarifa. |

## Aplicativos

- [MagicMirror](docs/MAGICMIRROR.md) reúne agenda, lembretes, treinos, refeições, fotos e clima.
- [openGym](docs/OPENGYM.md) reúne treinos, métricas e importação opcional do Garmin.
- [Insights](docs/INSIGHTS.md) reúne Semana, Mês atual e Ano no Mirror, com agregados Garmin, peso do openGym, exportação de slides e trilhas do OpenCloud.
- O [login único](docs/LOGIN-UNICO.md) dá acesso aos aplicativos vinculados à conta.

## Escolha o ambiente

| Ambiente | Configuração | Conteúdo |
| --- | --- | --- |
| Portátil | `compose.yaml` | Portal estático servido pelo Nginx |
| Servidor Linux | `compose.server.yaml` | Portal, monitoramento e backup. Tailscale e proxy Cockpit dependem de preparação |
| Módulos adicionais | Arquivos `compose.*.yaml` | openGym/Garmin, energia e dispositivo da impressora |

Os dois ambientes usam a porta 8088. Escolha um por instalação. O servidor completo usa recursos do Linux amd64 e scripts destinados ao Debian; o portátil pode rodar no Docker Desktop com contêineres Linux.

## Execução portátil

Com Git e Docker/Compose disponíveis:

```sh
git clone https://github.com/marlima10/aurora-lab.git
cd aurora-lab
docker compose -f compose.yaml up -d
docker compose -f compose.yaml ps
```

Abra [o portal](http://localhost:8088/). O portátil exibe o portal estático. O openGym, o Monitor e as APIs de produção dependem do Aurora Server.

Para o servidor Debian, siga a [instalação completa](docs/AURORASERVER.md), inclusive a escolha entre Tailscale no host e no contêiner. Não use o comando do portátil para atualizar uma instalação completa.

Novidades desta versão: [release 29](docs/releases/RELEASE-29.md); a migração e o novo ícone estão detalhados na [release 25](docs/releases/RELEASE-25.md).

## Serviços e recursos

- Mealie (receitas e refeições) e Actual Budget (finanças) em módulos Docker separados. [Guia dos aplicativos](docs/APPS.md)

- Portal responsivo, temas, atalhos e cache PWA.
- Métricas do host, rede, armazenamento e status de backup.
- OpenCloud para arquivos, incluindo o acervo de impressão migrado do Samba. [Guia do OpenCloud](docs/OPENCLOUD.md)
- Home Assistant, HomeBoard e CasaOS removidos da instalação atual.
- Cockpit com sessão local Debian pelo gateway SSO privado, preservando sudo/polkit e SSH somente por chave.
- openGym e seus conectores em serviços separados.
- Garmin → openGym com prévia, seleção, consulta automática dos cinco últimos treinos e resumo no Início.
- Metas semanais por perfil, alertas no portal e teste isolado de restauração após o backup diário.
- Histórico diário de CPU/bateria por até 90 dias e resumo mensal de energia.
- Módulo opcional de energia; disponibilidade depende dos sensores e dispositivos do host.

Cada módulo exige sua preparação. Portainer é apenas um destino de alguns atalhos CasaOS; não é instalado pelos arquivos Compose deste repositório.

## Arquitetura e dados

```text
aurora-lab/
├── site/          # HTML, CSS, JavaScript, ícones e PWA
├── docker/        # Imagens, proxies e preparação dos serviços
├── docs/          # Instalação, operação, arquitetura e histórico
├── skills/        # Padrões visuais e de desenvolvimento
├── data/          # Dados locais; fora do Git
├── secrets/       # Credenciais locais; fora do Git
├── backups/       # Cópias locais; fora do Git
├── deploy-state/  # Registros e materiais locais de implantação; fora do Git
├── compose.yaml
├── compose.server.yaml
├── VERSION
└── README.md
```

Dados e segredos não acompanham o clone. openGym usa arquivos próprios em `data/opengym/`. Preserve esses caminhos e os domínios usados pelas passkeys ao mover uma instalação.

## Operação e testes

No portátil, mantenha `-f compose.yaml` nos comandos. No servidor, registre a combinação de arquivos em `COMPOSE_FILE`, conforme o [guia do servidor](docs/AURORASERVER.md), e use essa mesma combinação em todas as operações.

```sh
docker compose -f compose.yaml logs --tail=100
docker compose -f compose.yaml stop
docker compose -f compose.yaml start
```


```sh
python3 -m unittest discover -s docker/server/garmin -p 'test_*.py' -v
```

Antes de atualizar serviços com dados, siga o procedimento de [backup e atualização](docs/ATUALIZACAO.md). A publicação de uma release não atualiza automaticamente o servidor.

## Acesso

Na LAN, use o IP local do servidor e a porta correspondente. IPs `100.x` e domínios privados Tailscale exigem o cliente conectado à tailnet e permissão para o serviço. A publicação de HTTPS privado via Serve é uma configuração separada.

Na instalação atual, portal e aplicativos usam o login central do AuroraLAB e HTTPS privado. As configurações portáteis sem autenticação não devem ser expostas na internet. Veja [rede, portas e Tailscale](docs/REDE-E-TAILSCALE.md).

## Documentação

| Guia | Conteúdo |
| --- | --- |
| [AuroraServer](docs/AURORASERVER.md) | Instalação Linux, configuração, serviços e persistência |
| [Reinstalação do zero](docs/REINSTALACAO.md) | Exclusão deliberada dos dados e troca da VPN do host pelo contêiner |
| [Atualização](docs/ATUALIZACAO.md) | Git, backup, implantação, retorno, PR e release |
| [Estrutura](docs/ESTRUTURA.md) | Arquitetura, API, módulos e caminhos |
| [Rede e Tailscale](docs/REDE-E-TAILSCALE.md) | LAN, VPN, portas, firewall e conflito de instâncias |
| [Solução de problemas](docs/SOLUCAO-DE-PROBLEMAS.md) | Erros de Git, Docker, preparação e acesso |
| [CasaOS](docs/CASAOS.md) | Instalação nova, diagnóstico e atalhos |
| [Cockpit](docs/COCKPIT.md) | Preparação do backend Debian e proxy HTTPS |
| [openGym](docs/OPENGYM.md) | Passkeys, preparação, HTTPS e dados |
| [Garmin](docs/GARMIN.md) | Instalação, importação e limites |
| [Docker portátil](docs/LEIA-ME-DOCKER-PORTATIL.md) | Ambiente reduzido para outro computador |
| [Histórico](docs/CHANGELOG.md) | Alterações por versão |

Padrões: [desenvolvimento](skills/aurora-development/SKILL.md) e [visual](skills/aurora-visual/SKILL.md). As skills ficam versionadas no projeto; não pressupõem instalação global.
