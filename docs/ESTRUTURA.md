# Estrutura e arquitetura — AuroraLAB 50.0.0

Este documento descreve o código atual, não o estado de uma máquina específica. Os caminhos de código são relativos à raiz do repositório; os links entre guias são relativos a `docs/`.

## Mapa do projeto

```text
aurora-lab/
├── site/                      # Interface, PWA e ícones
├── docker/
│   ├── nginx.conf             # Proxy portátil
│   └── server/                # Monitor, backup, preparação e imagens dos módulos
├── docs/                      # Guias, histórico e diagnóstico
├── skills/                    # Padrões reutilizáveis
├── compose.yaml               # Portátil: portal estático
├── compose.server.yaml        # Servidor Linux: projeto auroralab
├── compose.opengym.yaml       # API/web openGym e importador Garmin
├── compose.power.yaml
├── compose.mirror.yaml
├── VERSION
└── README.md
```

## Interface e módulos

O frontend usa HTML/CSS/JavaScript sem build obrigatório. Layout compacto, temas e atalhos são compartilhados. A PWA versiona o cache; endpoints dinâmicos e redirects externos não devem ser tratados como dados offline permanentes.

O módulo atual openGym usa imagens externas fixadas por digest e dados próprios. O servidor redireciona `/opengym`, o legado `/opengym.html` e `/garmin` pelo monitor para a origem HTTPS configurada. O portátil não possui esse monitor nem instala esses serviços.

## Serviços e limites

| Componente | Papel e implementação |
| --- | --- |
| web | Conteúdo estático e proxies/redirects do ambiente |
| monitor | Python em rede host; /proc e /sys somente leitura, sem Docker socket |
| backup | Python, snapshots SQLite, validação e arquivo com SHA-256 |
| samba | Prints autenticado; conta rafael fixada nos arquivos atuais |
| tailscale | Daemon em rede host; pode conflitar com a instalação Debian |
| cockpit | Nginx HTTPS 9090 para backend Cockpit/PAM nativo 9091 |
| CasaOS | Serviços systemd no Debian, não um serviço Compose Aurora |
| opengym-api/web | Rede Docker dedicada, API interna e web loopback 8081 |
| opengym-garmin | Serviço Python sem porta extra no host, integrado pelo proxy web |
| power | Telemetria/controles locais, mounts específicos de CPU/brilho |

Os preparadores openGym/Cockpit ainda consultam o nome fixo do contêiner VPN. Os atalhos CasaOS são LinkApps, não monitoramento vivo. Monitor usa SERVER_IP e varredura ICMP /24; alguns diagnósticos são textos estáticos de referência e não comprovam hardware conectado. Sensores ausentes devem continuar indisponíveis, sem inventar zero.

## Persistência e backup

Os estados ficam separados em `data/fitness`, `prints`, `samba`, `monitor`, `power`, `opengym`, `garmin` e `tailscale`. CasaOS e Cockpit também têm configuração nativa em `/etc` e `/var/lib`. `.env`, `secrets`, `backups` e `deploy-state` não entram no Git.

O backup monta explicitamente suas origens no Compose, incluindo `docs/`. Usa snapshots dos SQLite reconhecidos e valida JSON openGym individualmente. Não há transação global entre todos os aplicativos. O verificador mantém compatibilidade com arquivos antigos que contêm o banco do Fitness. Estado VPN do host, deploy-state e aplicativos CasaOS novos não são incluídos automaticamente. Restauração e cópia externa: [ATUALIZACAO.md](ATUALIZACAO.md).

## Validação e evolução

Energia: `python3 docker/server/power/test_power.py` em Linux. Garmin: `python3 -m unittest discover -s docker/server/garmin -p 'test_*.py' -v`, com dependências de teste disponíveis conforme [GARMIN.md](GARMIN.md).

Os testes sintéticos não substituem login real, restore real ou impressão física. Verifique Compose com config --quiet e use fixtures temporárias; não teste gravando dados pessoais.

Padrões: [desenvolvimento](../skills/aurora-development/SKILL.md) e [visual](../skills/aurora-visual/SKILL.md). Procedimentos operacionais: [servidor](AURORASERVER.md), [rede](REDE-E-TAILSCALE.md), [CasaOS](CASAOS.md), [Cockpit](COCKPIT.md), [openGym](OPENGYM.md), [Garmin](GARMIN.md).


## Aplicativos retirados

Home Assistant e HomeBoard foram removidos na versão 31. Os guias antigos registram somente o histórico. Portainer e Cockpit permanecem disponíveis.

## Atalhos HTTPS e câmera USB (16.0.0)

`openPort` encaminha 9090 para `/cockpit`. O Nginx do servidor repassa ao monitor, que usa o hostname HTTPS privado de `OPENGYM_ORIGIN` e a porta própria de cada serviço. Isso funciona mesmo com o portal aberto por HTTP/IP e evita certificados incompatíveis com o IP Tailscale. Os serviços precisam estar publicados no Tailscale Serve; o portátil não oferece esses módulos. Origem ausente/inválida retorna 503, sem redirecionar para HTTP. `/garmin` e `/opengym` mantêm seus destinos. Testes isolados: `python3 -m unittest discover -s docker/server -p test_service_links.py` em Linux, sem acesso aos bancos.



## Garmin Personal API

`docker/server/garmin/personal_api.py` concentra o cliente oficial de leitura; `server.py` valida a chave por perfil em `/garmin/personal`, mantém a credencial fora do Git e reutiliza mapeamento/ledger de importações. A interface privada aceita a chave sem solicitar senha Garmin. O conector comunitário continua como opção anterior, sem fallback automático quando a chave oficial falha. Validação: suíte `test_personal_api.py` junto de `test_garmin.py`. Veja [GARMIN.md](GARMIN.md).


`docker/server/garmin/auto_sync.py` agenda a leitura dos 5 treinos mais recentes a cada hora e usa o pareamento nativo openGym. Configuração e autorização ficam por perfil no volume Garmin, sem segredo global do backend. `write_records` em server.py centraliza importação manual/automática com a mesma proteção de revisão/duplicatas. O painel expõe ativação, pausa e execução imediata; o container retoma a agenda após reiniciar.


## Gráficos openGym (19.0.0)

`docker/server/opengym/` reconstrói somente o frontend do commit upstream 1.4.1 fixado, aplicando patch e componentes React versionados. Home e Stats compartilham progresso, tempo de sessão e calorias Garmin. O backend segue a imagem oficial. O importador acrescenta calorias válidas aos novos resumos; enrich_calories/backfill_calories preenchem somente calorias ausentes em treinos Garmin existentes, com controle de revisão e snapshot antes da gravação, sem recriar exclusões ou modificar outras propriedades. A agenda horária mantém o comportamento de consultar os 5 treinos mais recentes. Ver [personalização e testes](../docker/server/opengym/README.md).


## Fundo e painéis openGym (20.0.0)

O frontend personalizado inclui a foto original em public/aurora-background.jpg e estilos de fundo para temas claro/escuro. HomePanels e home-panels.js organizam cada cartão do Início com arraste por ponteiro e controles acessíveis. A preferência auroraHomePanels usa o estado e a sincronização por perfil existentes; não há mudança na API ou nos treinos. TrainingMetrics aceita um filtro de métrica para minutos/calorias independentes no Início; Estatísticas mantém o conjunto anterior. O service worker acrescenta a foto ao cache opcional. Veja o README da personalização e testes HomePanels.test.jsx.


## Janela Garmin (21.0.0)

AutoSync usa ACTIVITY_LIMIT=5, preservando intervalo de 3600 segundos, pareamento e agenda persistida. Respostas acima do limite e lotes com atividades inválidas falham antes de gravar. Novos registros são enviados em ordem cronológica, mantendo deduplicação e proteção de exclusões. A interface e o status público informam o limite.


## Operação e metas (22.0.0)

`WeeklyGoals` e `weekly-goals.js` calculam metas por semana local, usando os mesmos registros e métricas existentes. A preferência auroraWeeklyGoals usa update/stampChange/merge nativo. `GarminSummary` consulta /garmin/status e envia /garmin/sync na mesma origem autenticada; o service worker exclui /garmin/ do cache. Os dois cartões integram HomePanels; metas aparecem também em Stats.

`alerts.py`, montado no monitor, persiste transições em data/monitor/alerts.json sem Docker socket. /api/alerts.json expõe eventos sanitizados ao portal; operações não são comandos remotos. `restore_check.py` valida restauração em diretório temporário privado e o backup grava data/backup-status/restore-check.json, servido pelo monitor como /api/restore-check.json. Os endpoints continuam no acesso privado existente do portal.

PowerService mantém data/power/daily-energy.json, até 90 datas America/Sao_Paulo, com CPU e descarga separadas e segundos de cobertura. /api/power inclui daily_energy; power.js aplica a tarifa local somente como custo parcial das leituras. Histórico não retroativo, sem extrapolação dos períodos ausentes. Consulte [release 22](releases/RELEASE-22.md).


## Manyfold, Mealie e Actual Budget (23.0.0)

Três overlays opcionais acrescentam os aplicativos, redes e volumes independentes. Manyfold usa a imagem padrão com SQLite e Redis separado; Mealie e Actual usam SQLite local. docker/server/apps/ contém preparação idempotente, bootstrap restrito à instalação nova e images.lock.json. Dados em data/manyfold, data/manyfold-redis, data/mealie e data/actual; credenciais somente em secrets/.

Os overlays estendem os mounts do backup e as flags MANYFOLD_ENABLED/MEALIE_ENABLED/ACTUAL_ENABLED do monitor. O coletor adiciona status somente dos módulos ativos; novos redirects usam o mesmo hostname HTTPS privado validado. Portal/menu/PWA acrescentam atalhos, sem mudar os aplicativos existentes. restore_check.py exige banco de cada módulo declarado por seu Compose arquivado. Detalhes em APPS.md e RELEASE-23.md.


## Cabeçalhos de segurança e limites do Nginx (24.0.0)

`docker/server/nginx-security-headers.conf` é montado em `/etc/nginx/aurora-security-headers.conf` pelo serviço `web` e incluído no bloco `server` e em todo `location` que declara `add_header`, porque o Nginx não herda os cabeçalhos do `server` quando o `location` define algum próprio. Um novo `location` com `add_header` precisa repetir o `include`; `test_nginx_security.py` falha caso contrário. `server_tokens` fica desligado.

POST em `/api/power` e `/fitness-api` tem limite por IP (`aurora_power_post`: 6/min com rajada 5; `aurora_api_post`: 120/min com rajada 40). GET não é limitado, então o polling de status continua livre. O excesso retorna 429 em JSON (`@aurora_rate_limited`), com `Retry-After`. A tela de energia avisa quando é aberta por HTTP fora de localhost; o portal continua funcionando por HTTP. A estrutura de rede e as portas não mudam. Detalhes e passos manuais opcionais: [RELEASE-24.md](releases/RELEASE-24.md).


## Autenticação central opcional (24.0.0)

`compose.auth.yaml` acrescenta `auth`, `auth-gateway` e `ha-sso`, configura os adaptadores nativos e retira publicações de portas antigas. Só participa da seleção Compose após migração explícita. `docker/server/auth/` contém Store SQLite, HTTP/CSRF, interface administrativa, renderizador do gateway, preparador privado, Dockerfiles fixados, adaptadores e unidades do socket Unix Cockpit.

`data/auth/auth.sqlite3` guarda hashes de chaves e sessões, cadastros, permissões e auditoria; `secrets/sso/` guarda inventário, segredos de comunicação e chave inicial. Nenhum desses caminhos entra no Git. O preparador não altera a seleção Compose nem os bancos nativos e deixa as integrações bloqueadas até validação. Backup/restore incluem autenticação quando o overlay está ativo.

O login central em /auth/ usa usuário e senha. O administrador aurora cadastra contas, define senhas e ajusta permissões. O cookie central continua HTTPS e HttpOnly. As identidades internas dos aplicativos e os proprietários de dados existentes são preservados durante a migração.

O modo anterior, sem o overlay SSO, conserva seus acessos. A rede/portas descritas na seção anterior referem-se a esse modo base. Consulte [LOGIN-UNICO.md](LOGIN-UNICO.md) para migração e retorno e [REVISAO-24.md](REVISAO-24.md) para evidências e limites de homologação.


### Ajustes de operação e interface em 25.0.0

O evento `aurora:session` do layout informa a sessão ao dashboard. `#user-management-shortcut` permanece oculto até a confirmação administrativa e abre `/auth/admin`; a autorização efetiva continua no backend. O cache PWA é específico da versão e não armazena redirects de autenticação; a instalação considera o papel do usuário para os arquivos Fitness legados.

`ha_proxy.py` valida a identidade em um WebSocket separado e mantém a sequência de comandos nativa do navegador. Remove cabeçalhos de compressão do handshake encaminhado e trata respostas vazias de revogação e formulários multipart. `auth-gateway` monta tmpfs em `/run`, preservando o bind mount filho do socket Cockpit.

As particularidades HTTP do HA 2026.10, diretório XDG do Cockpit e suspensão de dispositivos USB ausentes estão no [guia de migração](LOGIN-UNICO.md). O overlay continua opcional para outras instalações; não habilite o gateway sem validar todos os aplicativos.

`Dockerfile.actual` reutiliza a imagem do Actual fixada no lock. `adapters/actual-login.mjs` verifica o SHA-256 do bundle nativo e ajusta apenas a descoberta do método configurado nas rotas de bootstrap/métodos, preservando a validação nativa da senha/cabeçalho e os métodos fora do SSO. Não altera bancos nem o frontend compilado. `checks/actual_check.mjs` valida esse contrato com cenários sintéticos.

Na 26, `BoundedHTTPServer` mantém no máximo 24 trabalhadores, mas espera uma vaga por até 15 segundos em vez de encerrar imediatamente a conexão excedente. A fila TCP aceita até 128 conexões pendentes. O prazo de leitura por conexão permanece em 15 segundos e a autorização continua obrigatória; não há cache de permissões. O teste HTTP utiliza a mesma classe da produção e inclui 64 conexões simultâneas, validando respostas e o teto de trabalhadores.

Na release 27, `Store` aplica a migração versionada 1 em `schema_migrations`, acrescentando `users.deleted` sem trocar hashes ou sessões existentes. `/auth/delete` exige administrador, CSRF e origem válida; a exclusão marca o cadastro, desativa sua chave, encerra sessões e preserva vínculos para recuperação. A listagem omite excluídos; emitir outra chave para o mesmo e-mail restaura o cadastro. O administrador inicial não pode ser excluído.

A interface confirma revogações e exclusões em diálogos. A API de cadastro não devolve a senha, e a listagem mostra apenas o usuário e o estado da conta. checks/admin_ui_check.js testa o cadastro, o login, a restrição do Cockpit e a ausência da tela de geração.

Na 28, a interface posiciona `#admin` antes de `#account` depois de confirmar a sessão administrativa. `#users`, `#user-count`, `#users-state` e `#refresh-users` apresentam listagem, contagem e atualização no topo. Uma falha mantém os últimos dados disponíveis e mostra erro/retry na própria seção. O formulário preserva seu ID e contrato em `details#registration`. A captura de `invalid` apresenta uma indicação para campos obrigatórios, sem enviar cadastro incompleto. Não há mudança de esquema ou backend nesta versão.

Na 29, `/auth/apps` informa `adminOnly`, mantendo o contrato `apps` existente. O formulário combina essa política com a disponibilidade de identidades e o e-mail de destino antes de habilitar permissões; campos desabilitados não são enviados. O servidor mantém sua própria recusa a permissões administrativas indevidas, sem mudança na autorização.

`#issue-status` mostra confirmação, progresso e erros junto ao cadastro. O botão fica bloqueado desde a confirmação para evitar envios duplicados e cada requisição tem prazo de 20 s, com orientação para conferir a lista antes de repetir uma operação sem resposta. `checks/ui_fixture.py` executa o handler HTTP e Store/SQLite reais com identidades fictícias em diretório temporário, exclusivamente em 127.0.0.1:8489; seu adaptador modela a terminação TLS/cookie para esse HTTP local. Não encaminha chamadas a produção, não aceita escolher endereço público ou banco e não altera o protocolo seguro em produção.



## Remoção de aplicativos — 31.0.0

Home Assistant e HomeBoard foram retirados dos overlays, autenticação central, navegação, monitoramento e escopo de novos backups. Adaptadores e preparadores exclusivos foram removidos. Migration 2 do autenticador remove apenas os grants desses aplicativos; usuários, chaves e demais permissões são preservados. Documentos antigos e releases anteriores registram a arquitetura histórica e não devem ser usados para reinstalá-los.

## Integração anterior com Javis OS

A integração foi retirada do código ativo na AUR-029. O [guia histórico](JAVIS.md) documenta a arquitetura anterior.

## Remoção de OctoPrint e câmera (39.0.0)

Os dois serviços, seus builds, dispositivos, portas, atalhos, painéis, coleta e permissões foram retirados. O conector Javis mantém apenas a biblioteca Manyfold no papel print; o catálogo Gemini possui nove ferramentas autorizadas, incluindo leitura de notas. A migração 3 da autenticação remove somente os grants OctoPrint. Backups novos não incluem os aplicativos removidos; a higienização histórica autorizada utiliza sanitize_print_backups.py e registra novos hashes, preservando os demais membros. Não reescreve o histórico Git.

## MagicMirror e leitura web (40.0.0)

`docker/server/mirror/` contém a imagem oficial server-only, o módulo visual MMM-Aurora e o conector privado de dados. `compose.mirror.yaml` declara MagicMirror e mirror-api sem portas públicas, rede de saída separada e persistência em `data/mirror`. A fachada autenticada fica em `docker/server/auth/mirror.py`; toda identidade vem da sessão central. O novo proxy `/mirror/` é descrito na [release 40](releases/RELEASE-40.md). O painel anterior está em `site/monitor-processos.html`; o index estático mantém o modo portátil.

O conector Javis `web_reader.py` atende duas ferramentas de leitura pública, em `javis-web`. A rede do motor Gemini continua restrita às duas origens existentes; pesquisas e leitura externa passam pelo conector sem segredos de aplicativos.

Na release 41 o HTML declara base `/mirror/`, o manifest inicia nesse caminho e o service worker não intercepta a raiz nem o index, preservando redirecionamentos de navegação.

Na release 42, Monitor de processos não tem grade de atalhos de aplicativos; mantém os indicadores e o botão compacto de instalação do app.

## Configuração visual do MagicMirror (43.0.0)

`docker/server/auth/static/mirror-config.*` contém a página administrativa, servida em `/auth/mirror/configurar`. GET/POST `/auth/mirror/settings` passam pela sessão administrativa e pelo conector interno. `docker/server/mirror/settings.py` define o esquema limitado e os padrões; a tabela `display_settings` compartilha o banco mirror.sqlite3, incluído no backup. O módulo MMM-Aurora aplica preferências retornadas com seu estado, preservando grants dos aplicativos. O MMM-Remote-Control não é dependência desta implementação.


## Avaliação Workout Cool (44.0.0) — encerrada na 45

O Compose e os adaptadores abaixo foram removidos do estado atual; esta seção é histórica. O teste atual é o wger descrito a seguir.

`compose.workoutcool-test.yaml` define um projeto independente `auroralab-workoutcool-test`: app Next.js, db PostgreSQL 15, gateway Nginx e backup. Não compõe o COMPOSE_FILE do portal. Rede lab interna para app/db/backup; apenas o gateway acessa a rede auth existente e a rede de entrada com porta ligada ao loopback. HTTPS privado :8444 encaminha para 127.0.0.1:18444. O único perfil delegado é o administrador autorizado do portal.

Adaptadores, importador, preparação privada e ensaio de restauração: `docker/server/workoutcool-test/`. Dados/credenciais em `data/workoutcool-test/` e `secrets/workoutcool-test/`, ignorados pelo Git. Guia: [WORKOUTCOOL-TESTE.md](WORKOUTCOOL-TESTE.md).


## Avaliação wger (45.0.0) — encerrada na 46

O projeto independente auroralab-wger-test foi removido. Seu Compose, adaptadores, banco, uploads, credenciais e backups próprios não compõem a implantação atual. A rota privada :8444 também foi retirada. O backup misto que incluía configurações do teste foi higienizado preservando os demais arquivos. As fontes antigas continuam disponíveis somente no histórico Git/release 45.

## Treinos após a release 46

OpenGym e o serviço Garmin existentes permanecem independentes e ativos, conforme compose.opengym.yaml e os overlays de produção. A retirada do teste não altera seu armazenamento, identidades, sincronização ou endereço de acesso. [Registro](releases/RELEASE-46.md).

## openGym 1.4.5 — release 47

Frontend reconstruído do commit upstream `2d70e026effc6602f513555166a97443520f0572` e API oficial 1.4.5 com adaptador SSO verificado por SHA-256. `docker/server/opengym/charts.patch` adapta Home/Stats/LineChart/service worker; os componentes Aurora ficam no overlay frontend. A navegação nativa de Estatísticas conserva Visão geral, Corpo, Exercícios e Esforço quando aplicável aos dados/módulos. Metas, minutos e calorias ficam na Visão geral; o progresso continua em Exercícios e no Início.

Os cartões nativos respeitam os módulos do perfil. HomePanels conserva IDs/ordem anteriores e remove visualmente os espaços de componentes que retornam vazio, sem desmontá-los para sempre. Recapitulacão, resumo anual, recuperação, deload e desafios são identificadores adicionais. Não há migração para outro banco nem substituição do conector Garmin pelo suporte nativo a relógios.

A API 1.4.5 pede confirmação adicional em operações sensíveis. O adaptador aceita a identidade central validada somente para `pair`, necessário à autorização existente do agendador Garmin. Alterações de senha, e-mail, passkey e conta mantêm as verificações nativas. Tokens existentes e o segredo de sessão devem ser preservados. Consulte [release 47](releases/RELEASE-47.md).

## MagicMirror — cidade persistente e calendário (48.0.0)

O esquema limitado de display_settings ganha weatherLocation, calendarView e holidayRegion. A inicialização estende preferências antigas sem repor escolhas já feitas. A cidade escolhida é compartilhada pelo servidor; nenhum código chama geolocalização do navegador. POST /auth/mirror/locations exige administrador, sessão, CSRF e origem exata, e consulta somente o geocodificador Open-Meteo. A previsão usa as coordenadas salvas pelo administrador, ignorando coordenadas enviadas por clientes.

A tabela holiday_events recebe um catálogo idempotente de 2026–2030 definido em docker/server/mirror/holidays.py, com escopo e fonte legal. É separado de entries e goals, não ocupa a cota de eventos pessoais e não é apagado pela exclusão de um evento particular. Os escopos disponíveis são Brasil, Brasil/SP e Brasil/SP/Jacareí. Mês/Semana pode ser alternado durante a sessão; a opção administrativa define o padrão persistido.

O módulo MMM-Aurora oculta visualmente os títulos redundantes dos três blocos superiores, preservando seus nomes acessíveis; remove suas superfícies/bordas e reduz as fontes. A barra de aplicativos quebra linhas e respeita as permissões de cada conta. Consulte [MAGICMIRROR.md](MAGICMIRROR.md).

## Galeria do MagicMirror (49.0.0)

`docker/server/mirror/gallery.py` gerencia o diretório `data/mirror/backgrounds`, com originais e derivados JPEG/miniaturas em `.rendered`. Pillow 13.0.0 valida e reduz as imagens para tela, respeitando orientação e removendo metadados das cópias servidas. A API Mirror tem limite de 512 MiB para lidar com fotos de alta resolução; a galeria serializa a decodificação. Imagens pessoais nunca entram no Git ou no contexto Docker.

GET `/auth/mirror/backgrounds` lista a galeria para o administrador. POST `/auth/mirror/backgrounds/upload` recebe bytes raster, exige administrador, CSRF e origem exata antes de ler o corpo e tem limite separado de 12 MiB. JSON comum continua limitado a 8 KiB. GET `/auth/mirror/backgrounds/<sha256>` e `/thumb` exigem sessão com acesso ao portal e encaminham somente JPEG validado, sem cache público. Caminhos fornecidos por clientes não são usados para ler arquivos.

As preferências `backgroundMode`, `backgroundImages` e `backgroundSeconds` estendem o esquema persistente. A sequência em `MMM-Aurora/backgrounds.js` carrega a foto antes de trocar, cancela respostas antigas após reconfiguração e pausa o temporizador quando o documento fica oculto. O pôr do sol original é a opção padrão e a reserva para uma seleção indisponível. Os recursos privados não entram no service worker.

## MagicMirror — agenda unificada (50.0.0)

`docker/server/mirror/agenda.py` monta uma projeção somente leitura do período pedido, com até 42 dias. Ela reúne os itens de `entries` (compromissos e lembretes com data), `holiday_events`, os treinos do openGym (`opengym-api:3000/api/data`) e as refeições planejadas do Mealie (`mealie:9000/api/households/mealplans`, paginado). A tabela `entries` ganha a coluna `time` (HH:MM, horário de Brasília) por `ALTER TABLE` idempotente na inicialização. A ação `edit` altera o próprio item com verificação de proprietário.

POST `/auth/mirror/agenda` exige sessão, CSRF e origem exata. A fachada `docker/server/auth/mirror.py` envia `identity` e `mealieIdentity` dos grants da sessão e ignora qualquer identidade enviada pelo cliente. O tempo limite da consulta à agenda é de 35 s; as demais consultas mantêm 20 s. Cada fonte tem cache de 60 s, separado por fonte, identidade, período e dia corrente. Uma fonte sem grant aparece como `unauthorized` e uma fonte com falha aparece como `unavailable`, sem descartar as demais.

`mirror-api` passa a usar também a rede `mealie`, de modo que `compose.mirror.yaml` só é válido junto com `compose.mealie.yaml` e `compose.opengym.yaml`. `docker/server/mirror/prepare.py` grava `mealieSecret` em `secrets/mirror.json`. Se `secrets/sso/apps.json` não tiver a entrada `mealie`, o segredo fica vazio e a agenda trata a fonte como sem acesso, sem consultá-la. No MMM-Aurora, `dayRows` põe compromissos e lembretes à frente das fontes importadas, e `fitCalendar` move para **＋N** os itens que ficariam cortados no layout de altura fixa. Testes: `docker/server/mirror/test_agenda.py` e os casos de agenda em `docker/server/auth/test_auth.py`.

### Perfis Família e Individual

O portal central serve /auth/familia para consulta no tablet e /auth/individual para cada familiar configurar o compartilhamento. O auth monta a lista a partir da configuração privada e consulta os vínculos nativos vigentes. O mirror-api guarda preferências no SQLite existente e entrega ao painel apenas uma projeção reduzida de eventos, treinos e refeições.

A ativação usa o objeto _family em secrets/sso/apps.json. Configure tablet com o nome de usuário de uma conta central dedicada que tenha apenas o Portal, members com um mapa de nomes de usuário das contas centrais para os nomes exibidos no painel e mealAccount com o nome de usuário de um dos membros vinculado ao cardápio comum do Mealie. O administrador principal não pode ser usado como tablet. A conta do tablet deve ser criada em Acessos antes do primeiro login.

O familiar escolhe em Perfil individual quais compromissos ficam privados, aparecem como Ocupado, mostram título e horário ou integram a agenda da casa. Os treinos planejados e a indicação de conclusão são opções separadas. A troca da identidade nativa do openGym exige que o compartilhamento de treinos seja ativado de novo. O painel atualiza a cada 30 segundos enquanto a sessão estiver válida.

Antes de trocar o contêiner auth de produção, defina a senha de aurora de forma interativa no terminal do servidor usando server.py --set-admin-password com o banco da instalação. Em instalações novas, use server.py --initialize. Cadastre senhas para os demais usuários pelo painel. A migração deriva apelidos dos cadastros existentes, resolve coincidências com sufixos e mantém o vínculo interno de cada conta. Nunca passe a senha por argumento de linha de comando.

## Projetos Compose em produção

O projeto principal é `auroralab`. OpenCloud e Home Assistant mantêm projetos independentes e nomes fixos de projeto. O comando `scripts/server-status.sh` lista os três. O instalador por pacote usa o projeto correspondente ao serviço selecionado. As redes, publicações de portas e volumes de um projeto separado permanecem iguais durante uma troca de imagem por pacote.
