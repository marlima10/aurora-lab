# Histórico de versões

Veja a [convenção de versões e a correspondência das tags](VERSOES.md).

## 6.3.7

- Trilhas dos Insights acompanham o mês e o ano selecionados no openGym. [Notas da versão](releases/RELEASE-6.3.7.md).

## 6.3.6

- Seleção direta de Mês atual e Ano no atalho Insights do Mirror. Cobertura automatizada do controle de trilha no openGym. [Notas da versão](releases/RELEASE-6.3.6.md).

## 6.3.5

- Insights do Mirror abre os resumos nativos de mês e ano do openGym, com trilha do OpenCloud. [Notas da versão](releases/RELEASE-6.3.5.md).

## 6.3.4

- Validação do gateway SSO com Nginx e dados sintéticos na CI. Gerador e documentação operacional do MUSE alinhados ao Aurora Server. [Notas da versão](releases/RELEASE-6.3.4.md).

## 6.3.3

- Navegação dos Insights em telas pequenas, com rolagem para fora do primeiro e do último slide. Testes automatizados de reprodução, trilhas e exportação. [Notas da versão](releases/RELEASE-6.3.3.md).

## 6.3.2 — 2026-12-15

- Apresentação vertical dos Insights com avanço automático, pausa, gestos e controle da trilha. [Notas da versão](releases/RELEASE-6.3.2.md).

## 6.3.1 — 2026-12-15

- Insights do openGym com distância calculada por modalidade e cobertura em Semana, Mês atual e Ano. [Notas da versão](releases/RELEASE-6.3.1.md).

## 6.3.0 — 2026-12-15

- Os Insights de Semana, Mês atual e Ano passam a consultar os dados do openGym. O seletor anual lista os anos com registros. [Notas da versão](releases/RELEASE-6.3.md).

## 6.2.0 — 2026-12-15

- Insights no Mirror com Semana, Mês atual e Ano, agregados Garmin, peso individual do openGym, PNG/ZIP e trilhas do OpenCloud.
- Acesso pela sessão do Aurora LAB, dados familiares agregados e peso fora das imagens por padrão. [Notas da versão](releases/RELEASE-6.2.md).

## 6.1.1 — 2026-12-14

Padroniza as tags das imagens próprias com o mesmo conteúdo em execução. [Notas da versão](releases/RELEASE-6.1.1.md).

## 6.1.0 — 2026-12-14

Atualiza o Debian e restringe a exposição administrativa do Aurora Server. O Monitor usa healthcheck próprio e inclui avisos de energia. [Notas da versão](releases/RELEASE-6.1.md).

## 6.0.2 — 2026-12-09

Corrige o atalho do Home Assistant no Mirror, que respondia 403. Contas com permissão no login único abrem o Home Assistant pela rota do portal, e as demais seguem para a tela de login do próprio Home Assistant. [Notas da versão](releases/RELEASE-6.0.2.md).

## 6.0.1 — 2026-12-06

Exibe os atalhos do Home Assistant e do OpenCloud no Mirror. O rodapé mostra a versão em execução com um link para o GitHub oficial. [Notas da versão](releases/RELEASE-6.0.1.md).

## 6.0.0

Instala o OpenCloud, migra o compartilhamento de impressão e retira Samba, Manyfold e o Redis dedicado. Reinstala o Home Assistant com login único, avisos pelo ntfy e troca de calendários com a agenda do Aurora. [Notas da versão](releases/RELEASE-6.0.md).

## 5.9.1

Atualiza o login central para usuário e senha. Adiciona os perfis Individual e Tablet, com cardápio compartilhado do Mealie e seleção de treinos do OpenGym por pessoa ou pelo total da família. [Notas da versão](releases/RELEASE-5.9.1.md).

## 5.9.0

Atualiza o openGym, o Mealie, o Manyfold e a infraestrutura do Aurora Server. Adiciona retomada do backup externo no PC e restringe as permissões da raiz de produção. [Notas da versão](releases/RELEASE-5.9.md).

## 5.8.0

Atualiza o Actual para 26.12.0 e adapta o login central ao novo bundle. [Notas da versão](releases/RELEASE-5.8.md).

## 5.7.0

Atualiza Mealie para 3.31.0 e Actual para 26.11.0, com novos digests e adaptadores de login compatíveis. [Notas da versão](releases/RELEASE-5.7.md).

## 5.6.0 — 2026-11-30

Adiciona avisos ntfy, retira o código PHP do Fitness, mantém o portal portátil estático e automatiza implantação seletiva, CI e relatório de dependências. [Notas da versão](releases/RELEASE-5.6.md).

## 5.5.0 — 2026-11-28

Retira o Jarvis e desativa o Fitness legado no perfil servidor. Automatiza cópias criptografadas via Tailscale, retenção e testes mensais de restauração. [Notas da versão](releases/RELEASE-5.5.md).

## 5.4.0 — 2026-11-28

Atualiza as capturas do README e o PDF da apresentação com dados demonstrativos. Primeira release com a convenção aurora-X.Y.Z. [Notas da versão](releases/RELEASE-5.4.md).

## 53.0.0 — 2026-11-28

Melhora a tela Início do openGym, reúne tempo e calorias num painel e simplifica o resumo Garmin. [Revisão detalhada](releases/RELEASE-53.md).

## 52.0.0 — 2026-11-27

As melhorias das etapas 51 e 52 foram reunidas nesta versão. O Monitor apresenta o estado dos serviços e um painel compacto de energia, com uma página própria para histórico e simulação de custo. O MagicMirror ganhou filtros por fonte, criação pela data selecionada, agenda agrupada por dia e prévia de configuração. O login passou a exibir a contagem de caracteres e o controle de visibilidade da chave. [Revisão detalhada](releases/RELEASE-52.md).

## 50.0.0 — 2026-11-27

Agenda unificada do MagicMirror: compromissos, lembretes com data e horário, treinos openGym/Garmin e refeições Mealie em visão mensal/semanal, com leitura somente das identidades da sessão. Corrige a entrega das imagens da galeria pela fachada de autenticação e o corte de itens no calendário em telas de altura fixa. [Revisão detalhada](releases/RELEASE-50.md).

## 49.0.0 — 2026-11-22

Galeria privada do MagicMirror, upload de fotos, seleção e fundo fixo ou em sequência, com intervalo salvo e pausa em segundo plano. [Revisão detalhada](releases/RELEASE-49.md).

## 48.0.0 — 2026-11-22

MagicMirror com blocos superiores limpos, cidade salva sem GPS, calendário mensal/semanal e feriados nacionais/SP/Jacareí até 2030. Ícone Jarvis e barra ajustados ao tablet. [Revisão detalhada](releases/RELEASE-48.md).

## 47.0.0 — 2026-11-22

openGym 1.4.5 com interface nativa padronizada, navegação das Estatísticas e módulos opcionais. SSO, Garmin, histórico, metas, gráficos, fundo e organização dos painéis preservados; compatibilidade verificada em ambiente sintético. [Revisão detalhada](releases/RELEASE-47.md).

## 46.0.0 — 2026-11-22

Avaliação wger encerrada: instalação, dados, backups próprios e rota de teste removidos. OpenGym/Garmin preservados como aplicativo atual. [Detalhes](releases/RELEASE-46.md).

## 45.0.0 — 2026-11-22

Workout Cool retirado e substituído por wger 2.7 em avaliação isolada, com login AuroraLAB, cópia privada do openGym/Garmin, peso corporal nativo e backup PostgreSQL restaurado. [Detalhes](releases/RELEASE-45.md).

## 44.0.0 — 2026-11-22

Workout Cool em avaliação Docker isolada, cópia privada do openGym/Garmin, login administrativo AuroraLAB, HTTPS e backup PostgreSQL com restauração offline. [Detalhes e limites](releases/RELEASE-44.md).

## 39.0.0 — 2026-11-22

Removidos OctoPrint, câmera e suas integrações; higienização dos backups históricos autorizada pelo proprietário. Manyfold e demais aplicativos preservados. Veja [RELEASE-39.md](releases/RELEASE-39.md).

## 38.0.0 — 2026-11-21

Perfil de voz Antônio, ritmo inicial 0,90× e tom ligeiramente mais grave. Migração única preserva ajustes posteriores. Veja [RELEASE-38.md](releases/RELEASE-38.md).

## 37.0.0 — 2026-11-21

Reúne o português e a voz da 36 com a restauração de telemetria JSONL nativa, sem flexibilizar o JSON de configurações. A atualização do servidor usa esta versão. Veja [RELEASE-37.md](releases/RELEASE-37.md).

## 36.0.0 — 2026-11-21

Javis em português brasileiro: dicionário nativo, reconhecimento e ditado pt-BR, vozes Francisca/Antônio, correção da troca indevida para vietnamita e saída restrita para o TTS gratuito. Veja [RELEASE-36.md](releases/RELEASE-36.md).

## 35.0.0 — 2026-11-21

Migração do Javis para Gemini API no AuroraServer. Chat e grafo autenticados, entrada privada de chave, cofre nativo, seleção de modelo pelo catálogo real e túnel TLS restrito à API Google. Conectores preservados, ferramentas limitadas às consultas autorizadas e leitura das notas. Retirada da dependência do Claude Desktop. [Guia](JAVIS.md).

## 34.0.0 — 2026-11-21

Javis OS original 0.623.0 fixado por digest, com seis containers, SSO administrativo, ponte MCP privada ao Claude Desktop gratuito, sete consultas aos aplicativos e notas próprias. Sem API paga, chat interno, shell ou escrita nos aplicativos. Atalho administrativo, backup e guia operacional. [Detalhes](JAVIS.md).

## 33.0.0 — 2026-11-21

Retirado o módulo de assistente local: containers, modelos, voz, conectores, dados, segredos, redes, fontes e atalho. Backup e restauração voltam ao escopo dos aplicativos mantidos.

## 32.0.0 — 2026-11-21

Concluída a limpeza visual da retirada de Home Assistant/HomeBoard da versão 31: removidos dois atalhos legados openPort(8123) e renovado o cache do portal. Nenhum serviço ou dado adicional alterado.

## 31.0.0 — 2026-11-21

Remoção completa de Home Assistant e HomeBoard da instalação ativa, com dados, imagens, containers e integrações exclusivos. Atualizados Compose, login único, atalhos, monitoramento, cache PWA e backups futuros; históricos compartilhados preservados.


## 29.0.0 — cadastro concluído e chave entregue

O formulário passa a respeitar a restrição administrativa do Cockpit antes de enviar o cadastro, evitando que a seleção de todos os aplicativos cancele a operação. Erros e progresso aparecem junto ao botão; envio duplicado bloqueado e requisições com prazo limitado. Cadastro, chave de 151 caracteres, login com a chave e exclusão conferidos no navegador com a API e SQLite reais em ambiente descartável. [Detalhes](releases/RELEASE-29.md).

## 28.0.0 — lista administrativa visível no topo

Lista e quantidade de usuários no início da área administrativa, antes dos aplicativos e do formulário de permissões. Botão Atualizar lista e estados explícitos de carregamento/erro. Cadastro em seção expansível; chaves, permissões e banco preservados. [Detalhes](releases/RELEASE-28.md).

## 27.0.0 — chave visível e exclusão de usuários

Janela automática com a chave de 151 caracteres e botão de cópia, visualização das chaves recém-geradas durante a mesma sessão da página e renovação mantendo permissões. Exclusão administrativa recuperável, encerramento das sessões, proteção do administrador inicial e migração preservando cadastros anteriores. [Descrição completa](releases/RELEASE-27.md).

## 26.0.0 — fila limitada para picos do login único

O autenticador mantém 24 trabalhadores e coloca conexões excedentes em espera, evitando resets e erros 500 nos arquivos carregados em paralelo pelo OctoPrint. Fila TCP de 128 conexões e prazo limitado de espera; sem mudanças em chaves, permissões ou bancos. Teste sintético e ensaio real com 64 requisições simultâneas aprovados. [Descrição completa](releases/RELEASE-26.md).

## 25.0.0 — migração do login único e gestão no Início

Ativação validada do SSO no AuroraServer com as identidades existentes dos oito aplicativos e atalho administrativo 👥 Gestão de usuários na página principal. Correções de WebSocket/formulários do Home Assistant, socket Unix do Cockpit, cache PWA por papel e monitoramento privado da API OctoPrint. Chave administrativa, dados e SSH somente por chave preservados. Backup com autenticação central e restauração isolada; configuração anterior preservada para retorno. [Descrição completa](releases/RELEASE-25.md).

## 24.0.0 — revisão do portal e login único opcional

Cabeçalhos de segurança em todas as rotas do Nginx, limite de tentativas em POST (energia e API Fitness), aviso na chave de energia quando o portal está em HTTP, movimento reduzido em todas as páginas e textos do Fitness atualizados de Armbian para servidor. Autenticação central opcional por e-mail e chave de 151 caracteres, gerador administrativo, permissões e adaptadores para os oito aplicativos; preparação privada e backup do novo banco. Ativação separada, sem migração automática de produção. [Descrição completa](releases/RELEASE-24.md) · [Revisão técnica](REVISAO-24.md).

## 23.0.0 — novos aplicativos independentes

Manyfold 0.153.0, Mealie 3.29.0 e Actual Budget 26.10.0: containers, redes e dados separados, HTTPS privado, contas protegidas, atalhos e backup/restore. [Descrição detalhada](releases/RELEASE-23.md).

## 22.0.0 — metas, sincronização e operação

Metas semanais por perfil, resumo Garmin no Início, alertas persistentes do servidor, verificação de restauração após backup e histórico diário/mensal de energia. [Descrição completa](releases/RELEASE-22.md).

## [18.0.0] - 2026-10-21

- Atualização opcional a cada hora do treino Garmin mais recente, com primeira consulta imediata após ativação.
- Pareamento nativo openGym por perfil e renovação da sessão; autorização privada sem segredo global do backend.
- Agenda e resultados persistentes, controles de pausa/execução imediata e retomada após reiniciar o container.
- Mesma proteção de revisão/duplicatas nas importações manuais e automáticas, inclusive recuperação após resposta de gravação perdida.
- Automação começa desativada e depende da ativação no painel autenticado. Treinos anteriores continuam na importação manual.
- 32 testes cobrem autenticação, isolamento, conflitos, renovação, reinício, falhas e preservação do histórico.


## [17.0.0] - 2026-10-21

- Integração com a API oficial Garmin Connect Personal, chave privada por perfil e validação de leitura antes de salvar.
- Troca da chave por token com POST sem corpo, aceitando token em texto/JSON; consultas de atividades continuam em JSON.
- Diagnóstico de código HTTP/etapa sem credenciais; redirects bloqueados e erros não expõem o corpo remoto.
- Migração preserva o conector comunitário anterior, os IDs já importados e o fluxo manual de prévia/importação.
- Testes cobrem autenticação, proteção da chave, negociação do token, isolamento e duplicatas.


## [16.0.0] - 2026-10-20

- Atalhos Cockpit, OctoPrint e Home Assistant redirecionam para o nome HTTPS privado configurado, inclusive quando o portal é aberto por IP/HTTP.
- Cache PWA atualizado; redirects e transmissão da câmera não entram no cache offline.
- Guia de ativação da câmera USB por identificador persistente e diagnóstico do stream.
- Testes HTTP dos redirects, recusa de origens inválidas e indisponibilidade de configuração.


## [15.0.0] - 2026-10-20

- HomeBoard em container independente, fonte upstream fixada, dados incluidos no backup e HTTPS privado.
- CasaOS removido preservando containers, volumes e /DATA; atalhos e monitoramento passam para HomeBoard.
- Politica de tampa/inatividade no systemd-logind e XFCE para manter o notebook ligado; bateria critica preservada.
- Scripts de preparacao/retorno e documentacao da mudanca.


## [14.0.0] - 2026-10-18

- Preparação valida os caminhos de configuração e segredos, substitui apenas diretórios vazios por arquivos e preserva conteúdo existente.
- Arquivo Samba vazio sem banco inicializado solicita senha em terminal interativo; erros de caminho são informados antes da solicitação.
- Testes de regressão cobrem instalação nova, reexecução, diretórios incorretos, preservação e entrada de senha.

## [13.0.0] - 2026-10-18

- Documentação centralizada em docs/, com README mantido na raiz e referências de backup atualizadas.
- Guias revisados contra a base funcional da versão 12, distinguindo modos portátil/servidor, módulos opcionais e contas independentes.
- Instalação passo a passo, seleção Compose persistente, diagnóstico, migração VPN e reinstalação destrutiva com escopo explícito.
- Limitações de preparadores com nome fixo do contêiner Tailscale e recuperação de instalação parcial do CasaOS documentadas.

## [12.0.0] - 2026-10-18

- Importação Garmin → openGym em serviço separado, integrado pelo proxy e origem privada HTTPS.
- Prévia de atividades, seleção e proteção persistente contra duplicatas.
- Resumos de data, duração e distância; sem inferir séries, cargas, músculos ou trajetos.
- Volume Garmin privado e incluído no escopo do backup do servidor.
- Validação sintética separada de login e importação reais do titular.

## [11.0.0] - 2026-10-18

- Cockpit autentica pelo PAM do Debian, sem exigir senha no SSH.
- Acesso HTTPS 9090 mantido em container proxy, com certificado do backend verificado.
- Configuração nativa e certificados locais incluídos no backup.

## [10.0.0] - 2026-10-18

- Ícones individuais dos serviços no CasaOS, sem criar containers duplicados.
- Interfaces abrem o serviço; componentes internos abrem o Portainer.
- Sincronizador preserva atalhos existentes, cria backup e permite reexecução.

## [9.0.0] - 2026-10-18

- Ícone AuroraLAB no CasaOS configurado com serviço web, portas 80/8088 e página inicial.
- Nome e ícone próprios do portal, sem criar outro stack ou reiniciar aplicativos.

## [8.0.0] - 2026-10-18

- Removida a tela intermediária openGym; o botão abre diretamente o serviço.
- Redirecionamento pelo servidor, incluindo compatibilidade com o endereço antigo.
- Cache PWA não armazena o redirecionamento externo.

## [7.0.0] - 2026-10-18

- Removidos os atalhos Fitness, planos e exercícios da navegação.
- openGym usa botão com o mesmo estilo dos demais atalhos principais.
- Preferências antigas de atalhos recebem opções válidas; registros preservados.

## [6.0.0] - 2026-10-17

- openGym 1.4.1, interface e API em containers próprios e rede dedicada.
- Passkeys pelo domínio HTTPS da VPN; atalhos em português, monitoramento e backup dos dados.
- Fitness original preservado, sem migração automática nem envio de dados a IA.

## [5.0.0] - 2026-10-17

- Home Assistant Container 2026.10.2, imagem fixada por digest, porta 8123.
- Dados persistentes e backup consistente do SQLite, atalhos e monitoramento.
- Proxy HTTPS privado confiável somente pelo loopback.

## [4.0.0] - 2026-10-17

- CasaOS 0.4.15 na porta 81, com componentes oficiais fixados por SHA-256.
- Atalhos no portal, monitoramento e backup do estado/configuração CasaOS.
- Gerenciamento autorizado no Debian; Docker e Samba existentes preservados.

## 3.0.0 — 2026-10-17

- Bateria clicável, autonomia, saúde e ciclos no dashboard.
- Potência CPU/GPU, origem das leituras e indisponibilidade explícita.
- Histórico e energia observada, sem duplicar RAPL ou inventar medições da tomada.
- Simulador mensal com tarifa configurável e comparação de suspensão.
- Pop-up acessível de perfis e brilho, autenticado em container separado.
- Configurações persistidas, limites validados e retorno em falha.
- Suspensão bloqueada até teste físico do RTC; rede, USB e drivers preservados.
- Cache da PWA atualizado e nove testes Linux de sensores e controles.

## 2.0.0 — 2026-10-17

### Processo de atualização

- Guia ATUALIZACAO.md com backup, validação, implantação, retorno, Pull Request para main e incremento de versão da release oficial.

### Ambiente completo AuroraServer

- Novo `compose.server.yaml` com Nginx, PHP-FPM, OctoPrint, Samba, monitoramento, backups, Tailscale e Cockpit em serviços separados.
- Câmera USB opcional em contêiner próprio e arquivo adicional para impressora USB.
- OctoPrint 1.11.8 com Python 3.12, supervisor s6-overlay 3.2.3.2 e 12 plugins fixados por commit e SHA-256.
- Correção de temporizador no Power Failure Recovery e identificação de versão do Cost Estimation. HomeAssistant permanece desativado até configurar MQTT e compatibilidade.
- Monitoramento do host, histórico e descoberta da rede, integrados ao dashboard existente.
- Backups locais a cada 24 horas, snapshots SQLite consistentes, verificação de integridade e SHA-256.
- Preparação de diretórios, exemplo de ambiente e instruções de instalação, migração e operação.

### Compatibilidade

- Preservados interface, identidade visual, PWA, funcionalidades Fitness, contrato `/fitness-api`, migrations e modelo SQLite.
- `compose.yaml` continua oferecendo o pacote portátil original de dois serviços.
- Dados pessoais, bancos, credenciais, identidade VPN e backups não integram a release.
- O ambiente completo é destinado a Linux amd64; câmera e impressora exigem dispositivos conectados. O pacote portátil mantém os requisitos anteriores.

### Validação e limites

- Implantação validada em Debian 13 amd64, incluindo API Fitness, OctoPrint e proxies HTTP.
- Suíte Fitness usa bancos temporários; restauração da instalação existente foi conferida separadamente.
- Backups automáticos permanecem no mesmo disco; cópia externa deve ser configurada pelo administrador.
- Não há autenticação no portal/Fitness. Use rede confiável ou VPN; não exponha essas portas diretamente à internet.

## 1.0.0

Distribuição portátil original do portal e Fitness, com Nginx, PHP-FPM e SQLite.


## 19.0.0 — Gráficos de progresso, tempo e calorias no openGym

- Gráfico de progresso existente também na página inicial; tempo de exercício e calorias Garmin nas duas páginas, com filtros de período, totais por dia, cobertura e tabela acessível.
- Frontend reconstruído de fonte upstream fixada, com patch reproduzível, tema e cache PWA preservados.
- Calorias válidas nos novos resumos Garmin; enriquecimento das calorias ausentes no histórico com controle de revisão, preservando edições e exclusões. Dados ausentes não são estimados nem tratados como zero.


## 20.0.0 — Fundo e organização do openGym

- Imagem fornecida pelo titular como fundo, com tratamento de contraste por tema e cache offline.
- Painéis independentes no Início, reorganizados por arraste, toque, teclado ou botões. Preferência sincronizada por perfil e restauração da ordem padrão.
- Controles de treino preservados; organização somente no modo dedicado. Nenhuma alteração nos treinos, calorias ou agenda Garmin.


## 21.0.0 — Sincronização dos últimos 5 treinos Garmin

- Janela automática ampliada para os 5 treinos mais recentes, mantendo consulta a cada hora, autorização existente, calorias e proteção contra duplicatas/exclusões.
- Validação integral do lote antes da gravação e envio das novas atividades em ordem cronológica.
