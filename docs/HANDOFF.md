# Passagem de trabalho

[Arquivo de novembro de 2026](handoff/2026-11.md)

## 09/12/2026 — Fechamento da AUR-053

- CI aprovada em `d2d492f` e integrada à `main`. O pacote implantou somente o `magicmirror` após a restauração isolada do backup `auroralab-data-20261209-175159.tar.gz`. O Mirror voltou saudável e serviu a versão 6.0.2. O servidor confirmou o redirecionamento ao login único e Rafael já havia validado o atalho com a mesma correção.
- [Release Aurora LAB 6.0.2](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.0.2) publicada como a mais recente.

## 07/12/2026 — Acesso ao Home Assistant pelo Mirror

- Rafael confirmou que o atalho voltou a abrir o Home Assistant após a correção do erro 403. No Mirror, contas com a permissão usam o login único e as demais seguem para a tela de login do Home Assistant. A correção está ativa na instalação 6.0.1.

## 06/12/2026 — Aurora LAB 6.0.1

- OpenAI Codex implantou os atalhos do Mirror e o link do rodapé para o GitHub oficial. O teste de DOM confirmou os destinos e a versão. Em produção, o Compose passou na validação, o MagicMirror voltou saudável e o módulo servido confirmou o link e a versão 6.0.1. A tag de publicação é `aurora-6.0.1`.

## 28/11/2026 — Capturas e apresentação da 5.4

- AUR-028 concluída. MagicMirror demonstrativo com itens em sete dias, quatro fontes, excedentes, sete barras de exercício e três manchetes fictícias. Monitor com histórico sintético de CPU, RAM e temperatura, zero alertas ativos e uma recuperação de exemplo.
- As capturas usam faixa externa de demonstração. Conferidas as imagens, ausência de dados pessoais e metadados EXIF, limites de arquivo e as oito páginas do PDF. Os três links do PDF e do PPTX foram conferidos.
- Somente o PDF integra a publicação. A fonte editável e os recortes permanecem locais e são ignorados pelo Git. A versão técnica mudou para 5.4.0, sem mudança nos serviços.

## 28/11/2026 — Retirada do Jarvis e melhorias do projeto

- **Agente responsável** — Claude Code. Somente planejamento.
- **Tarefas** — AUR-029 a AUR-036 registradas como **Pendente** para o OpenAI Codex.
  - **Release 5.5:** retirar o Jarvis e fazer a cópia de backup fora do servidor.
  - **Release 5.6:** testes automáticos e script de implantação.
  - **Demais:** avisos ntfy, Fitness legado, documentação e dependências.
- **Decisões pendentes do usuário**
  - Dados do Jarvis: opção a, b ou c (AUR-029).
  - Destino e guarda da chave do backup externo (AUR-030).
  - ntfy autohospedado ou ntfy.sh (AUR-033).
  - Confirmação de que o Fitness legado não é usado (AUR-034).
- **Referência** — [Aurora LAB — Retirada do Jarvis e melhorias propostas](https://claude.ai/artifact/45FVCP8YfrsUgXHe4uJZPA).
- **Arquivos alterados** — `docs/TASKS.md` e `docs/HANDOFF.md`.

### Execução da 6.0

- OpenAI Codex assumiu a AUR-045 após o pedido para executar o plano completo. Serão usadas as opções recomendadas D1(a) a D4(a). Os arquivos previstos para a primeira etapa são os registros de operação, a configuração Compose do OpenCloud e seu guia de implantação.
- A linha de base por SSH confirmou 5.9.1, 198 MiB em `data/prints`, 4 KiB alocados na biblioteca do Manyfold, nenhuma sessão no compartilhamento Samba durante a consulta e nenhuma imagem local com tag `6.0.0`. As portas 8123 e 9200 estavam livres. O Tailscale ainda publicava 3214 e 7777.
- OpenCloud 9.1.1 e Home Assistant Container 2026.12.0 foram ensaiados sem rede, fixados por digest e ativados por pacote depois de backups com restauração isolada. Ambos estão saudáveis no Tailscale (9200 e 8123). O Home Assistant aguarda criação da conta de proprietário antes de conectar o SSO, o ntfy e o calendário.
- A migração por WebDAV copiou e verificou **109 arquivos** de `Prints`, totalizando 207.127.084 bytes. Foi criada a pasta de destino do Manyfold. A biblioteca original tinha zero arquivos. O Samba aguarda conferência do usuário antes da retirada.
- Foram verificados os arquivos de retorno do Manyfold e do Samba com `tar --compare` e SHA-256. Os dois serviços antigos seguem disponíveis. O Home Assistant 2026.12.0 havia revertido a configuração de proxy não promovida após cinco minutos. A configuração estável foi corrigida com confiança apenas no gateway local e o acesso Tailscale ao assistente inicial retornou HTTP 200.
- O implantador agora aceita `--bootstrap-overlay` para um serviço novo em projeto isolado. Passaram 13 testes do implantador, incluindo o retorno após falha, e ambos os pacotes de instalação passaram na checagem de saúde.
- O login web do OpenCloud retornava uma sessão que o contêiner não conseguia validar, pois a rede Docker não alcançava a rota Serve para consultar o emissor. O encaminhamento TCP ficou restrito à interface da rede Docker dedicada e preserva a validação TLS do host canônico. De dentro do contêiner, a descoberta OIDC e a leitura das chaves de assinatura passaram. A conferência do login e da pasta pelo usuário continua pendente.
- Rafael confirmou que o acesso ao OpenCloud funcionou. A segunda conferência WebDAV confirmou os 109 arquivos, e o Samba foi desligado e retirado do Compose ativo. O backup do OpenCloud passou na restauração isolada com atributos estendidos e ACLs, e o agendamento diário do snapshot está ativo. Os dados originais e o arquivo de retorno foram preservados.
- Manyfold e seu Redis foram desligados após o arquivo final conferido por SHA-256. O Compose, o monitor, o gateway e o backup ativos foram atualizados. A URL antiga retorna HTTP 410, os grants antigos foram removidos e o arquivo de retorno foi preservado. As rotas Tailscale 3214 e 7777 foram desativadas.
- O Home Assistant tem proprietário nativo e calendário local **Agenda Aurora**. Seu SQLite voltou no backup restaurado junto ao snapshot do OpenCloud. A integração ntfy usa tópico e credencial próprios em uma rede interna dedicada. O envio de teste retornou sucesso; a confirmação no celular continua pendente.
- Rafael confirmou que abriu a **Agenda Aurora** no Home Assistant. A fonte Home Assistant no MagicMirror foi validada para os dois perfis individuais selecionados e rejeitada para um perfil de fora da lista. O Home Assistant também importou o feed privado do perfil de Rafael. O feed consulta as permissões centrais a cada acesso e exclui eventos vindos do Home Assistant para evitar que retornem ao calendário de origem.
- Rafael confirmou no celular o recebimento da notificação de teste do Home Assistant no tópico ntfy dedicado. Os contêineres antigos do Samba, Manyfold e Redis e as redes vazias do Manyfold foram removidos. Os volumes, arquivos de retorno e imagens legadas foram mantidos.
- O navegador pode usar o login único do Aurora pela porta 8124, e a porta 8123 segue para o login nativo e o Companion. O teste confirmou que uma sessão Aurora válida abre o Home Assistant sem uma segunda senha e obtém acesso autenticado ao calendário. Sem sessão Aurora, o gateway exige login.

## 28/11/2026 — Automação dos testes

- OpenAI Codex assumiu a AUR-031. Arquivos previstos: workflow de CI, README e registros de tarefa.
- Workflow preparado no DEV com Python, Node, Compose e openGym no commit fixado. Cinco testes de métricas passaram. Os dois modelos Compose foram validados com valores sintéticos e sem resolver arquivos de ambiente dos serviços. Ainda falta executar o workflow no GitHub e registrar o tempo e o teste de falha.

## 28/11/2026 — Decisões sobre a próxima atualização

- O usuário escolheu arquivar o Jarvis e preservar os originais. O backup externo vai para o PC DEV via Tailscale, com a chave sob guarda do usuário. Os alertas usarão ntfy autohospedado. O Fitness legado segue em uso e sua retirada fica bloqueada.

## 28/11/2026 — Arquivamento do Jarvis

- Arquivo privado criado no Aurora Server em /var/backups/aurora-javis/archive.CubAFBX4/javis.tar.gz, com SHA-256 verificado e conteúdo comparado às origens pelo tar. Originais preservados conforme decisão do usuário. Nenhuma regra permanente de sudo criada. A retirada dos serviços e das integrações da AUR-029 permanece pendente.

## 28/11/2026 — Organização da documentação

- OpenAI Codex assumiu as mudanças de documentação da AUR-035. O usuário autorizou a retirada do Fitness legado na AUR-034.
- AUR-035 concluída no DEV. As 31 notas estão em docs/releases, o histórico anterior à 5.4 em docs/handoff/2026-11.md e o README descreve os recursos atuais. Foram verificados 219 links relativos e o diff. O HANDOFF principal tem cerca de 3 KB.

## 28/11/2026 — Preparação da retirada do Fitness legado

- OpenAI Codex assumiu backup.py, restore_check.py e test_operations.py para separar a validação do backup da presença do Fitness.
- O backup agora grava se a instalação usa Fitness. Backups antigos continuam exigindo o banco legado. Python compilou os dois módulos e os nove testes de operações passaram em diretório temporário com dados sintéticos. A retirada das rotas e dos serviços, o arquivo dos dados do Fitness e a validação em produção ainda estão pendentes. A configuração ativa segue exigindo o banco do Fitness.

- Continuidade da AUR-034: OpenAI Codex assume Compose do servidor, Nginx, cache do portal e testes. O modo portátil ainda usa o Fitness.
- Retirada do Fitness preparada no perfil servidor: Compose sem PHP, Nginx redireciona páginas para openGym e responde 404 na API antiga, Monitor mantém o endpoint de backup. O modo portátil continua disponível. Compose dos dois perfis e 17 testes de Nginx, cache e operações passaram em DEV/staging. Produção segue 5.4.0. O sudo não interativo requer autenticação para arquivar o Fitness e aplicar a configuração.

## 28/11/2026 — Publicação na rafael

- CI validada no GitHub Actions em 254333a, com os jobs server e opengym aprovados em cerca de 31 segundos. As execuções anteriores detectaram falhas de fixtures e de parâmetros das checagens. O workflow passou após as correções.
- A documentação reorganizada e a retirada do Fitness preparada no DEV estão publicadas na rafael em 272942d. Produção permanece em 5.4.0. A integração à main e a release 5.5 aguardam as demais mudanças e a validação em produção.

- Arquivamento do Fitness confirmado em produção pelo usuário. A cópia passou na checagem do SQLite e do SHA-256. Pacote de retirada preparado, com verificação da base e retorno automático. A execução v3 adaptou a configuração Nginx usada pelo SSO e concluiu a retirada em produção. Portal e backup ficaram saudáveis, a API legada retornou 404, a página antiga redirecionou para o openGym e a nova restauração isolada passou. O PHP foi parado e preservado para retorno, assim como os dados originais. Uma checagem após a execução confirmou a configuração ativa e o redirecionamento HTTPS do portal. A versão registrada segue 5.4.0, com a AUR-034 aplicada separadamente.

## 28/11/2026 — Retirada dos atalhos do Jarvis

- OpenAI Codex assumiu a AUR-029 no DEV. Arquivos previstos: navegação do portal, MagicMirror, configuração de atalhos, rotas web e testes.
- Atalhos removidos do portal e MagicMirror, com descarte somente da chave legada nas preferências antigas. A rota do portal retorna 404 na configuração-base. Sintaxe e checagens JavaScript passaram. Faltam a retirada do gateway SSO, do overlay Compose e dos contêineres, além da validação do backup em produção.

- Continuidade da AUR-029: OpenAI Codex assume autenticação, geração do gateway, porta externa do Compose e testes dessa etapa.
- Conector e listener externo do Jarvis retirados do código de SSO. O gateway antigo recebe rejeição explícita se ainda enviar o cabeçalho legado. Compose sem o overlay do Jarvis, 37 testes de autenticação e renderização do gateway passaram em staging. Faltam retirar o overlay instalado e rever a configuração gerada no servidor, recriar os serviços afetados e confirmar a restauração pós-mudança.
- O overlay e os componentes executáveis do Jarvis foram retirados do Git ativo. O guia anterior fica como histórico. Backups novos deixam de incluir a coleta específica do Jarvis. O verificador ainda aceita e confere backups antigos com o módulo. O modelo Compose com os overlays restantes foi validado.

- Pré-teste do Jarvis em produção confirmado: arquivo íntegro, oito serviços ativos, patch aplicável e retirada do Fitness presente no SSO. A implantação v2 preservou os modos dos arquivos e as imagens anteriores, recriou os sete serviços com sucesso, parou os oito contêineres do Jarvis e aprovou uma nova restauração isolada. Checagem independente no gateway: login HTTP 200, /javis e /javis/ HTTP 404. Os dados originais e os contêineres parados foram preservados para retorno. A limpeza posterior removeu os oito contêineres parados e as 14 imagens locais do Jarvis após conferir o SHA-256 do arquivo. Os dados originais e o arquivo de segurança foram preservados. Após a limpeza, o login respondeu HTTP 200 e /javis respondeu HTTP 404. AUR-029 concluída. O titular confirmou a revogação da chave Gemini do Jarvis no Google AI Studio.

## 28/11/2026 — Primeira restauração do backup externo

- AUR-030 em andamento. O backup de 28/11 às 21h15 (horário de São Paulo) foi criptografado com age no Aurora Server e transferido ao PC pelo Tailscale. A cópia tem 218.083.116 bytes. O SHA-256 após descriptografia coincidiu com o do servidor. restore_check.py aprovou a restauração isolada de 536 arquivos e 6 bancos SQLite. A chave privada ficou na conta Windows do usuário. Faltam agendamento, retenção e estado no Monitor.

- Cópia externa recorrente preparada no DEV. Teste de retenção com 600 datas aprovou as três janelas. A tarefa Windows foi registrada. O patch do Monitor se aplica à instalação atual e o pacote de ativação do timer aguarda execução administrativa no servidor.

- AUR-030 em produção. O timer está ativo e habilitado. A tarefa Windows terminou com código 0, enviou comprovante e validou a restauração mensal de 536 arquivos e 6 bancos SQLite. O servidor processou o comprovante às 22h00, com código 0. O Monitor foi recriado saudável e o login respondeu HTTP 200. A conferência visual do card depende de uma sessão autenticada.

## 28/11/2026 — Exclusão definitiva do Fitness legado

- **Agente responsável** — Claude Code. Somente planejamento.
- **Decisão do usuário** — O usuário confirmou que não usa mais o Fitness legado e autorizou excluir o código.
- **Tarefa** — AUR-037 registrada como **Pendente** para o OpenAI Codex. Ela tira do repositório o `backend/` PHP, as páginas `site/fitness*`, o PHP do modo portátil e as referências restantes. Os redirecionamentos de produção e a leitura de backups antigos são preservados.
- **Decisão que falta** — Retirar o modo portátil por completo (recomendado) ou mantê-lo só com o portal estático.
- **Arquivos alterados** — `docs/TASKS.md` e `docs/HANDOFF.md`.

## 28/11/2026 — Fechamento da CI

- AUR-031 concluída pelo OpenAI Codex. A CI da branch rafael terminou verde em 28 segundos no commit f3a23bc (execução 46209304823). O README já contém o selo. A falha proposital descartável retornou código 1 com unittest discover, o runner usado pelo workflow. A falha anterior no GitHub (execução 46200043403) confirmou a sinalização vermelha. A falha proposital ficou apenas no teste local. Arquivos atualizados: TASKS.md e HANDOFF.md.

- OpenAI Codex assumiu a AUR-032 no DEV. Arquivos previstos: scripts de implantação, testes com Docker simulado e guia de atualização.

- AUR-032 concluída no DEV. O script exige checkout limpo, Compose válido e serviços com healthcheck. Aguarda backup e restauração isolada, preserva imagens anteriores e usa o healthcheck declarado pelo contêiner. Quatro testes com Docker simulado passaram (sucesso, falha de saúde, falha de build, simulação e checkout sujo). A suíte foi incluída na CI e o guia de atualização foi atualizado. Nenhuma implantação de produção foi executada.

- OpenAI Codex iniciou a AUR-036 no DEV. Arquivos previstos: gerador do relatório, workflow mensal e primeiro relatório com as fontes upstream.

- Primeiro [relatório de dependências](dependencias/2026-11-29.md) gerado em 29/11/2026. Fontes: releases e avisos dos projetos no GitHub, digest dos canais do Docker Hub, locks npm upstream nos commits fixados e Trivy 0.76.2. A varredura produziu 12 relatórios de imagens Linux amd64 e 2 de locks npm. Mealie v3.31.0 e Actual v26.11.0 estão disponíveis. O workflow mensal foi publicado na main. A primeira execução no GitHub terminou com sucesso e publicou o artefato dependencies-report. Execução 46269987276. AUR-036 concluída.

## 30/11/2026 — Avisos ntfy

- OpenAI Codex iniciou a AUR-033. Arquivos previstos nesta etapa: overlay do ntfy, publicador do Monitor e testes de entrega.

- O overlay ntfy foi preparado com imagem fixada por digest, acesso negado por padrão e publicador restrito ao loopback. O Monitor usa tópico e token do arquivo privado. Passaram 4 testes do ntfy e 9 testes de operações, além da validação do Compose. Faltam rota de assinatura no celular, botão de teste autenticado e validação em produção.

- O Monitor ganhou botão de envio de teste. A rota da autenticação exige administrador, CSRF válido e origem exata. O teste HTTP específico confirmou as recusas e o retorno 503 quando o ntfy está ausente. A composição completa com o overlay foi validada. Falta configurar o acesso privado do aplicativo ntfy, os tokens de leitura e escrita e confirmar o recebimento no celular.

- A imagem ntfy foi executada no DEV com dados sintéticos. A publicação por token e a leitura autenticada retornaram HTTP 200. A leitura anônima e a tentativa de escrita do leitor retornaram HTTP 403. O pacote de implantação foi enviado ao servidor, validado por SHA-256 e teve o patch testado contra os arquivos ativos. A ativação aguarda sudo e a senha do leitor no terminal. A confirmação no telefone ainda está pendente.

## 30/11/2026 — Fitness legado

- O usuário confirmou o portal portátil estático sem PHP. OpenAI Codex assumiu a retirada no DEV. Arquivos previstos: perfil portátil, backend, ativos do Fitness, cache PWA, preparação do servidor, testes e guias.

- AUR-037 no DEV: PHP-FPM, backend e ativos exclusivos foram retirados. O portátil inicia apenas Nginx. Ensaio Docker descartável verificou HTTP 200 no portal e ativos e HTTP 404 nas duas rotas legadas testadas. Os redirecionamentos do perfil servidor, o endpoint de estado do backup e o verificador de backups históricos continuam disponíveis. Passaram as checagens PWA e 21 testes de operações, Nginx e ntfy, além de 38 testes de autenticação. Pendentes a CI do GitHub e a validação da versão em produção.

- O ntfy foi instalado no Aurora Server. A publicação privada funcionou na instalação, o Tailscale Serve registrou 8446 para 127.0.0.1:9086, e a checagem HTTPS feita a partir do PC retornou 200. O login Aurora também retornou 200. Falta confirmar o recebimento real no celular para concluir a AUR-033.

- AUR-033 concluída em produção. O usuário confirmou por captura no iPhone, em 30/11/2026, o recebimento de avisos de teste no aplicativo ntfy. O usuário também confirmou o recebimento com o iPhone bloqueado. O código e o fechamento aguardam publicação no GitHub.

- Publicação conjunta autorizada pelo usuário. A AUR-037 permanece em andamento até a verificação do portal e do backup após a atualização dos arquivos no servidor.

- Atualização final concluída em 30/11/2026. A CI 46555299133 passou e o código foi publicado na main. O usuário confirmou a conclusão do instalador, que exige novo backup e restauração isolada aprovados. A checagem SSH confirmou ferramentas instaladas e iguais ao pacote, portal e arquivos atualizados, página antiga ausente, ntfy saudável e timer externo ativo. AUR-037 concluída. O servidor registra 5.5.0.

## 30/11/2026 — Pontos de conferência após a 5.6

- **Agente responsável** — Claude Code. Somente planejamento.
- **Verificado** — Release `aurora-5.6.0` publicada como Latest. `main` em `39f1c41` e `rafael` em `4e5d0e1`. AUR-001 a AUR-037 concluídas.
- **Tarefa** — AUR-038 registrada como **Pendente** para o OpenAI Codex, com dois pontos:
  - conferir por que o servidor registra 5.5.0 e alinhar à 5.6.0;
  - atualizar o Mealie (v3.29.0 → v3.31.0) e o Actual (26.10.0 → 26.11.0) pelo `deploy.sh`, conforme o relatório de dependências de 29/11.
- **Arquivos alterados** — `docs/TASKS.md` e `docs/HANDOFF.md`.

- OpenAI Codex assumiu a AUR-038. O VERSION lido por SSH já é 5.6.0. /srv/auroralab é uma instalação por cópia, sem checkout Git. A sessão remota sem senha não pode consultar imagens dos contêineres. Arquivos previstos: referências Compose, lock de imagens e adaptadores SSO.
- Em DEV, as duas imagens SSO foram compiladas pelos digests revisados. O Actual aceitou login com cabeçalho após inicialização sintética. O Mealie devolveu sessão para identidade sintética e expôs a refeição recém-criada no endpoint que o Mirror usa. Os 10 testes da agenda, os 6 testes do lock e os 5 testes do adaptador Actual passaram. A composição foi validada com configuração de exemplo.
- Mealie 3.30 importa os prompts antes configurados por OPENAI_CUSTOM_PROMPT_DIR e passa a rejeitar DB_ENGINE inválido. O Mealie 3.31 migra cookTime para performTime na API e apresenta ajustes de limite de upload, expiração de redefinição de senha e esquemas Apprise. O Actual 26.11 exige revisão da lista de permissão de pontes SimpleFIN privadas quando usadas. O endpoint de refeições usado pelo Mirror passou com os novos binários. [Mealie 3.30](https://github.com/mealie-recipes/mealie/releases/tag/v3.30.0) · [Mealie 3.31](https://github.com/mealie-recipes/mealie/releases/tag/v3.31.0) · [Actual 26.11](https://actualbudget.org/blog/release-26.11.0/)
- O relatório de 30/11 compara os avisos com o de 29/11. Produção continua registrando 5.6.0. A sessão SSH automatizada não tem sudo e a instalação por cópia não atende ao requisito de checkout do deploy.sh. Como há migração de dados, um retorno em produção deve preservar e restaurar os dados pré-migração junto com as imagens. CI do candidato, backup de produção, implantação e publicação seguem abertos.

- Preparado e conferido no Aurora Server o pacote de implantação para a instalação por cópia. O instalador reutiliza a verificação de backup e restauração do deploy.sh, preserva as imagens, para os dois aplicativos antes de copiar seus dados e grava VERSION só após os healthchecks. A simulação em diretórios descartáveis confirmou a restauração dos dados e das configurações após falha de inicialização. Execução real depende de sudo no servidor.

- **Produção 5.7.0** — Rafael confirmou a execução do instalador. A conferência por SSH confirmou VERSION 5.7.0 e os nove SHA-256 do pacote implantado. O instalador só grava o VERSION após os healthchecks do Mealie e do Actual. Portal, Mealie e Actual responderam com redirecionamento para o login central. A sessão SSH segue sem sudo para uma segunda leitura do estado dos contêineres. Os testes de login e refeições com dados sintéticos foram feitos em DEV. [CI da 5.7](https://github.com/marlima10/aurora-lab/actions/runs/46560339684)

- Rafael confirmou que a refeição do Mealie apareceu na agenda do MagicMirror em produção. A release aurora-5.7.0 foi publicada a partir da main. Rafael também confirmou o acesso ao Mealie e ao Actual após o login central em produção. AUR-038 concluída.

- AUR-032 ganhou modo por pacote para a instalação do Aurora Server sem Git. A simulação com o pacote 5.7 e os contêineres reais passou. Em diretórios descartáveis, foram exercitados implantação e retorno de dados e configurações após falha de saúde. O manifesto com hash incorreto foi rejeitado.

- **AUR-039, candidata 5.8 em DEV.** Actual 26.12.0 com digest fixado e adaptador atualizado. Build, cinco verificações do adaptador, seis testes do lock, Compose completo e login na imagem isolada com dados sintéticos passaram. Implantação real, confirmação do login em produção e publicação estão abertas.

- **AUR-039 concluída.** A 5.8.0 foi implantada por pacote após backup e restauração isolada. O Actual 26.12.0 passou no healthcheck e Rafael confirmou o acesso pelo portal em produção. [Release 5.8](https://github.com/marlima10/aurora-lab/releases/tag/aurora-5.8.0)

## 01/12/2026 — Testes do modo por pacote

- **Agente responsável** — Claude Code. Somente planejamento.
- **Verificado** — Release `aurora-5.8.0` publicada e `rafael`/`main` em `d6822d8`. Os 4 testes do `deploy` passam em Python 3.13. Com o Python 3.10 da VM do DEV, eles falham por `enterContext`. Nenhum teste cobre `--package`.
- **Tarefa** — AUR-040 registrada como **Pendente** para o OpenAI Codex: cenários de sucesso, hash errado, arquivo divergente, caminho proibido, falha de saúde com retorno, simulação e argumentos, mais a documentação da exigência de Python 3.11 e da regra do `sudo`.
- **Arquivos alterados** — `docs/TASKS.md` e `docs/HANDOFF.md`.

- **Implementação da AUR-040** — O OpenAI Codex acrescentou oito testes do modo por pacote ao Docker simulado, totalizando 12 testes do deploy em Python 3.12. Uma mutação descartável que ignorava o hash do manifesto provocou a falha esperada. O guia registra Python 3.11 como mínimo e descreve as conferências quando a sessão SSH não tem sudo. O sudo por SSH está disponível quando autorizado. Nenhuma mudança no script de produção.

- **04/12/2026 — Escopo da 5.9.** Rafael incluiu a recuperação do backup externo, o ajuste das permissões na raiz de produção e a atualização dos oito componentes inventariados. AUR-041 a AUR-043 registradas como pendentes.

- **AUR-041 a AUR-043 em execução.** A raiz de produção passou de modo 777 para 755, sem mudança recursiva. Os volumes graváveis declarados pelos contêineres estão em subdiretórios distintos. Compose validado e serviços mantidos ativos. No PC, o Python do agendamento foi substituído por Python 3.13.17 independente do Codex. A recepção ganhou transferência retomável e a restauração da cópia mais recente está em validação.

- **5.9 em preparação.** Os digests foram conferidos. O patch do openGym foi reaplicado sobre 1.4.6 preservando os painéis Aurora e as mudanças de acessibilidade e estatísticas do upstream. Build do frontend e da API, testes Vitest no build isolado, verificação do Compose e login e refeições do Mealie 3.32.0 passaram. O Docker Engine 29.10.1 está disponível no APT, com os pacotes baixados. A produção ainda está na 5.8.0 enquanto o backup externo completo está em transferência.

- **Implantação 5.9.** A cópia externa de 30/11 foi recuperada no PC e seis bancos SQLite passaram na verificação isolada. A transferência nova usa SFTP retomável e o script do agendamento usa o Python 3.13.17 instalado no PC. Os oito componentes foram atualizados após um backup local novo com restauração isolada. Portainer, Docker e Tailscale tiveram cópias de retorno dedicadas. A conexão SSH voltou após a troca de Tailscale e o reinício do Docker. AUR-041 segue aberta até conferir o recibo e a restauração da cópia nova.

- **AUR-041 concluída.** O PC retomou o download por SFTP e recuperou a cópia criptografada de 03/12, com 218.164.984 bytes. A restauração isolada confirmou 530 arquivos e seis SQLite. O servidor aceitou o recibo de 04/12. O primeiro backup após o reinício do Docker falhou enquanto o Manyfold inicializava. Um novo backup executado após o healthcheck passou na restauração local, e o serviço externo processou o recibo. A 5.9.0 está em produção e publicada.

- **05/12/2026 — AUR-044 em DEV.** Telas Família e Individual, filtro de compartilhamento na API do Mirror, conta de tablet limitada no login central e testes de privacidade com contas sintéticas. Falta configurar as contas reais, implantar e validar no tablet físico.

- O teste integrado com dois familiares e um tablet sintético confirmou a comunicação pelo HTTP entre auth e mirror-api. Foram verificados o compromisso privado, a exibição como Ocupado, o compromisso da casa, a revogação, a recusa de escrita no tablet e a recusa de alteração por outro familiar. O teste revelou e corrigiu uma divergência no formato da consulta de agenda. 39 testes do Mirror e 39 testes do auth passaram no Linux.

- O teste HTTP integrado passou a fazer parte da suíte descoberta pela CI. Ele sobe auth e mirror-api locais com dados sintéticos e verifica proteção da conta do tablet, isolamento e revogação. A suíte do Mirror passou com 40 testes. A ativação continua aguardando a lista de contas reais.

- **05/12/2026 — Login por usuário e senha.** Rafael pediu retirar e-mail e gerador de chaves. O login e o cadastro usam nomes de usuário; o scrypt protege as senhas e a migração mantém os IDs internos. A configuração Família usa nomes de usuário. A ativação depende de definir a senha inicial de aurora em terminal interativo e configurar os usuários reais.

- **05/12/2026 — AUR-044 concluída na 5.9.1.** O login usa nome de usuário e senha. Os perfis individuais têm contas separadas no OpenGym e consultam o mesmo cardápio do Mealie. As contas de tablet só acessam o painel Família. As consultas autenticadas em produção confirmaram o isolamento e o acesso ao painel. Passaram 39 testes de autenticação, 42 do Mirror e o teste da interface administrativa. A seleção por pessoa e o somatório foram testados com treinos sintéticos. Rafael confirmou a conferência no tablet físico, incluindo Hoje, Semana e Todos (somatório).

## 05/12/2026 — Planejamento da Release 6.0

- **Agente responsável** — Claude Code. Somente planejamento.
- **Pedido do usuário** — Remover o Manyfold e o Samba, migrar os backups do Samba para uma pasta no OpenCloud, instalar o Home Assistant com integração de calendário e instalar o OpenCloud como gerenciador de arquivos.
- **Tarefas** — AUR-045 a AUR-051 registradas como **Pendente** para o OpenAI Codex, com requisitos e aceite no TASKS.md. É a versão seguinte à 5.9.1: `aurora-6.0.0`.
- **Pesquisa (05/12/2026)**
  - OpenCloud: Production 9.1.x, com a v9.1.1 de 17/11/2026 como mais recente. Autentica só por OIDC (IdP interno ou externo). Armazenamento PosixFS.
  - Home Assistant: série 2026.12. API REST de calendários, Remote Calendar (.ics) e integração oficial ntfy.
  - Fontes no TASKS.md.
- **Decisões pendentes do usuário** — D1 (login do OpenCloud), D2 (o que vai para o OpenCloud; os backups do sistema contêm segredos), D3 (app Companion do HA) e D4 (modelos do Manyfold). As recomendações estão no TASKS.md.
- **Arquivos alterados** — `docs/TASKS.md` e `docs/HANDOFF.md`.

- A conferência final confirmou o login único e os dois calendários no navegador. Eventos temporários passaram nos dois sentidos e foram removidos. Os links de OpenCloud e Home Assistant estão visíveis na página inicial.

## 09/12/2026 — Preparação da 6.0.2 e diagnóstico pós-6.0

- **Agente responsável** — Claude Code, com autorização do usuário para preparar a 6.0.2 e o diagnóstico.
- **AUR-053** — A correção `cd3b5a3` (atalho do Home Assistant no Mirror) estava em produção desde 07/12 sem uma versão própria. Foram preparados `VERSION` 6.0.2, a tag da imagem `magicmirror` 6.0.2, o CHANGELOG, `RELEASE-6.0.2.md` e o CONTEXT. Falta com o Codex: CI, commit, merge, implantação por pacote e release `aurora-6.0.2`.
- **AUR-054** — Diagnóstico somente leitura a ser rodado pelo usuário. O Claude Code vai analisar e planejar a Release 6.1 de segurança.
- **Arquivos alterados** — `VERSION`, `compose.mirror.yaml`, `docs/CHANGELOG.md`, `docs/CONTEXT.md`, `docs/releases/RELEASE-6.0.2.md`, `docs/TASKS.md` e `docs/HANDOFF.md`.

## 09/12/2026 — Diagnóstico pós-6.0 e plano da 6.1

- **Agente responsável** — Claude Code. Somente análise e planejamento.
- **AUR-054 concluída** — Diagnóstico de 09/12 às 14:48 comparado com o de 01/12.
  - **Resolvidos:** energia na tomada, raiz 755, Samba, Manyfold e Javis fora das portas, e swap zerado.
  - **Continuam:** Portainer em `0.0.0.0`, nenhum firewall, 107 pacotes pendentes (30 de segurança), `sudo` sem senha, root por SSH, interface gráfica e só Wi-Fi.
  - **Pioraram:** imagens (115, 24 GB), cache de build (35,8 GB) e disco (74 → 89 GB). Os containers de teste voltaram em 04/12.
  - **Novos:** OpenCloud e HA fora do `COMPOSE_FILE`, tags avulsas, scripts de implantação fora do `deploy.sh` e reinício sem desligamento registrado em 06/12.
- **Tarefas** — AUR-055 a AUR-063 (Release 6.1) registradas como **Pendente** para o OpenAI Codex. Decisões do usuário: D5 (Portainer), D6 (interface gráfica) e D7 (cabo de rede).
- **Arquivos alterados** — `docs/TASKS.md` e `docs/HANDOFF.md`.

## 09/12/2026 — Execução da 6.1

- Rafael autorizou as atualizações do Debian e o reinício necessário, escolheu manter a interface gráfica e confirmou que o Portainer deve ficar acessível somente pelo Tailscale. A dependência de acesso local e a possibilidade de cabeamento ainda não foram confirmadas.
- Diagnóstico em produção: a porta 9101 pertence ao Monitor, em rede do host. Os três contêineres de teste estão parados e sem política de reinício. O journal e o histórico de boots registram o encerramento ordenado do sistema às 17h10 em 06/12, antes da inicialização às 17h12.
- O Debian instalou 123 atualizações, sem remoções, e voltou com o kernel 6.12.121. A simulação do APT ficou sem atualizações pendentes. O `unattended-upgrades` aceita apenas Debian Security e o reinício automático está desativado. O aviso ntfy de reinício pendente tem timer próprio e foi testado com marcador simulado. O serviço ainda precisa de acesso ao arquivo privado do publicador para funcionar com um marcador real.
- Portainer 2.45.4 LTS permanece com a imagem fixada por digest. Os dados foram arquivados e verificados antes de trocar a publicação para loopback na porta 9443. A URL privada do Tailscale respondeu HTTP 200. A interface gráfica segue ativa.
- Firewall nftables ativo e persistente na interface Wi-Fi. A regra mantém SSH e portal HTTP para a LAN, mDNS e tráfego de retorno, e bloqueia as outras portas publicadas pelo Docker na LAN. Mirror, Home Assistant, OpenCloud e Portainer responderam pelo Tailscale. Falta a conferência de um cliente na LAN sem Tailscale. O SSH de Rafael foi conferido em uma segunda sessão após desativar root remoto e X11. A retirada do sudo irrestrito depende de validar a autenticação por senha.
- UPower ativo com aviso em 15%, crítico em 10% e desligamento em 8%. O código dos alertas do Monitor passou na simulação de desconexão, bateria baixa e recuperação e na CI de `569d2d0`. Falta implantar o Monitor por pacote e testar o recebimento físico.
- Os três contêineres de prévia foram arquivados e removidos. A limpeza conservadora do cache Docker recuperou 1,938 GB. As imagens, volumes e dados legados ainda precisam de inventário individual antes da retirada.
- OpenCloud e Home Assistant continuam em projetos Compose separados. Os dois responderam saudáveis em consultas explícitas por projeto. Não foi encontrado outro `tailscaled` gerenciado pelo host.
- Rafael confirmou o uso da porta 80 na rede local e validou a senha em uma sessão administrativa. O sudo geral sem senha foi retirado. Um segundo SSH confirmou o bloqueio de comandos genéricos e o acionamento autorizado da unidade de implantação, que permanece inativa sem pacote aprovado pelo administrador.
- O limite persistente do journal foi configurado em 500 MB depois de arquivar os registros antigos. A leitura do consumo total exige uma sessão administrativa.
- Rafael executou a correção da unidade do aviso de reinício. A unidade rodou com `ProtectSystem=strict`, saiu com estado 0 e o timer seguiu ativo. Não havia reinício pendente. O disparo foi testado anteriormente com marcador simulado. AUR-055 concluída.
- Preparada a migração por pacote do Monitor legado. O instalador verifica a coleta antes de substituir a imagem implícita. O contêiner novo exige imagem versionada e healthcheck. Os testes de implantação e de alertas passaram em Linux com dados sintéticos. A implantação ainda depende da aprovação administrativa do pacote.
- O pacote do Monitor passou na simulação administrativa e foi aprovado por Rafael. A implantação terminou com código 0, gravou `VERSION` 6.1.0 após o healthcheck e o Monitor respondeu HTTP 200. O teste físico do ntfy e a verificação pela LAN ainda estão abertos. A release do GitHub segue em preparação.
- Rafael confirmou por aparelho na rede Wi-Fi, com o Tailscale desligado, que o portal abre na porta 80. No teste com o carregador, recebeu no celular os avisos de funcionamento na bateria e de energia restabelecida. A CI da candidata em `c339af0` passou.
- Rafael executou a retirada reversível de `backend/`, `data/manyfold/`, `data/manyfold-redis/`, `data/samba/` e `data/fitness/`. O SHA-256 do arquivo foi validado e os originais estão em `/var/backups/aurora-legacy61.apeNvlRk`. Após a retirada, o Monitor e o OpenCloud responderam HTTP 200, e Mirror e Home Assistant encaminharam para a autenticação.
- A limpeza seletiva retirou as imagens inativas do Javis e do Manyfold e três volumes locais vazios. Sete imagens foram preservadas porque as referências consultadas em produção não correspondiam à seleção. Um volume órfão também foi preservado porque continha arquivos. O arquivo de retorno verificado está em `/var/backups/aurora-docker61.boHPxNCj`. O uso do disco caiu de 87 para 85 GiB nas leituras arredondadas.
- A segunda limpeza conferiu as tags e os digests exatos das sete imagens restantes da seleção. Nenhuma era referenciada por contêiner. Todas foram arquivadas, verificadas por SHA-256 e retiradas; os arquivos de retorno estão em `/var/backups/aurora-docker61-revisao.sfeNc247`. O disco segue perto de 86 GiB com os arquivos locais de recuperação.

## 14/12/2026 — Fechamento da AUR-059

- Rafael confirmou que o desligamento crítico por bateria baixa foi simulado. A simulação e os avisos de desconexão e retorno de energia no ntfy concluem a AUR-059. O procedimento obrigatório de implantação por pacote foi registrado no AGENTS.md como parte da AUR-062.
- A auditoria de 14/12 atribuiu 45 GiB a `/var/lib/containerd`, 6,2 GiB aos backups do Aurora LAB e 3,7 GiB a `/var/backups`. A restauração isolada de 13/12 passou e o relatório inclui Home Assistant e OpenCloud. A cópia verificada tinha 408,4 MiB.
- A limpeza de cache de build com filtro de sete dias terminou com código 0. O Docker informou 222,4 MB removidos, com o cache baixando de 33,86 para 33,64 GB. O disco continua em cerca de 89 GiB e o Monitor respondeu HTTP 200. A meta de espaço da AUR-061 continua pendente.
- A limpeza ampliada do cache encerrou com código 0 e removeu 19,78 GB de cache de build. O uso total do disco caiu de 89 para 73 GiB, e o Monitor respondeu HTTP 200. Restam cerca de 3 GiB para a meta da AUR-061.
- A rodada final removeu mais 8,557 GB de cache de build. O uso em disco caiu para 69.370.892.288 bytes (64,6 GiB), abaixo da meta de 70 GiB da AUR-061. O Monitor respondeu HTTP 200. Os demais critérios da limpeza, incluindo o inventário final de imagens e a destinação dos legados preservados, seguem registrados na tarefa.
- O inventário de fechamento confirmou aproximadamente 65 GiB em uso, 108 imagens, 23 contêineres (19 em execução) e um volume órfão com arquivos, preservado. Todos os três manifestos de retorno foram validados, e o Monitor respondeu HTTP 200. O instalador para os projetos separados passou em 18 testes Linux e na CI de `22898d4`, incluindo retorno após falha no Home Assistant.
- A simulação no Aurora Server passou para OpenCloud e Home Assistant. Os hashes do instalador e da consulta de status em produção correspondem ao Git. As imagens legadas em execução foram mantidas com suas referências para atualizações futuras.
- A CI de `79c79dc` passou, a `main` foi avançada até esse commit e a [release 6.1.0](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.1.0) foi publicada como a mais recente. AUR-063 concluída.

## 14/12/2026 — AUR-061 e AUR-062 em andamento

- **Responsável:** OpenAI Codex. **Etapa:** preparação no DEV do inventário integral, da documentação e da validação de retag sem troca de conteúdo.
- **Arquivos previstos nesta etapa:** `docs/HANDOFF.md`, `docs/TASKS.md`, `docs/AURORASERVER.md`, `docs/ATUALIZACAO.md` e o coletor de inventário em `scripts/`. Após o inventário e a aprovação, serão definidos os Compose, o instalador e os arquivos da Release 6.1.1 que precisarão mudar.
- **Produção:** aguarda autorização explícita antes do backup com restauração isolada e da coleta. Nenhum descarte ou retag foi aprovado. Rafael executa os comandos com sudo.
- **Inventário coletado após autorização de Rafael:** backup `auroralab-data-20261214-141741.tar.gz` e restauração isolada confirmados. Monitor HTTP 200, OpenCloud e Home Assistant saudáveis. Das 108 imagens, 22 são referenciadas por contêineres ativos ou parados, 13 foram propostas para retorno e 73 para arquivamento e retirada. O volume órfão contém `octoprint/config.yaml` (273 bytes) e os diretórios `octoprint/` e `plugins/`. A coleção de 68 entradas em `/var/backups` foi inventariada por nome, tamanho e data. As decisões de descarte, volume e retenção aguardam aprovação.
- Rafael autorizou a execução. A etapa de limpeza usará a lista exata das 73 imagens, arquivará o volume legado do OctoPrint e registrará cada remoção. Os scripts operacionais serão preparados em um estágio temporário e ficam fora dos arquivos versionados. O sudo continua a cargo de Rafael.
- **AUR-062, etapa DEV em andamento:** preparar retag por pacote com ID fixado e rollback de Compose. Arquivos previstos: `scripts/deploy.py`, `scripts/test_deploy.py` e `docs/ATUALIZACAO.md`. Os arquivos Compose por serviço serão preparados após os testes do instalador; ainda não há retag aplicada em produção.
- **Arquivos da candidata 6.1.1:** `compose.auth.yaml`, `compose.mirror.yaml`, `compose.opengym.yaml` e `compose.power.yaml` recebem tags padronizadas com ID preservado. `VERSION`, CHANGELOG, CONTEXT e notas acompanham a candidata. O pacote de cada serviço altera apenas sua própria referência no Compose.

## 14/12/2026 — Planejamento da Release 6.2 (Insights)

- **Agente responsável** — Claude Code. Somente planejamento.
- **Pedido do usuário** — Página de relatórios de treino **Insights**, com ícone aberto e visível para todos no Mirror. O primeiro relatório é o Wrapped 2026, com dados reais do Garmin, conforme o prompt do usuário registrado no TASKS.md.
- **Adaptação** — A chave da API pessoal Garmin já fica no servidor, guardada pelo conector `opengym-garmin`, e não no cofre do computador. Toda leitura é feita no servidor, somente leitura, e só agregados chegam à página. As regras de cálculo, formato, privacidade e visual do prompt viraram critérios de aceite.
- **Pesquisa** — Fontes públicas indicam que a API pessoal oficial (outubro de 2026) também expõe sono e Body Battery, com períodos de até 31 dias por chamada. A AUR-064 confirma os campos na conta real.
- **Tarefas** — AUR-064 a AUR-068 registradas como **Pendente** para o OpenAI Codex, depois da 6.1.1. Decisões do usuário: D8 (contas sem Garmin próprio), D9 (métrica do Body Battery) e D10 (anos disponíveis).
- **Arquivos alterados** — `docs/TASKS.md` e `docs/HANDOFF.md`.
- **Complemento (14/12/2026)** — O usuário pediu os períodos **Semana / Mês atual / Ano** dentro do Insights e o **peso registrado no openGym**. Registradas as AUR-069 (períodos) e AUR-070 (peso, somente leitura do `bodyweight` do perfil openGym). A AUR-068 passa a depender delas.
- **Limpeza executada:** backup `auroralab-data-20261214-142745.tar.gz` aprovado na restauração isolada. Foram arquivadas e retiradas as 73 imagens da lista e o volume órfão do OctoPrint. Restaram 35 imagens. O disco passou de 69.799.198.720 para 66.893.512.704 bytes. As cópias com SHA-256 estão em `/var/backups/aurora-cleanup061.0op2fdn4`. Monitor HTTP 200, OpenCloud e Home Assistant saudáveis. A retenção dos scripts avulsos será aplicada na próxima etapa.
- **Trilha sonora (14/12/2026)** — O usuário vai subir no OpenCloud 13 músicas com o nome do mês e o ano. Registrada a AUR-071: leitura só por WebDAV com token de aplicativo em `secrets/`, cópia local com SHA-256, faixa do mês em Semana e Mês atual, faixa do ano em Ano, som só depois do primeiro toque. A D11 (o que é a 13ª faixa e qual a pasta) fica pendente com o usuário.
- A primeira simulação da retag passou em MagicMirror e Mirror API e interrompeu no Power antes de alterar a instalação. O ajuste resolve os arquivos pelo Compose efetivo e compara as configurações renderizadas, mantendo a validação contra mudanças fora da tag.
- **D11 respondida (14/12/2026)** — 13ª faixa = a do ano inteiro (`2026` ou `Ano 2026`); pasta `Aurora / Insights / Trilhas` no OpenCloud.
- **Por usuário logado (14/12/2026)** — O usuário definiu que os insights mudam conforme o usuário logado. Foi registrada a seção "Regra geral" na Release 6.2:
  - a identidade vem só da sessão do login único;
  - Garmin, peso openGym, cache e preferências são separados por usuário;
  - trilhas, página e ícone são comuns a todos;
  - na troca de conta, os dados da tela são descartados;
  - nada fica no cache do navegador ou do PWA.
- **D8, D9 e D10 respondidas (14/12/2026):**
  - **D8:** contas sem Garmin veem a soma de todos os usuários com Garmin. A soma não mostra nomes nem peso, exige pelo menos 2 pessoas e cada pessoa pode sair dela pela página `/garmin/`.
  - **D9:** a média do maior valor do dia.
  - **D10:** o seletor com os anos que têm dados.
  - Todas as decisões da 6.2 (D8 a D11) estão respondidas. A release está pronta para o Codex depois da 6.1.1.
- A segunda execução validou MagicMirror e Mirror API com os IDs originais. O Power ainda retornava HTTP 503 ao iniciar e a etapa restaurou a configuração anterior. O instalador passou a aguardar a primeira amostra do Power por até 45 segundos.

## 14/12/2026 — Diagnóstico final da 6.1.1

- A terceira execução concluiu as retags, incluindo a retomada do Power. Todas as 11 imagens conservaram os IDs originais e as 12 imagens próprias ativas usam `6.1.0`. O instalador por pacote permanece como padrão para o projeto principal e os projetos próprios do OpenCloud e do Home Assistant.
- O novo `aurora-diagnostico.sh` registrou 69,5 GiB (74.590.138.368 bytes) após os backups da implantação, ante 89 GiB no diagnóstico de 09/12. Após a retirada inicial o menor valor medido foi de 62,3 GiB. O total Docker passou de 115 imagens no diagnóstico de 09/12 para 35. O journal passou de 2,9 GB para 446 MB. Não há contêiner de teste nem volume órfão. O Portainer publica apenas no loopback, o firewall está ativo e o SSH está com root remoto e X11 desativados. A interface gráfica foi preservada por decisão de Rafael.
- A restauração isolada final validou `auroralab-data-20261214-164844.tar.gz`. Monitor HTTP 200 e OpenCloud e Home Assistant saudáveis. Cópias principais em `/var/backups/aurora-cleanup061.0op2fdn4`, `/var/backups/aurora-scripts61.rw9v20z3` e `/var/backups/aurora-retag-*`. A inspeção final não encontrou scripts `aurora-*.sh` soltos em `/var/backups`. A retenção preserva os retornos recentes e os dados designados, incluindo os legados do Jarvis e as impressões. AUR-061 e AUR-062 concluídas.

## 14/12/2026 — Início da Release 6.2

- **Responsável:** OpenAI Codex. **Etapa:** AUR-064, revisão do contrato Garmin e dos requisitos de métricas no DEV. Arquivos previstos: `docs/HANDOFF.md` e a seção AUR-064 do `docs/TASKS.md`. O rascunho local da 6.2 é preservado. A conferência da conta em produção será feita com autorização e registrará somente nomes de campos e contagens.
- **Preparação no DEV:** `docker/server/garmin/personal_api.py` e `docker/server/garmin/test_personal_api.py` receberão as consultas somente leitura de sono e Body Battery, validadas com respostas sintéticas. Nenhuma consulta à conta real nesta etapa.

### Contrato Garmin para o Insights

A [especificação pública da API pessoal](https://developer.garmin.com/gc-developer-program/personal/swagger-docs/) documenta os formatos abaixo. A disponibilidade na conta do Aurora permanece pendente.

Métrica | Endpoint | Campos e regra
--- | --- | ---
Atividades | `/activitylist-service/activities/search/activities` | `movingDuration`, `duration`, `distance`, `activityType.typeKey` e `startTimeLocal`. O conector atual usa páginas de 25 e informa truncamento ao chegar a 1.000. Confirmar a disponibilidade de `movingDuration` e os códigos de esporte da conta.
Sono | `/sleep-service/sleep/dailySleepSummariesByDate` | `calendarDate` e `sleepTimeSeconds`, em segundos e sem cochilos. Janelas inclusivas de até 31 dias.
Body Battery | `/wellness-service/wellness/bodyBattery/reports/daily` | `date`, `bodyBatteryValuesArray` e descritores de coluna. Localizar `bodyBatteryLevel` pelo índice do descritor, obter o maior valor válido por dia e calcular a média desses máximos. Janelas inclusivas de até 31 dias.

O cliente ganhou consultas GET de sono e Body Battery, com validação de janela e formato da resposta. Os 47 testes do conector passaram no DEV. As consultas novas ainda não estão ligadas a uma rota do Aurora. A AUR-064 segue em andamento até a conferência da conta real por metadados, sem armazenar respostas brutas.
- Rafael autorizou a conferência Garmin em modo somente leitura. Será preparado `scripts/garmin_schema_probe.py`, executado pelo titular no contêiner existente. O coletor confirma a seleção de perfil e emite apenas nomes de campos, códigos de modalidade, contagens e erros sem corpo remoto.

### Conferência autorizada da conta Garmin

- Atividades: 301 registros em 13 páginas, consulta concluída. Contagem 301 para cada um dos campos `activityId`, `movingDuration`, `duration`, `distance`, `startTimeLocal` e `activityType.typeKey`. Códigos observados: `indoor_cycling` 103, `running` 88, `strength_training` 33, `treadmill_running` 75, `indoor_cardio` 1 e `virtual_run` 1.
- Body Battery: 31 registros com `date`, `bodyBatteryValuesArray` e `bodyBatteryValueDescriptorDTOList`. Os descritores `timestamp` e `bodyBatteryLevel` apareceram nos 31.
- Sono: 31 registros. No primeiro nível, `calendarDate` e `sleepTimeSeconds` tiveram contagem zero. A AUR-064 continua em andamento até identificar a estrutura retornada.
- Mudança prevista no DEV: `scripts/garmin_schema_probe.py` ganha uma consulta focada no sono, que conta nomes de campos sem emitir seus valores.
- Conferência complementar do sono: 31 registros, com presença de `calendarDate` e `sleepTimeSeconds` nos 31. `napTimeSeconds`, `awakeSleepSeconds`, `deepSleepSeconds`, `lightSleepSeconds`, `remSleepSeconds` e `unmeasurableSleepSeconds` também apareceram nos 31. Esta consulta contou presença de chaves; a primeira contou valores não nulos e retornou zero nos campos de sono esperados. A agregação deve informar dados indisponíveis quando o valor for nulo. AUR-064 concluída.

## 14/12/2026 — AUR-065 em andamento

- **Responsável:** OpenAI Codex. **Etapa:** agregação do Wrapped e validação sintética no DEV. Arquivos previstos: conector Garmin (módulo Wrapped, server, Dockerfile, preferências), autenticação (roteamento, identidades e testes), `compose.auth.yaml`, `docs/TASKS.md` e `docs/HANDOFF.md`. A AUR-064 fica preservada. Nenhuma operação em produção nesta etapa.

- O endpoint autenticado `GET /auth/insights/wrapped?year=2026` entrega somente agregados. O login central resolve a identidade openGym e as identidades ativas no servidor. Contas sem Garmin pessoal recebem a soma de pelo menos dois perfis incluídos. A preferência de inclusão já pode ser alterada em `/garmin/`.
- O cache local usa diretórios privados por perfil e ano, dura até uma hora e guarda apenas somas, contagens, dias com atividade, modalidade e data da atividade mais longa. A soma familiar é calculada a partir desses agregados, sem cache público ou respostas brutas. A rota devolve `private, no-store` e `Vary: Cookie`. O service worker já ignora `/auth/`.
- O índice de `bodyBatteryLevel` vem dos descritores. A média usa o maior valor válido de cada dia. O sono usa apenas segundos preenchidos, com **Dados indisponíveis** quando falta amostra. Em empate, o mês mais forte é o primeiro no calendário e a atividade mais longa usa a data mais antiga, seguida da ordem alfabética de modalidade. Erros de paginação impedem que totais parciais sejam apresentados como completos.
- Validação no DEV: 52 testes Garmin, 42 testes de autenticação, validação do Compose e sintaxe JS. Uma tentativa inicial da suíte de autenticação sofreu um reset de conexão no teste antigo de upload no Windows; a suíte completa passou na repetição. A AUR-065 permanece em andamento até CI e validação real da nova rota. Nenhum pacote foi implantado.
- **AUR-065, validação autorizada:** pacote provisório 6.1.2 apenas para `auth` e `opengym-garmin`. Arquivos adicionais previstos: `scripts/deploy.py`, `scripts/test_deploy.py`, `VERSION` e os Compose dos serviços. O instalador precisa aceitar a criação de `wrapped.py` no pacote e desfazê-la no retorno. A versão 6.2.0 fica reservada ao fechamento da release completa.
- A primeira implantação da AUR-065 voltou à 6.1.1 após o build do Garmin excluir `wrapped.py`. O Monitor respondeu HTTP 200 após o retorno. Ajuste no DEV: incluir o módulo no `docker/server/garmin/.dockerignore` e permitir especificamente esse arquivo no manifesto do instalador.

- A segunda tentativa passou no build, mas o Garmin 6.1.2 falhou no healthcheck. O retorno restaurou a versão 6.1.1 e os contêineres de autenticação, Garmin e backup ficaram saudáveis. O Monitor respondeu HTTP 200 após o retorno. A próxima etapa é testar a inicialização da imagem candidata isoladamente, sem rede, volumes de produção ou credenciais. A AUR-065 segue em andamento.

- Diagnóstico isolado confirmado: o módulo novo entrou no build com acesso restrito ao proprietário e o processo Garmin (UID 65534) recebeu PermissionError na importação. Correção em andamento no Dockerfile Garmin e no fluxo de CI, com teste da imagem como usuário padrão. O estado da AUR-065 permanece Em andamento.

- O pacote provisório 6.1.2 foi implantado em produção após backup e restauração isolada. Auth e Garmin passaram nos healthchecks. Monitor HTTP 200, OpenCloud e Home Assistant saudáveis. Via Tailscale, a rota do Wrapped devolveu HTTP 403 e Cache-Control: no-store sem sessão. CI 49361807798 concluída com sucesso, incluindo a inicialização da imagem Garmin com o módulo de origem em modo 0600. Falta validar a resposta de agregados em sessão real para fechar a AUR-065.

- AUR-065 concluída em 14/12/2026. Em sessão real no Aurora Server 6.1.2, Rafael confirmou que o Wrapped passou de pending para o relatório individual e devolveu somente os agregados previstos, incluindo atividade, sono e Body Battery. O caso de sono nulo foi validado com dados sintéticos. O fechamento não inclui valores pessoais nem respostas brutas do Garmin.

## 14/12/2026 — AUR-066 em andamento

- OpenAI Codex. Etapa DEV: página Insights no módulo e CSS do Mirror, preferências em settings.py e na configuração de atalhos do Auth, testes com dados sintéticos. Etapa PROD prevista pelo instalador por pacote.

- A interface abre em /mirror/#insights e o atalho não exige uma permissão de aplicativo. O servidor continua decidindo o escopo. Wrapped 2026 é o ano publicado no seletor. Chrome headless confirmou a proporção 9:16, foco, seta, deslize e omissão de dados sintéticos indisponíveis em 390×844 e 1024×768, nos temas claro e escuro. A suíte Mirror passou (45 testes, um pulado). Duas execuções locais da suíte Auth no Windows tiveram falhas de conexão em testes preexistentes de concorrência e upload, respectivamente. Pacote provisório 6.1.3 preparado para auth, magicmirror e mirror-api. Aguardando execução com sudo e validação autenticada no servidor.

- Implantação da AUR-066 registrada no Aurora Server como 6.1.3. Após a execução, o Monitor respondeu HTTP 200. Via Tailscale, o Mirror e o módulo redirecionaram para o login sem sessão (302) e a API Wrapped bloqueou a consulta (403). Falta conferir o ícone e os slides em sessões individual e de tablet para fechar o aceite.

- AUR-066 concluída. Rafael confirmou no Aurora Server 6.1.3 que o ícone Insights apareceu nas contas individual e de tablet e que os slides funcionaram nas duas.

## 14/12/2026 — AUR-067 em andamento

- OpenAI Codex. Etapa DEV: módulo MMM-Aurora, aurora-mirror.css e validação sintética de PNG, ZIP e painel Garmin Connect. As alterações locais da AUR-066 estão preservadas.

- AUR-067 pronta para aceite. O Mirror gera PNG do slide atual e ZIP de todos no navegador. O painel Garmin Connect mostra a origem das métricas presentes. Chrome headless validou celular e tablet nos dois temas, navegação, seis PNGs de 1080×1920, paleta, margens com valores longos, nome e CRC dos arquivos no ZIP. Pacote provisório 6.1.4 preparado apenas para magicmirror. Falta implantar com sudo e validar o download e o enquadramento nos stories em um celular real.

- AUR-067 concluída na 6.1.4. O ZIP baixado continha oito PNGs íntegros de 1080×1920. Rafael confirmou o enquadramento inteiro na prévia dos Stories no celular.

## AUR-069 em andamento

- OpenAI Codex. Etapa DEV: API Auth e Garmin, agregação e cache por período, seletor e exportação no Mirror e testes sintéticos.

- AUR-069 implementada em DEV. Semana e mês têm limites do calendário de São Paulo, cache de agregados separado e pico por dia ou semana. O Mirror sincroniza o período com a URL e usa as datas nos nomes dos PNGs. Passaram 54 testes Garmin, o teste da rota Wrapped no Auth e Chrome headless em 390×844 e 1024×768 nos dois temas, incluindo link direto, navegação sem recarregar e prefixos. Pacote provisório 6.1.5 preparado e hashes verificados no Aurora Server. Aguardando implantação com sudo e conferência de totais no Garmin Connect.

- AUR-069 implantada no Aurora Server 6.1.5. Monitor HTTP 200. As consultas Semana, Mês atual e Ano responderam 403 sem sessão. Falta a comparação autenticada de Semana e Mês atual com o Garmin Connect para fechar o aceite.

- AUR-069 concluída na 6.1.5. Rafael confirmou o aceite em produção após a conferência dos links e dos totais de Semana e Mês atual com o Garmin Connect. Os valores pessoais ficaram fora deste registro.

## AUR-070 em andamento

- OpenAI Codex. Etapa DEV: leitura de /api/data pelo conector Garmin, agregação do peso no Wrapped, apresentação e opt-in de exportação no Mirror, testes sintéticos. O contrato do código-fonte do openGym usa bodyweight, unit e os campos d, w, t. Conferência em sessão real pendente.

- AUR-070 implementada. O peso é lido pelo conector com GET /api/data apenas para a identidade da sessão com relatório individual. O estado é processado em memória. Peso recente, variação, contagem e gráfico anual são agregados por intervalo. O opt-in de imagens começa desmarcado e protege tanto o slide dedicado quanto o resumo. Passaram 57 testes Garmin e testes Chrome headless nos dois tamanhos e temas, incluindo exclusão do peso no ZIP padrão e na visão familiar. Pacote 6.1.6 preparado e manifesto conferido no servidor. Implantação com sudo e aceite em sessão real pendentes.

- AUR-070 implantada no Aurora Server 6.1.6. Monitor respondeu 200 e a API anual dos Insights respondeu 403 sem sessão. Falta conferir o slide em sessão individual e comparar os períodos com registro no openGym, sem guardar valores pessoais.

- AUR-070 concluída na 6.1.6. Rafael confirmou nos três períodos que o peso bateu com o openGym onde havia registro. Nenhum valor pessoal foi registrado.

## AUR-071 em andamento

- OpenAI Codex. Etapa DEV: cliente WebDAV e cache no Mirror API, rota autenticada no Auth, controles de áudio no Mirror, Compose, procedimento do segredo e testes sintéticos.

- AUR-071 implementada no DEV. A pasta WebDAV é fixa e a sincronização usa apenas PROPFIND/GET, limites de tamanho, verificação de integridade e trocas atômicas. A entrega por sessão suporta Range e a reprodução só inicia por interação. Passaram 48 testes Mirror (um pulado), o teste do proxy autenticado, 23 testes do instalador em Linux com dados sintéticos e a simulação de controles de áudio no Chrome. A biblioteca e o token real ainda precisam ser preparados pelo usuário conforme ATUALIZACAO.md. Implantação e audição real pendentes.

- Rafael informou que configurou o token WebDAV. Pacote provisório 6.1.7 preparado para auth, mirror-api e magicmirror, preservando os overlays ativos. O acionador valida permissões e faz uma listagem autenticada somente leitura antes de alterar serviços. Em seguida exige backup, restauração isolada e verificação do pacote. Aguardando o acionamento com sudo.

- WebDAV autenticou e listou 13 áudios no OpenCloud após configurar o mapeamento HTTPS restrito ao Mirror API. O instalador retornou à 6.1.6 antes do build porque data_paths entrega listas. Correção feita para comparar conjuntos. Teste de regressão aceitou cache vazio, rejeitou cache ocupado e preservou a versão. Monitor respondeu 200. Pacote reapresentado para execução com sudo.

- AUR-071 implantada na 6.1.7. WebDAV autenticou e identificou 13 áudios. Backup e restauração isolada passaram. Auth, Mirror API e MagicMirror saudáveis. O Monitor respondeu HTTP 200. A entrega de áudio sem sessão foi bloqueada. Falta conferir a reprodução e o botão Silenciar em sessão real.

- AUR-071 concluída em 15/12/2026 na 6.1.7. Rafael confirmou o teste em sessão real após a implantação. A biblioteca do OpenCloud foi validada com 13 arquivos. O teste de aceite abrangeu faixa mensal em Semana e Mês atual, faixa anual em Ano e o controle Silenciar. Fechamento da release permanece na AUR-068.

## 15/12/2026 — AUR-068 em andamento

- OpenAI Codex. Etapa: consolidar AUR-064 a AUR-071 na 6.2.0, atualizar VERSION, overlays Auth/openGym/Mirror, cache PWA, README e guias, validar CI, implantar por pacote e publicar release.

- 6.2.0 implantada com os serviços saudáveis, mas o cache de trilhas ficou vazio. Diagnóstico no contêiner retornou ConnectionRefusedError ao acessar o endpoint Tailscale. Correção em andamento em compose.mirror.yaml, scripts/deploy.py e testes: conexão ao relay HTTPS pela rede dedicada já existente do OpenCloud. Rascunho do GitHub preservado.

- Relay HTTPS na rede dedicada validado em produção com HTTP 200. Mirror API saudável, mas o primeiro WebDAV rejeitou 13 arquivos pela regra de nome ou formato. AUR-068 segue em andamento. Ajuste reconhece mês/ano no fim do nome após um título, preservando rejeição de duplicatas e a faixa anual explícita.

- A pasta real tem 12 MP3 mensais com padrão número_mês e uma faixa Ano_2026. Ajuste em soundtrack.py e teste: inferir o ano dos nomes mensais quando houver uma única referência anual e validar a correspondência entre número e mês.

- AUR-068 concluída em 15/12/2026. Release aurora-6.2.0 publicada no GitHub a partir do commit 1658684 na main, com CI 49606936571 verde. Produção 6.2.0 com Monitor HTTP 200. O Mirror API confirmou os 13 MP3 no cache e trilhas de Semana, Mês atual e Ano disponíveis, sem avisos. Os arquivos do OpenCloud foram preservados com os nomes originais.

## AUR-072 em andamento

- OpenAI Codex. Troca dos Insights para o estado openGym em modo GET. Etapas: agregação e teste em docker/server/garmin, interface no MMM-Aurora, documentação em INSIGHTS.md e pacote de produção. Distância fica fora.

- AUR-072 concluída em produção. A 6.3.0 está ativa com opengym-garmin e magicmirror saudáveis, Monitor HTTP 200 e consultas individuais de Semana, Mês atual e Ano com HTTP 200 e fonte openGym. O caminho de leitura usa GET no openGym, sem consultar a API Garmin para gerar Insights. As consultas de validação não emitiram dados pessoais.

## AUR-073 em andamento

- OpenAI Codex. Distância nos agregados do openGym e nos slides do Mirror para os três períodos. Arquivos previstos: wrapped.py, test_wrapped.py, MMM-Aurora.js, INSIGHTS.md e TASKS.md. A unidade persistida para velocidade é km/h, inclusive em perfis com apresentação em mph.

- AUR-073 implementada. Distância calculada a partir de séries concluídas com minutos e velocidade positiva. Contagem por modalidade e cobertura disponíveis no slide e nos downloads. 60 testes Garmin e sintaxe JS passaram. Pacote 6.3.1 preparado no Aurora Server. Falta o acionamento com sudo para comparar a amostra com os valores anotados nas importações e conferir os três períodos.

- AUR-073 concluída em produção na 6.3.1. A amostra de 12 treinos importados ficou dentro da tolerância de arredondamento. Semana respondeu HTTP 200 e ficou sem slide de distância por falta de dados suficientes. Mês atual e Ano responderam HTTP 200 com totais por modalidade e cobertura coerentes. Mirror e conector saudáveis. Monitor HTTP 200.

## AUR-074

OpenAI Codex. Novo visual e apresentação dos Insights no MMM-Aurora.js e aurora-mirror.css. A referência é o HTML fornecido pelo usuário. Os slides usam as métricas do openGym, com progresso, navegação vertical e controles de apresentação e trilha.

Implementação validada no Chrome em dois tamanhos de celular e em desktop com dados de teste. Conferidos gestos verticais, roda do mouse, progresso, pausa, retomada, repetição, controles por hover e alternância da trilha. Passaram as verificações de configurações, PWA, agenda e fundos do Mirror. Guia de Insights atualizado.

## Publicação da 6.3.2 concluída (AUR-074)

OpenAI Codex. O pacote do MagicMirror foi conferido por SHA-256 e implantado no Aurora Server. O Compose do pacote preservou o relay das trilhas.

A 6.3.2 está ativa em produção. No Chrome autenticado, a pausa manteve o slide, o play retomou o avanço e o controle da trilha alternou entre escutar e silenciar. O navegador indicou reprodução de áudio.

As quatro verificações da CI passaram, o [PR #60](https://github.com/marlima10/aurora-lab/pull/60) foi integrado à main e a [release Aurora LAB 6.3.2](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.3.2) foi publicada.

## Planejamento da 6.3.3

OpenAI Codex. Etapa de proposta. AUR-075 a AUR-078 previstas em TASKS.md. Arquivos desta rodada: TASKS.md e HANDOFF.md. Implementação aguarda a priorização do usuário.

Proposta registrada com quatro tarefas pendentes. Conferidos os IDs e as dependências no TASKS. A rodada alterou somente a documentação local.

## AUR-075 a AUR-078 em andamento

OpenAI Codex. Execução autorizada. Arquivos previstos: MMM-Aurora.js, aurora-mirror.css, verificação dos Insights na CI, README, INSIGHTS.md, VERSION, compose.mirror.yaml, CHANGELOG, notas da 6.3.3 e TASKS.md.

AUR-075 a AUR-077 implementadas. Chrome com dados sintéticos passou em cinco dimensões, incluindo celular e tablet em paisagem, e confirmou rolagem no primeiro e último slide. As cinco verificações do Mirror passaram. Pacote 6.3.3 enviado com os quatro SHA-256 conferidos, preservando a configuração de trilhas da produção. Falta operador executar o deploy.sh com sudo e validar antes da CI remota e da publicação.

6.3.3 confirmada no Aurora Server pelo VERSION, Compose e rodapé do Mirror. No Chrome autenticado, os três períodos carregaram, a pausa manteve o slide e a retomada avançou. Com o som habilitado, foi conferida a troca da trilha mensal para a anual e o indicador de áudio do Chrome. O PNG iniciou download no relatório anual. AUR-075 a AUR-077 concluídas. AUR-078 segue para CI e publicação.

## Publicação da 6.3.3 concluída

AUR-078 concluída. CI verde no push e no [PR #61](https://github.com/marlima10/aurora-lab/pull/61), integrado à main. A [release Aurora LAB 6.3.3](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.3.3) foi publicada sobre o merge validado. A conferência em produção foi feita no Chrome desktop. Os gestos e o enquadramento em celular e tablet foram validados no Chrome com dimensões emuladas e dados sintéticos.

## AUR-079 — Integração MUSE com openGym concluída

Em 16/12/2026, o gateway do Aurora Server recebeu duas rotas GET exatas na porta 8081 da tailnet, `/api/token/me` e `/api/token/data`. O operador confirmou o backup com SHA-256 e a validação do Nginx. Pela tailnet, as duas rotas retornaram HTTP 401 em JSON sem token e com token inválido. PUT em `/api/token/data` retornou HTTP 405. A página inicial e `/api/me` continuaram redirecionando para o SSO Aurora LAB.

Rafael confirmou HTTP 200 nas duas rotas a partir do MUSE com o token do cofre e verificou a presença do histórico de treinos. A credencial é do openGym, com escopo de leitura de treinos. O token e as respostas brutas ficaram fora do registro.

## AUR-080 — Regras do MUSE no gerador do gateway

OpenAI Codex. Arquivos previstos: render_gateway.py, teste do renderizador, TASKS.md e HANDOFF.md. Preservar as rotas da AUR-079 ao regenerar a configuração e conferir o gateway em produção.

AUR-080 concluída. O gerador aplica somente GET a /api/token/me e /api/token/data no listener 8081 e encaminha o bearer do openGym. O servidor renderizou regras idênticas às da AUR-079 em diretório temporário. A suíte de autenticação passou com 44 testes no Aurora Server. No Windows, o teste de carga da autenticação registrou timeout, e o teste do gerador passou. Pela tailnet, / e /api/me mantiveram o redirecionamento SSO, /api/token/data/rev também exigiu SSO, as duas rotas exatas retornaram 401 JSON sem credencial, e PUT e HEAD receberam 405. A configuração ativa já continha essas regras, sem necessidade de recarregar o Nginx.

## Proposta da próxima atualização após a AUR-080

OpenAI Codex. Rodada de planejamento em TASKS.md e HANDOFF.md. A AUR-081 a AUR-083 propõem validação do gateway com Nginx na CI, atualização segura do gerador no Aurora Server e documentação operacional do MUSE. A implementação aguarda aprovação do escopo.

## Execução da 6.3.4 em andamento

OpenAI Codex. AUR-081 a AUR-083 autorizadas. Arquivos previstos: gateway_check.py, CI, ATUALIZACAO.md, VERSION, CHANGELOG, notas da versão, TASKS.md e HANDOFF.md.

Ensaio do gateway ampliado com Nginx e upstreams sintéticos e incluído na CI. Guia do MUSE atualizado. Sintaxe Python e teste do renderizador passaram no DEV. Arquivos da operação 6.3.4 enviados e conferidos por SHA-256. A sessão SSH só pode acionar a unidade de implantação pré-aprovada. Aguarda execução administrativa do instalador do gerador, validação no servidor e publicação.

Conferência remota posterior ao relato de sucesso encontrou VERSION 6.3.3 e o SHA-256 anterior do gerador instalado. Os arquivos do pacote continuam íntegros. SSO, GET sem credencial e bloqueio de PUT confirmados pela tailnet. Publicação aguarda confirmação da instalação.

## Publicação da 6.3.4 concluída

AUR-081 a AUR-083 concluídas. O primeiro instalador parou depois de passar no nginx -t porque o diretório temporário ainda tinha arquivos. O pacote corrigido concluiu a instalação. Por SSH, VERSION retornou 6.3.4 e o SHA-256 do gerador instalado coincidiu com o candidato. O Nginx continuou com a configuração ativa e sem recarga. Pela tailnet, o portal manteve o redirect para o SSO, as duas rotas exatas retornaram 401 JSON sem token e PUT foi bloqueado com 405.

O teste com Nginx real passou na [CI da rafael](https://github.com/marlima10/aurora-lab/actions/runs/49825437195) e na [CI do PR #62](https://github.com/marlima10/aurora-lab/actions/runs/49826848133). O PR foi integrado à main e a [release Aurora LAB 6.3.4](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.3.4) foi publicada.

## Próxima atualização dos Insights

OpenAI Codex. A proposta anterior foi retirada a pedido do usuário. AUR-087 registrada no TASKS.md para substituir a página própria do Mirror pelos resumos nativos de mês e ano do openGym com a trilha atual. Nesta rodada foram modificados TASKS.md e HANDOFF.md.

## AUR-087 em andamento

OpenAI Codex. Arquivos previstos: patch do openGym, módulo e teste do Mirror, Compose, VERSION, TASKS, INSIGHTS e notas da release. A interface e o cálculo virão dos resumos nativos do openGym, com áudio do serviço já existente.

AUR-087 implementada no DEV. Atalho e links antigos do Mirror encaminham para Estatísticas do openGym, com controle de trilha no resumo nativo. Build do frontend openGym e 11 testes nativos de resumo passaram. As cinco checagens do Mirror passaram. Os 26 testes do instalador passaram em diretório temporário no Aurora Server Linux. O pacote 6.3.5 está conferido por SHA-256 e seleciona somente opengym-web e magicmirror. Falta a execução com sudo, a validação autenticada de mês e ano e a CI antes da publicação.

6.3.5 ativa no Aurora Server, com tags do Mirror e openGym Web conferidas por SSH. No Chrome autenticado, o atalho encaminhou para o resumo nativo do mês atual e o link antigo do Mirror abriu o resumo nativo anual. Em ambos o botão passou para Silenciar após o evento de reprodução e voltou para Escutar ao desligar.

## 6.3.5 publicada

AUR-087 concluída. CI verde na rafael e no [PR #63](https://github.com/marlima10/aurora-lab/pull/63), integrado à main. [Aurora LAB 6.3.5](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.3.5) publicada. A conferência autenticada foi feita no Chrome desktop. A restrição para contas sem permissão openGym foi coberta por teste sintético, sem sessão de tablet físico.

## Proposta 6.3.6

OpenAI Codex. Rodada de planejamento em TASKS.md e HANDOFF.md. AUR-088 a AUR-090 propostas. CI do commit 93f99bf concluída com sucesso nos jobs server e opengym.

AUR-088 e AUR-089 em andamento. Arquivos previstos: módulo e CSS do Mirror, checagem de links, patch do openGym, testes de trilha, CI e guia dos Insights.

AUR-088 implementada com seletor Mês atual e Ano no Mirror. As cinco checagens do Mirror passaram. AUR-089 recebeu teste no Wrapped para faixa mensal e anual, autoplay bloqueado, silenciamento, pausa em segundo plano, faixa indisponível e desmontagem. O teste roda no happy-dom com eventos de áudio simulados. Os 10 testes do Wrapped passaram no DEV. A CI remota, o tablet físico e a implantação seguem pendentes.

Preparação da 6.3.6 autorizada. Pacote seletivo para MagicMirror. O patch do openGym nesta rodada acrescenta cobertura de teste e não exige reconstrução em produção. A conferência física segue na AUR-090.

## 6.3.6 publicada

AUR-088 a AUR-090 concluídas. A versão foi conferida no Aurora Server. No Chrome autenticado, as duas opções do seletor estavam presentes, os resumos abriram e o som foi ativado ou silenciado. Rafael confirmou Mês atual, Ano e áudio no tablet físico. A checagem de contas sem permissão foi automatizada. A CI do commit 8781d8f passou e a [release 6.3.6](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.3.6) foi publicada após avanço direto da main para o commit testado.

## Planejamento da 6.3.7

OpenAI Codex. Proposta AUR-091 a AUR-093 em TASKS.md. Arquivos desta rodada: TASKS.md e HANDOFF.md. CI do commit 9c2fc8f verde nos jobs server e opengym. Implementação pendente.

AUR-091 a AUR-093 em andamento. Arquivos previstos: serviço de trilhas do Mirror, encaminhamento autenticado, patch openGym, testes e documentação da 6.3.7.

A seleção explícita de mês e a compatibilidade com os pedidos antigos foram implementadas. Os dez testes do componente Wrapped passaram com mídia simulada. Pacote seletivo de auth, mirror-api e opengym-web enviado e conferido. A validação com áudio real, o tablet e o fechamento seguem pendentes.

## 6.3.7 publicada

A versão ativa foi confirmada por SSH. Rafael confirmou reprodução e silenciamento em dezembro, novembro e no resumo de 2026, no desktop e no tablet. A CI do commit 54cdaa3 passou e a main avançou diretamente para o commit testado. [Release 6.3.7](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.3.7) publicada. AUR-091 e AUR-093 concluídas. AUR-092 segue em andamento para o ensaio automatizado de áudio real com arquivo de teste. A CI cobre eventos simulados e a faixa real foi conferida manualmente.

AUR-092 em execução. Arquivos previstos: teste de navegador do áudio do openGym, workflow da CI, TASKS.md e HANDOFF.md. O ensaio usará um WAV sintético e rotas de teste sem acesso ao Aurora Server.

AUR-092 concluída. O ensaio com WAV sintético e decodificação real no Chrome verifica dezembro, novembro e ano, silenciamento, encerramento ao fechar o resumo e aviso de faixa ausente. Passou no DEV e na [CI 50292431011](https://github.com/marlima10/aurora-lab/actions/runs/50292431011). O job openGym usa Ubuntu 24.04 e o Chrome já instalado no runner após a incompatibilidade do instalador do Playwright no Ubuntu 26.04 e a interrupção do download do Chromium. A mudança é de teste e CI.
