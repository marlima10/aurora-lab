# Controle de tarefas

Use os estados **Pendente**, **Em andamento**, **Bloqueada** e **Concluída**. Registre em [HANDOFF.md](HANDOFF.md) os arquivos sob responsabilidade de cada agente e o resultado ao concluir.

| ID | Descrição | Prioridade | Responsável | Dependências | Status |
| --- | --- | --- | --- | --- | --- |
| AUR-001 | Criar o contexto compartilhado e o fluxo de passagem de trabalho | Alta | OpenAI Codex | Nenhuma | Concluída |
| AUR-002 | Confirmar a branch de continuidade da Release 50 diante da divergência entre a branch informada e a ativa | Alta | Claude Code | Nenhuma | Concluída |
| AUR-003 | Concluir a conferência visual da agenda da Release 50 no DEV com dados sintéticos | Alta | Claude Code | AUR-002 (concluída) | Concluída |
| AUR-004 | Revisar a consistência dos cinco arquivos de memória compartilhada | Média | OpenAI Codex | AUR-002 (concluída) | Concluída |
| AUR-005 | Revisar a última tarefa executada pelo OpenAI Codex conforme critérios de aceitação registrados pelo Claude Code | Média | Google Antigravity | AUR-002 (concluída) e AUR-004 (concluída) | Concluída |
| AUR-006 | Corrigir o timeout indefinido em `image()` da fachada Mirror, que devolve 503 para toda imagem da galeria, e cobrir com teste | Alta | Claude Code | Nenhuma | Concluída |
| AUR-007 | Alinhar CHANGELOG.md, ESTRUTURA.md, MAGICMIRROR.md e RELEASE-50.md à versão 50.0.0 | Média | Claude Code | AUR-006 | Concluída |
| AUR-008 | Reexecutar os testes Python do Mirror com Pillow apesar da interceptação TLS do AVG no DEV | Alta | Claude Code | Nenhuma | Concluída |
| AUR-009 | Corrigir os itens do calendário cortados sem aviso no layout de altura fixa e tornar o segredo Mealie opcional na preparação | Alta | Claude Code | AUR-003 | Concluída |
| AUR-010 | Commit e push da 50.0.0 na branch `rafael` | Alta | Claude Code | Autorização do usuário (concedida em 27/11/2026) | Concluída |
| AUR-011 | Merge na `main`, release e implantação da 50.0.0 no Aurora Server | Alta | Claude Code | AUR-010 e autorização explícita do usuário (concedida em 27/11/2026) | Concluída |
| AUR-012 | Documentar a entrada pelo Claude no Aurora AI Manager | Alta | OpenAI Codex | Aurora AI Manager local | Concluída |
| AUR-013 | Release 51 · Portal: status do topo com a cor real do estado, botão de instalação estilizado na topbar e oculto quando não se aplica, sem `alert()`, textos legados do rodapé e legenda da tabela de energia sem corte | Alta | Claude Code | Nenhuma | Concluída |
| AUR-014 | Release 51 · MagicMirror: legenda colorida e filtro por fonte, criar compromisso pela data do dia, agenda do período agrupada por dia, confirmação de exclusão no próprio diálogo e realce da célula de hoje | Alta | OpenAI Codex | Nenhuma | Concluída |
| AUR-015 | Release 51 · Configurar Mirror e login: ordem #1, #2… na galeria, prévia ao vivo da aparência, barra fixa de alterações não salvas, contador 0/151 e mostrar/ocultar chave | Média | OpenAI Codex | Nenhuma | Concluída |
| AUR-016 | Release 52 · Portal: resumo de saúde no topo, energia compacta na home com detalhes em página própria, painéis recolhíveis no celular e estados de carregamento e erro | Média | OpenAI Codex | AUR-013 | Concluída |
| AUR-017 | Release 52 · Visual: ícones SVG únicos com tooltip na barra compacta e tokens de tema no lugar dos `!important` dos cinco temas | Média | OpenAI Codex | AUR-013 | Concluída |
| AUR-018 | Release 53 · openGym: card Garmin com um único estado por vez, motivo do botão desabilitado e "Tentar de novo" | Alta | OpenAI Codex | Nenhuma | Concluída |
| AUR-019 | Release 53 · openGym: cards Aurora com ícone no CardHead, avisos resumidos em "Como é calculado", calorias vazio compacto e um único link "Código desta versão" | Alta | OpenAI Codex | Nenhuma | Concluída |
| AUR-020 | Release 53 · openGym: Tempo e Calorias num único painel da Início, com abas e período único, preservando a ordem salva dos painéis | Média | OpenAI Codex | AUR-019 | Concluída |
| AUR-021 | Release 53 · openGym: resumo nativo antes dos cards Aurora na Visão geral das Estatísticas | Média | OpenAI Codex | AUR-019 | Concluída |
| AUR-022 | Release 53 · openGym: Início em duas colunas a partir de 900 px e véu do fundo mais forte entre os cards | Média | OpenAI Codex | AUR-020 | Concluída |
| AUR-023 | openGym oficial: rascunhar sugestões ao projeto (dias da semana em pt-BR, nomes de exercício duplicados, dias de descanso compactos no Plano) | Baixa | OpenAI Codex | Nenhuma | Concluída |
| AUR-024 | Release 53 · Fechamento: versão 53.0.0, documentação, testes, commit, release e implantação do openGym | Alta | OpenAI Codex | AUR-018 a AUR-022 e autorização explícita do usuário | Concluída |
| AUR-025 | Nova numeração de versões a partir da 5.4: `X.Y.Z` com tags `aurora-X.Y.Z`, tabela de correspondência com as tags `vNN.0.0` e guia de release atualizado | Alta | OpenAI Codex | Decisão do usuário (opção 3, 28/11/2026) | Concluída |
| AUR-026 | README com a seção "Aurora LAB em imagens": 4 capturas com dados de demonstração em `docs/images/` (MagicMirror, openGym, Monitor e Energia) | Alta | OpenAI Codex | Nenhuma | Concluída |
| AUR-027 | Apresentação geral do Aurora LAB em 8 slides, em PowerPoint e PDF, com as capturas da AUR-026 e as complementares | Média | OpenAI Codex | AUR-026 | Concluída |
| AUR-028 | Refazer as capturas do README e da apresentação: agenda do MagicMirror preenchida, selo "Dados de demonstração" sem cobrir controles e Monitor sem falha aparente. Definir o destino do PPTX | Média | OpenAI Codex | AUR-026 e AUR-027 (concluídas) | Concluída |
| AUR-029 | Release 5.5 · Retirar o Jarvis (Javis OS): serviços, gateway, atalhos, backup, testes e documentação, com os dados tratados conforme a decisão do usuário | Alta | OpenAI Codex | Arquivar os dados e preservar os originais, conforme decisão do usuário | Concluída |
| AUR-030 | Release 5.5 · Cópia de backup criptografada fora do servidor, com retenção e teste de restauração mensal | Alta | OpenAI Codex | PC DEV via Tailscale, com chave sob guarda do usuário | Concluída |
| AUR-031 | Release 5.6 · Testes automáticos no GitHub Actions a cada push na `rafael` e em PR para a `main` | Média | OpenAI Codex | Nenhuma | Concluída |
| AUR-032 | Release 5.6 · Script único de implantação com backup, checagem de saúde e retorno automático | Média | OpenAI Codex | AUR-030 | Concluída |
| AUR-033 | Avisos no celular pelo ntfy para serviço fora do ar, disco cheio e falha de backup | Média | OpenAI Codex | ntfy autohospedado, conforme decisão do usuário | Concluída |
| AUR-034 | Aposentar o Fitness legado (backend PHP, `fitness*.html` e `/fitness-api`) | Média | OpenAI Codex | AUR-029, autorização confirmada pelo usuário | Concluída |
| AUR-035 | Organizar a documentação: `docs/releases/`, README só com o presente e arquivo mensal do HANDOFF | Baixa | OpenAI Codex | Nenhuma | Concluída |
| AUR-036 | Verificação mensal das dependências fixadas (openGym, MagicMirror, Mealie, Actual e imagens base) | Baixa | OpenAI Codex | Nenhuma | Concluída |
| AUR-037 | Excluir de vez o código do Fitness legado: `backend/` PHP, páginas `site/fitness*`, PHP-FPM do modo portátil e referências restantes | Média | OpenAI Codex | AUR-034 (concluída) e confirmação do usuário em 28/11/2026 de que não usa mais o legado | Concluída |
| AUR-038 | Release 5.7 · Mealie e Actual atualizados e validados em produção | Alta | OpenAI Codex | — | Concluída |
| AUR-039 | Release 5.8 · Atualizar o Actual para 26.12.0 e validar o deploy por pacote | Média | OpenAI Codex | AUR-032 | Concluída |
| AUR-040 | Testes automáticos do modo por pacote do `deploy.sh` (`--package` e `--manifest-sha256`) na CI | Média | OpenAI Codex | AUR-039 (concluída) | Concluída |
| AUR-041 | Release 5.9 · Regularizar e testar a restauração do backup externo no PC | Alta | OpenAI Codex | AUR-030 | Concluída |
| AUR-042 | Release 5.9 · Restringir as permissões da raiz de produção | Alta | OpenAI Codex | Inventário dos serviços que escrevem na raiz | Concluída |
| AUR-043 | Release 5.9 · Atualizar os oito componentes do Aurora Server com versões disponíveis | Alta | OpenAI Codex | Backup local e recuperação externa verificados | Concluída |
| AUR-044 | Perfis Família e Individual com agenda e compartilhamento de treinos | Alta | OpenAI Codex | Conferência no tablet físico confirmada por Rafael | Concluída |
| AUR-045 | Release 6.0 · Preparação: decisões do usuário, inventário, linha de base e plano de portas | Alta | OpenAI Codex | D1 a D4 conforme opções recomendadas no plano | Concluída |
| AUR-046 | Release 6.0 · Remover o Manyfold e o Redis dele, com os modelos arquivados | Média | OpenAI Codex | Arquivo final verificado e rota antiga retirada | Concluída |
| AUR-047 | Release 6.0 · Instalar o OpenCloud como gerenciador de arquivos do servidor | Alta | OpenAI Codex | Navegador confirmado e backup restaurado | Concluída |
| AUR-048 | Release 6.0 · Migrar o conteúdo do Samba para uma pasta do OpenCloud e remover o Samba | Alta | OpenAI Codex | Conferência do acesso confirmada e 109 arquivos verificados | Concluída |
| AUR-049 | Release 6.0 · Reinstalar o Home Assistant com login único, backup e avisos pelo ntfy | Alta | OpenAI Codex | Login único testado no servidor e aviso confirmado no celular | Concluída |
| AUR-050 | Release 6.0 · Integração de calendário entre o Home Assistant e a agenda do Aurora LAB | Média | OpenAI Codex | Calendários conferidos e eventos de teste verificados nos dois sentidos | Concluída |
| AUR-051 | Release 6.0 · Fechamento: documentação, testes, implantação por pacote e release `aurora-6.0.0` | Alta | OpenAI Codex | Fechamento da versão e publicação | Concluída |
| AUR-052 | Release 6.0.1 · Atalhos e link oficial no Mirror | Média | OpenAI Codex | Rodapé vinculado ao GitHub e versão publicada | Concluída |
| AUR-053 | Release 6.0.2 · Publicar a correção do atalho do Home Assistant no Mirror (`cd3b5a3`) | Média | OpenAI Codex | Autorização do usuário (concedida em 09/12/2026) | Concluída |
| AUR-054 | Diagnóstico pós-6.0 do Aurora Server e planejamento da Release 6.1 de segurança | Alta | Claude Code | Relatório do diagnóstico rodado pelo usuário | Concluída |
| AUR-055 | Release 6.1 · Atualizações de segurança do Debian e `unattended-upgrades` | Alta | OpenAI Codex | AUR-054 | Concluída |
| AUR-056 | Release 6.1 · Portainer: retirar ou restringir ao Tailscale | Alta | OpenAI Codex | Decisão do usuário (D5) | Concluída |
| AUR-057 | Release 6.1 · Firewall e portas: nada administrativo aberto para a rede local | Alta | OpenAI Codex | AUR-056 | Concluída |
| AUR-058 | Release 6.1 · Acesso administrativo: `sudo` restrito, `PermitRootLogin no` e `X11Forwarding no` | Alta | OpenAI Codex | AUR-055 | Concluída |
| AUR-059 | Release 6.1 · Energia: desligamento seguro com bateria baixa, aviso de falta de energia e causa do reinício de 06/12 | Média | OpenAI Codex | Nenhuma | Concluída |
| AUR-060 | Release 6.1 · Preservar a interface gráfica e verificar após as atualizações | Média | OpenAI Codex | Rafael confirmou que precisa manter a interface gráfica | Concluída |
| AUR-061 | Release 6.1 · Limpeza: containers de teste, imagens, cache de build, sobras do Manyfold, Samba, Javis e Fitness, e journal | Média | OpenAI Codex | AUR-055 | Concluída |
| AUR-062 | Release 6.1 · Padronizar a operação: OpenCloud e HA no Compose principal, tags de imagem pela versão e correções só pelo `deploy.sh` | Média | OpenAI Codex | AUR-053 | Concluída |
| AUR-063 | Release 6.1 · Fechamento: diagnóstico comparativo, documentação e release `aurora-6.1.0` | Alta | OpenAI Codex | AUR-055 a AUR-062 e autorização do usuário | Concluída |
| AUR-064 | Release 6.2 · Insights: decisões, conferência dos campos da API pessoal Garmin e regras de cálculo | Alta | OpenAI Codex | AUR-061 e AUR-062 (6.1.1) | Concluída |
| AUR-065 | Release 6.2 · Insights: agregação somente leitura do Wrapped no servidor, sem dados de lugar, nome ou horário | Alta | OpenAI Codex | AUR-064 | Concluída |
| AUR-066 | Release 6.2 · Insights: página e ícone no Mirror para todas as contas, com os slides do Wrapped 2026 | Alta | OpenAI Codex | AUR-065 | Concluída |
| AUR-067 | Release 6.2 · Insights: PNG 1080×1920 de cada slide e lista do que conferir no Garmin Connect | Média | OpenAI Codex | AUR-066 | Concluída |
| AUR-068 | Release 6.2 · Fechamento: documentação, testes, implantação e release `aurora-6.2.0` | Alta | OpenAI Codex | AUR-064 a AUR-067, AUR-069 a AUR-071 e autorização do usuário | Concluída |
| AUR-069 | Release 6.2 · Insights: seletor de período Semana / Mês atual / Ano, com as métricas adaptadas a cada período | Alta | OpenAI Codex | AUR-065 e AUR-066 | Concluída |
| AUR-070 | Release 6.2 · Insights: peso corporal registrado no openGym, somente leitura, em todos os períodos | Alta | OpenAI Codex | AUR-065 e AUR-069 | Concluída |
| AUR-071 | Release 6.2 · Insights: trilha sonora vinda do OpenCloud, uma música por mês e uma do ano | Média | OpenAI Codex | AUR-066, AUR-069 e as músicas no OpenCloud | Concluída |
| AUR-072 | Insights do openGym em Semana, Mês atual e Ano | Alta | OpenAI Codex | AUR-068 | Concluída |
| AUR-073 | Distância nos Insights do openGym em Semana, Mês atual e Ano | Alta | OpenAI Codex | AUR-072 | Concluída |
| AUR-074 | Insights com visual vertical, avanço automático e controles de apresentação e som | Alta | OpenAI Codex | AUR-073 | Concluída |
| AUR-075 | Insights com controles acessíveis e navegação confortável no celular e tablet | Alta | OpenAI Codex | AUR-074 | Concluída |
| AUR-076 | Cobrir reprodução, trilhas e privacidade dos Insights na CI | Alta | OpenAI Codex | AUR-075 | Concluída |
| AUR-077 | Alinhar guia de Insights e README ao comportamento atual | Média | OpenAI Codex | AUR-074 | Concluída |
| AUR-078 | Validar e fechar a próxima release | Alta | OpenAI Codex | AUR-075 a AUR-077 e autorização do usuário | Concluída |
| AUR-079 | Integrar o MUSE ao histórico de treinos do openGym em modo somente leitura | Alta | OpenAI Codex | Token com escopo de treinos e acesso pela tailnet | Concluída |
| AUR-080 | Preservar as duas rotas GET do MUSE no gerador do gateway SSO | Alta | OpenAI Codex | AUR-079 | Concluída |
| AUR-081 | Testar as rotas do MUSE e o SSO com Nginx real na CI | Alta | OpenAI Codex | AUR-080 | Concluída |
| AUR-082 | Validar e atualizar o gerador do gateway na instalação do Aurora Server | Alta | OpenAI Codex | AUR-081 e autorização de produção | Concluída |
| AUR-083 | Documentar operação, renovação e revogação do acesso MUSE | Média | OpenAI Codex | AUR-080 | Concluída |
| AUR-087 | Usar os resumos de mês e ano do openGym nos Insights e preservar a trilha | Alta | OpenAI Codex | AUR-083 | Concluída |
| AUR-088 | Facilitar a escolha de Mês e Ano nos Insights | Alta | OpenAI Codex | AUR-087 | Concluída |
| AUR-089 | Testar o áudio dos resumos nativos no navegador | Alta | OpenAI Codex | AUR-087 | Concluída |
| AUR-090 | Validar Insights em tablet e fechar a atualização | Média | OpenAI Codex | AUR-088 e AUR-089 | Concluída |
| AUR-091 | Usar a faixa do mês selecionado nos resumos históricos do openGym | Alta | OpenAI Codex | AUR-090 | Em andamento |
| AUR-092 | Validar reprodução real e ausência de faixa em navegador | Média | OpenAI Codex | AUR-091 | Em andamento |
| AUR-093 | Validar a atualização em produção e publicar a 6.3.7 | Média | OpenAI Codex | AUR-091, AUR-092 e autorização de produção | Em andamento |

## AUR-004 — Requisitos e critérios de aceitação

**Escopo** — `AGENTS.md`, `CLAUDE.md`, `docs/CONTEXT.md`, `docs/HANDOFF.md` e `docs/TASKS.md`.

### Requisitos

1. Siga o fluxo de início do [AGENTS.md](../AGENTS.md). Antes de editar, registre neste arquivo e no [HANDOFF.md](HANDOFF.md) o status **Em andamento** e os arquivos previstos.
2. Compare os cinco arquivos entre si e com o estado real do Git: branch, versão, remoto, IDs, status e responsáveis das tarefas.
3. Verifique a coerência das referências:
   - quantidade de arquivos centrais citada, pois o AGENTS.md menciona quatro e a memória tem cinco;
   - links relativos válidos;
   - importação `@AGENTS.md` no CLAUDE.md;
   - menções a skills e documentos existentes.
4. Verifique se as regras de segurança e autorização estão descritas da mesma forma em todos os arquivos, sem contradições ou lacunas.
5. Corrija somente inconsistências de texto nesses cinco arquivos. Não altere código-fonte, skills, Compose, README, VERSION ou outros documentos. Proponha no HANDOFF.md as mudanças que forem necessárias fora do escopo.
6. Mantenha português brasileiro, UTF-8 e o formato atual das tabelas e seções. Preserve integralmente o histórico do HANDOFF.md e os registros de outros agentes.
7. Não troque de branch e não faça commit, push, pull, reset, checkout ou deploy sem autorização explícita.

### Critérios de aceitação

- Nenhuma contradição entre os cinco arquivos ou entre eles e `git status --short --branch --untracked-files=all`.
- Todos os links relativos dos cinco arquivos apontam para arquivos existentes.
- Os cinco arquivos continuam em UTF-8 e são os únicos alterados pela tarefa, o que deve ser confirmado pela comparação de `git status` antes e depois.
- O HANDOFF.md tem uma nova entrada da AUR-004 com as inconsistências encontradas, as correções feitas, os itens deixados fora do escopo, a validação, os riscos e os próximos passos.
- AUR-004 marcada como **Concluída** nesta tabela, ou **Bloqueada** com o motivo.

### Observações iniciais para a revisão

Registradas pelo Claude Code e ainda não verificadas pelo Codex:

- Os cinco arquivos de memória estão como não rastreados no Git.
- Em uma sessão do Claude Code em 27/11/2026, o conteúdo do AGENTS.md não apareceu carregado automaticamente pela importação do CLAUDE.md e precisou ser lido de forma explícita.
- O CHANGELOG.md e o ESTRUTURA.md ainda indicam 49.0.0, mas a correção deles está fora do escopo da AUR-004.

## Release 53 · openGym — Requisitos e critérios de aceitação (AUR-018 a AUR-024)

Planejamento registrado pelo Claude Code em 28/11/2026 para execução pelo OpenAI Codex. Base da análise: `rafael` em `ff07f43`. O openGym 1.4.5 (commit upstream `2d70e026`) foi gerado com `charts.patch` e a camada `docker/server/opengym/frontend/`, em modo demonstração (`VITE_DEMO=1`), com idioma pt-BR, a 390 px e 1024 px. Garmin e SSO não estavam disponíveis nesse ensaio.

### Regras comuns

1. Siga o [AGENTS.md](../AGENTS.md). Antes de editar, marque a tarefa como **Em andamento** aqui e registre no [HANDOFF.md](HANDOFF.md) os arquivos previstos.
2. Prefira alterar a camada Aurora: `frontend/src/components/*`, `frontend/src/lib/*` e os CSS. Toque em `charts.patch` (Home.jsx, Stats.jsx) só quando a tarefa exigir. O patch precisa continuar aplicando com `git apply --check` sobre `2d70e026`.
3. Não altere o código oficial além do patch, nem a API, os dados em `data/opengym/`, o importador Garmin ou o SSO.
4. Mantenha português brasileiro nos textos, contraste legível sobre o fundo nos temas claro e escuro, alvos de toque de pelo menos 44 px e navegação por teclado.
5. Cada tarefa precisa de teste Vitest novo ou ajustado. Rode também a suíte citada em [docker/server/opengym/README.md](../docker/server/opengym/README.md).
6. Validação visual em build de demonstração, a 390, 820, 1024 e 1280 px: no checkout upstream com o patch e a camada aplicados, rode `VITE_DEMO=1 npx vite build` e sirva a pasta `dist/`. Para ver em português, troque `"lang":"en"` por `"lang":"pt-BR"` em `localStorage.gym_state_v1` e recarregue.
7. Sem commit, push, merge, release ou deploy antes da AUR-024 e da autorização explícita do usuário.

### AUR-018 — Card Garmin

**Problema** — Em `GarminSummary.jsx`, quando a primeira consulta falha, `state` continua `null`. O card mostra ao mesmo tempo "Consultando sincronização…" e "Garmin indisponível…". O botão fica desabilitado em cinza, sem explicação.

**Requisitos**
- O card mostra um único estado por vez: consultando (só antes da primeira resposta); sem sessão (401); erro (com "Tentar de novo"); conectado, com a última consulta e o resultado; ou desconectado (com "Abrir conexão Garmin").
- O botão "Sincronizar agora" só aparece habilitado quando pode agir. Desabilitado, deve ter um motivo visível, como "Ative a atualização automática na conexão Garmin".
- O texto fixo de rodapé deve ter no máximo uma linha.
- Os erros continuam em `role="alert"`, sem duplicação.

**Aceite** — Teste com `fetch` simulado para 200 (conectado, automático ligado e desligado), 401, 500 e falha de rede. Em cada caso, o card exibe exatamente uma mensagem de estado.

### AUR-019 — Cards Aurora

**Arquivos** — `TrainingMetrics.jsx`, `WeeklyGoals.jsx`, `GarminSummary.jsx`, `training-metrics.css`, `aurora-upgrades.css` e testes.

**Requisitos**
- Passar `icon` (e `tint`, se preciso) ao `CardHead` nos cards Tempo, Calorias, Metas semanais e Garmin, usando nomes já existentes em `Icon.jsx`. Não adicionar biblioteca de ícones.
- Deixar uma frase curta por card e mover as regras (como semana de segunda a hoje, sessão contada uma vez, calorias só do Garmin, sem estimativas, zeros reais aceitos) para um `<details>` "Como é calculado". Nenhuma regra pode ser removida.
- Usar no máximo dois tamanhos de texto por card: o corpo e o `small`.
- Calorias sem dados no período vira uma linha compacta ("Sem calorias do Garmin neste período"), sem o bloco do gráfico.
- "Código desta versão" aparece uma vez por tela. Ele sai dos cards da Início e fica no fim da Visão geral das Estatísticas. A obrigação de oferecer o código-fonte (AGPL) continua atendida, e o `README.md` do openGym deve ser atualizado.

**Aceite** — Testes de ícone, de `<details>` presente, de calorias vazio compacto e de link único. Visualmente, nenhum card Aurora tem mais de duas linhas de texto auxiliar visíveis sem expandir.

### AUR-020 — Tempo e Calorias num painel

**Requisitos**
- Na Início, um painel "Tempo e calorias" com abas Tempo/Calorias e um único seletor de período (7, 30 ou 90 dias, ou Todos).
- Ordem dos painéis (`home-panels.js` e `auroraHomePanels` do perfil):
  - nova ID `metrics`, que ocupa a posição da primeira entre `minutes`/`calories` na ordem salva;
  - `minutes` e `calories` continuam aceitas na leitura e são convertidas sem duplicar;
  - ocultar o painel novo equivale a ocultar os dois antigos.
- Cálculos de `training-metrics.js` inalterados.

**Aceite** — Testes de migração da ordem: só `minutes`, só `calories`, ambas, nenhuma, ordem com IDs inválidas, e dois perfis separados. Testes de troca de aba e período. `HomePanels.test.jsx` continua passando.

### AUR-021 — Ordem da Visão geral das Estatísticas

**Requisitos** — Em `Stats.jsx`, pelo `charts.patch`, o bloco `aurora-stats-summary` (Metas e Tempo/Calorias) passa a ficar depois do resumo nativo da Visão geral (Treinos, Este mês, Peso 30 d, Total levantado), e não no topo da seção. O índice fixo e as âncoras das seções continuam iguais.

**Aceite** — Teste que localiza o resumo nativo antes do bloco Aurora na Visão geral. `Stats.ex-range.test.jsx` e `Stats.speed.test.jsx` continuam passando. `git apply --check` limpo.

### AUR-022 — Tablet e fundo

**Requisitos**
- A partir de 900 px, a Início usa duas colunas, com a agenda e o treino de hoje primeiro. A ordem de leitura e de tabulação segue a ordem salva dos painéis.
- Abaixo de 900 px, o layout atual fica inalterado. Somente a página Início muda: o `max-width` de 560 px do openGym continua nas demais páginas.
- O modo Organizar painéis funciona nas duas colunas, com arrastar, teclado e botões ↑/↓.
- O véu sobre `aurora-background.jpg` fica mais forte entre os cards, para que textos da foto não apareçam entre eles. A imagem fornecida pelo titular não é editada.

**Aceite** — Capturas a 820, 1024 e 1280 px nos temas claro e escuro, registradas no HANDOFF, e teste de que a ordem no DOM segue a preferência.

### AUR-023 — Sugestões ao openGym oficial

**Entregável** — Rascunho em `docs/OPENGYM-UPSTREAM.md`, com uma issue ou PR por item, cada uma com evidência e proposta. A publicação no GitHub do projeto é feita pelo usuário.

**Itens**
1. Em `frontend/src/locales/pt-BR.js` (linha ~1352), os dias da semana usam uma letra (`'Mo': 'S'`, `'Tu': 'T'`…). Isso gera "S T Q Q S S D", ambíguo na agenda da Início e no Plano. A proposta é usar "Seg Ter Qua Qui Sex Sáb Dom" ou duas letras.
2. Os nomes traduzidos repetem o original entre parênteses, como "Leg Press 45 Graus No Sled (Sled 45° Leg Press)".
3. No Plano, cada dia de descanso ocupa uma linha inteira. A proposta é usar linhas compactas.

Não criar patch local para esses itens sem decisão do usuário.

### AUR-024 — Fechamento da Release 53

**Requisitos**
- `VERSION` 53.0.0, `APP_BUILD=auroralab-53` e a tag da imagem `auroralab-opengym-web` atualizada em `compose.opengym.yaml`.
- `docs/RELEASE-53.md`, CHANGELOG, README, `docs/OPENGYM.md` e CONTEXT atualizados.
- Validação:
  - `node --test docker/server/opengym/test_metrics.mjs`;
  - Vitest da camada Aurora e das suítes citadas no README do openGym;
  - `docker compose build opengym-web`;
  - conferência visual da regra 6.
- Commit, merge, release e implantação somente com autorização explícita. Fazer backup antes e recriar apenas `opengym-web`. Dados e API não mudam.

**Aceite** — Release `v53.0.0` publicada, o HANDOFF com resultado, validação, limites e retorno, e a AUR-024 marcada como **Concluída**.

## AUR-025 — Nova numeração de versões

**Decisão do usuário (28/11/2026, opção 3)** — Os títulos das releases no GitHub foram renomeados: a antiga N passou a se chamar X.Y, com X = N ÷ 10 e Y = resto (53 → 5.3, 49 → 4.9, 5 → 0.5). As tags `vNN.0.0` continuam iguais. Como `v5.0.0` a `v9.0.0` já existem e correspondem às releases 0.5 a 0.9, as próximas tags usam um prefixo próprio, sem conflito.

**Situação de partida** — A 5.3 foi publicada antes desta tarefa, ainda no padrão antigo (`VERSION 53.0.0`, tag `v53.0.0`, `RELEASE-53.md`, imagem `auroralab-opengym-web:53.0.0`). Ela fica como histórico. O padrão novo começa na **5.4**.

### Convenção a partir da 5.4

| Item | Padrão | Exemplo |
| --- | --- | --- |
| `VERSION` e CHANGELOG | `X.Y.Z`. Z fica reservado para correções sem novidade | `5.4.0`, `## 5.4.0 — AAAA-MM-DD` |
| Tag Git | `aurora-X.Y.Z` | `aurora-5.4.0` |
| Título da release | `Aurora LAB X.Y — tema` | `Aurora LAB 5.4 — …` |
| Documento da release | `docs/RELEASE-X.Y.md` | `docs/RELEASE-5.4.md` |
| Imagens Docker locais | `auroralab-<serviço>:X.Y.Z` | `auroralab-opengym-web:5.4.0` |
| Cache do PWA e `APP_BUILD` | `auroralab-X.Y.Z` / `auroralab-X.Y` | `auroralab-5.4.0` / `auroralab-5.4` |

Tags históricas `vNN.0.0`, documentos `RELEASE-NN.md` e títulos antigos do CHANGELOG ficam como estão: não mover, apagar nem recriar tags.

### Requisitos

1. Criar `docs/VERSOES.md` com:
   - a convenção acima;
   - a tabela completa de correspondência (tag `vNN.0.0` → versão X.Y → documento da release, quando houver), incluindo `v53.0.0` → 5.3;
   - a explicação do conflito com `v5.0.0` a `v9.0.0`.
   Incluir links para ele no README, no CHANGELOG (nota no topo, sem reescrever entradas antigas), no CONTEXT e no ATUALIZACAO.
2. No `docs/ATUALIZACAO.md`, seção 8:
   - trocar o parágrafo da "convenção histórica" (`v12.0.0` → `v13.0.0`) pela nova convenção, com exemplo de `git tag -a aurora-5.4.0` e título "Aurora LAB 5.4";
   - corrigir os comandos que ainda usam a branch removida `marcelo` (linhas ~57 e ~114) para `rafael`.
3. `VERSION` continua `53.0.0` até a próxima release, que passa direto para `5.4.0`. Registrar isso no VERSOES.md, porque `5.4.0` é numericamente menor que `53.0.0`.
4. Procurar no repositório comparações ou ordenações de versão que quebrariam com `5.4.0 < 53.0.0`: scripts, testes, `sort -V`, `git describe` e checagens de atualização. A busca inicial do Claude Code não encontrou nenhum leitor programático de `VERSION`, mas é preciso confirmar. Isso inclui o retorno de imagem do deploy, que na 5.3 voltou à 47.0.0 numa tentativa.
5. Registrar o risco das imagens Docker: antes de usar tags `6.0.0` a `9.0.0` (a partir da série 6.0), conferir no servidor com `docker image ls 'auroralab-*'` se não existem imagens antigas com essas tags.
6. Os cabeçalhos internos das releases antigas no GitHub (por exemplo, a 49 ainda mostra "AuroraLAB 49.0.0" no corpo) ficam opcionais. Só editar com autorização do usuário.

### Aceite

- `docs/VERSOES.md` existe e tem uma linha por tag existente (`git tag -l 'v*'`).
- Todos os links relativos novos funcionam.
- O ATUALIZACAO não menciona mais `marcelo`.
- Nenhuma tag foi criada, movida ou apagada.
- `VERSION` continua `53.0.0`.
- O HANDOFF tem o resultado da busca do item 4.

## AUR-026 e AUR-027 — README em imagens e apresentação geral

**Proposta do usuário (28/11/2026)** — O README ajuda quem acabou de chegar a entender o Aurora LAB em poucos segundos, e a apresentação mostra como os módulos se conectam no uso diário. A primeira captura a preparar é a do MagicMirror, que serve de capa no GitHub e nos slides.

### Regras de privacidade (valem para as duas tarefas)

1. Todas as capturas públicas usam um perfil de demonstração, com agenda, lembretes, treinos, refeições, peso e leituras de energia fictícios.
2. Nenhuma imagem pode mostrar e-mails, chaves, tokens, IPs (local, Tailscale ou gateway), domínios `.ts.net`, hostnames reais, nomes de dispositivos, nomes reais de pessoas ou dados pessoais.
   - Onde o layout exige um valor, usar fictícios: IPs da faixa de documentação `192.0.2.x`/`198.51.100.x`, host `aurora-demo`.
3. Fontes de dados sintéticos já existentes:
   - MagicMirror: `docker/server/mirror/check_calendar.mjs` e `check_settings.mjs`;
   - openGym: build `VITE_DEMO=1`, idioma pt-BR, conforme a regra 6 da Release 5.3;
   - portal e Monitor: `status.json` simulado, sem tocar no Aurora Server.
4. Nenhuma captura é tirada da produção com dados reais. Antes de adicionar ao Git, conferir cada imagem ampliada e também os metadados (EXIF e nomes de arquivo).

### AUR-026 — README com 4 capturas

**Entregáveis**
- Seção **"Aurora LAB em imagens"** perto do início do README, logo depois da apresentação: uma captura principal e três complementares.
- Imagens em `docs/images/`, com nomes estáveis, sem a versão no nome. Mudar o nome quebraria links antigos.

| Arquivo | O que mostrar |
| --- | --- |
| `docs/images/magicmirror-agenda.png` (principal) | Tela inicial do MagicMirror com a agenda do dia: compromissos, lembretes, treinos e refeições. Mostra a integração entre os módulos |
| `docs/images/opengym-inicio.png` | Tela Início do openGym em duas colunas, com o painel Tempo e calorias da 5.3 |
| `docs/images/monitor-saude.png` | Resumo dos serviços, recursos e estado do backup |
| `docs/images/energia-historico.png` | Histórico de potência e simulação de custo, com um selo visível "Dados de demonstração" |

**Requisitos**
- Cada imagem tem uma legenda curta e texto alternativo descritivo em português (o `alt` não repete a legenda).
- A captura principal ocupa a largura do README. As três complementares ficam em grade (tabela de 3 colunas ou `<p>` com largura reduzida) e cada uma abre a imagem inteira.
- Tamanho:
  - desktop com no máximo 1600 px de largura e celular com 780 px;
  - cada arquivo com até ~400 KB (PNG otimizado; WebP só se o GitHub exibir corretamente);
  - total da pasta abaixo de 2 MB.
- Para manter o README fácil de percorrer, as capturas extras não entram nele: ficam na AUR-027.
- Tema escuro padrão, com textos legíveis na miniatura.

**Aceite**
- O README mostra as 4 imagens no GitHub, com legenda e `alt`, e os links relativos funcionam.
- O HANDOFF registra como cada captura foi gerada (dados, resolução, tema) e a conferência de privacidade de cada uma.
- Commit somente com autorização do usuário.

### AUR-027 — Apresentação de 8 slides

**Entregáveis** — `docs/apresentacao/aurora-lab.pptx` e `docs/apresentacao/aurora-lab.pdf`, gerado a partir do PPTX, mais as capturas complementares em `docs/apresentacao/imagens/`.

| Slide | Conteúdo e visual |
| --- | --- |
| 1. Aurora LAB | Capa com o MagicMirror e a frase "Agenda, treinos e monitoramento em um só portal." |
| 2. Como tudo se conecta | Diagrama simples: portal, autenticação central, módulos (MagicMirror, openGym, Mealie, Monitor, Energia e demais) e Aurora Server. Desenhado com formas editáveis no PowerPoint, não como imagem |
| 3. Sua rotina no MagicMirror | Print da agenda com três chamadas: compromissos e lembretes, treinos e refeições |
| 4. Treinos no openGym | Print da tela Início e detalhe de Tempo e calorias. Explica o papel do Garmin na importação: somente leitura, sem calorias estimadas |
| 5. Operação do servidor | Print do Monitor com serviços, recursos e backup |
| 6. Energia e autonomia | Print do histórico e da simulação, separando as leituras medidas no notebook das estimativas de custo pela tarifa |
| 7. Uso no celular e no tablet | Duas capturas lado a lado mostrando como o layout se adapta e como o PWA aparece no uso diário |
| 8. Código, releases e documentação | Links para o repositório, a documentação e a release 5.3 (tag `v53.0.0`) |

**Requisitos**
- Formato 16:9, com identidade visual da skill `skills/aurora-visual` (cores e tipografia do tema Aurora).
- No máximo uma ideia por slide, com títulos curtos e texto mínimo. Os detalhes vão nas notas do apresentador.
- As mesmas regras de privacidade, com as capturas extras geradas pelos mesmos dados de demonstração.
- Os textos devem ser editáveis: nada de slides inteiros como imagem.
- Usar fontes que o PDF incorpore corretamente.
- Os links do slide 8 devem ser clicáveis no PPTX e no PDF.
- O PDF tem 8 páginas e é conferido página a página, sem texto cortado ou sobreposto.

**Aceite**
- PPTX abre sem aviso de reparo, e o PDF tem 8 páginas legíveis.
- O HANDOFF registra a conferência visual e a de privacidade.
- Decidir com o usuário se os arquivos ficam no repositório ou só como anexo de release (o PPTX com imagens pode passar de alguns MB). Commit somente com autorização.

## AUR-028 — Ajustes nas capturas públicas

**Origem** — Revisão do Claude Code em 28/11/2026 sobre `rafael` em `9e995f7`. Privacidade aprovada: IPs aparecem como "—", host `aurora-demo`, rede "Rede de demonstração" e PNG sem metadados. Os ajustes abaixo são de qualidade.

### Problemas encontrados

1. **`docs/images/magicmirror-agenda.png` (capa)** — Na semana de 22 a 28/11, só sexta e sábado têm itens, 4 no total, e quase todo o calendário fica vazio. Os painéis "Histórico de exercícios" (sem gráfico) e "Feed de notícias" ("Nenhuma notícia na demonstração") também aparecem vazios.
2. **Selo "Dados de demonstração"** — No MagicMirror, cobre o botão do canto superior direito. Em `energia-historico.png`, cobre o rótulo "Bateria · configurar" do card da bateria.
3. **`docs/images/monitor-saude.png`** — "Alertas do servidor" mostra "Monitor de alertas indisponível; tente novamente", e o gráfico "Histórico do Servidor" está vazio. Para quem chega ao README, isso passa a ideia de um sistema com falha.

### Requisitos

1. **Agenda da capa**
   - Ter itens em pelo menos 5 dos 7 dias da semana mostrada, com as quatro fontes visíveis: compromissos, lembretes com horário, treinos openGym/Garmin e refeições Mealie. Um feriado fictício é opcional.
   - Ter um dia com mais itens que o limite da célula, para mostrar o indicador ＋N.
   - Preencher "Histórico de exercícios" com 7 dias de minutos fictícios.
   - Preencher o "Feed de notícias" com 3 ou 4 manchetes fictícias e genéricas, sem marcas ou veículos reais.
   - Manter o horário e a data coerentes com a semana exibida.
2. **Selo** — Posicionar o selo num canto sem controles, ou como faixa no rodapé da captura, sem cobrir botões, rótulos ou valores. Ele precisa continuar visível na miniatura do README. Usar o mesmo padrão nas 4 imagens e nas capturas da apresentação.
3. **Monitor**
   - Simular a resposta dos alertas, com o estado "Nenhum alerta ativo" e o histórico de recuperações fictício.
   - Preencher "Histórico do Servidor" com uma série fictícia de CPU, RAM e temperatura.
   - Continuar sem IPs, gateway, hostname real ou nomes de dispositivos.
4. **Apresentação** — Trocar nos slides 1, 3, 5 e 6 as capturas pelas novas, gerar de novo `docs/apresentacao/aurora-lab.pdf` (8 páginas, links do slide 8 funcionando) e manter os mesmos nomes de arquivo, para não quebrar os links do README.
5. **Destino do PPTX** — Hoje `docs/apresentacao/aurora-lab.pptx` e `docs/apresentacao/imagens/` estão como não rastreados no DEV. Perguntar ao usuário antes de concluir e aplicar a escolha:
   - (a) commitar o PPTX e as imagens complementares;
   - (b) anexar o PPTX à release correspondente e não versioná-lo;
   - (c) incluir `docs/apresentacao/*.pptx` e `docs/apresentacao/imagens/` no `.gitignore` e manter só o PDF.
6. Mesmas regras de privacidade e de tamanho da AUR-026: até ~400 KB por imagem e menos de 2 MB em `docs/images/`.

### Aceite

- As 4 imagens do README e o PDF foram refeitos, com os mesmos nomes de arquivo.
- Na capa, há itens em pelo menos 5 dias e as quatro fontes aparecem.
- Nenhum selo cobre controles ou textos.
- O Monitor não mostra mensagens de indisponibilidade nem gráficos vazios.
- `git status` sem arquivos não rastreados em `docs/apresentacao/` depois da escolha do usuário.
- O HANDOFF registra a nova conferência visual e a de privacidade de cada imagem.
- Commit somente com autorização.

## AUR-029 a AUR-036 — Retirada do Jarvis e melhorias do projeto

**Origem** — Análise do Claude Code em 28/11/2026 sobre `rafael` em `5e8fe23`, também publicada no documento [Aurora LAB — Retirada do Jarvis e melhorias propostas](https://claude.ai/artifact/45FVCP8YfrsUgXHe4uJZPA). As regras comuns da Release 5.3 continuam valendo: registrar no TASKS e no HANDOFF antes de editar, não fazer commit, deploy ou exclusão de dados sem autorização e seguir a numeração do [VERSOES.md](VERSOES.md).

### AUR-029 — Retirar o Jarvis

**Escopo** — O Jarvis aparece em 57 arquivos. Os 8 serviços estão em `compose.javis.yaml`: `javis`, `javis-ai-egress`, `javis-web`, `javis-mcp`, `javis-fitness`, `javis-food`, `javis-print` e `javis-finance`.

| Onde | O que sai |
| --- | --- |
| Compose | `compose.javis.yaml` e `docker/server/javis/` inteiros |
| Login e gateway | `render_gateway.py` (porta 7777, `X-Aurora-Require-Javis`, `/auth/internal/javis`), `server.py` (regra de administrador e segredo do conector), `prepare.py` (`_javis_proxy_secret`, `_javis_connector_secret`) e a porta `127.0.0.1:7777` do `compose.auth.yaml`, se for exclusiva do Javis |
| Portal | Ícone e link "Javis OS" no `site/aurora-layout.js` e a rota no `site/service-worker.js` |
| MagicMirror | `javis` em `SHORTCUTS` (`settings.py`), o atalho no `MMM-Aurora.js` e no CSS, e a opção em `mirror-config.html`/`.js` |
| Nginx e monitor | `/javis` em `docker/server/nginx.conf` e em `monitor.py` |
| Backup e restauração | `javis-app/state` em `backup.py` e a conferência do Javis em `restore_check.py` |
| Testes | Casos do Javis em `test_auth.py`, `test_settings.py`, `test_operations.py`, `check_calendar.mjs` e `check_settings.mjs` |
| Documentação | Seção do README, `JAVIS.md` (mover para o histórico ou remover, com nota no CHANGELOG), ESTRUTURA e MAGICMIRROR. As `RELEASE-*.md` antigas ficam como estão |

**Requisitos**
1. **Dados.** Antes de qualquer alteração em produção, perguntar ao usuário qual opção vale para `data/javis/` (estado, cofre de notas `brains/auroralab`, `claude-auth` e `codex-auth`) e para `secrets/javis/`:
   - (a) arquivar tudo num `.tar.gz` com SHA-256, fora do webroot, e depois apagar;
   - (b) exportar só as notas em Markdown e apagar o resto;
   - (c) apagar sem guardar.
   Enquanto não houver resposta, a tarefa fica **Bloqueada** nessa etapa. O código pode ser preparado no DEV.
2. **Preferências salvas.** Configurações do Mirror que já tenham o atalho `javis` continuam válidas: o atalho é descartado na leitura sem quebrar os outros, com teste de migração.
3. **Produção**, nesta ordem:
   - backup com restauração isolada;
   - tirar `compose.javis.yaml` do `COMPOSE_FILE`;
   - `docker compose config --quiet`;
   - parar e remover só os containers do Javis, nunca `down -v`;
   - recriar `auth-gateway`, `auth`, `magicmirror` e Nginx, se mudarem;
   - tratar os dados conforme a opção escolhida;
   - remover as imagens `auroralab-javis-*` só depois de confirmar que tudo está saudável.
4. **Chave da Gemini.** Registrar no HANDOFF e no RELEASE que o usuário precisa revogar a chave no Google AI Studio. A tarefa não faz isso pelo usuário.
5. **Sem referências ativas.** `grep -ri "javis\|jarvis"` deve mostrar apenas histórico: CHANGELOG, `RELEASE-*.md` antigas, HANDOFF e VERSOES.

**Aceite** — Testes de autenticação, Mirror e operações passando sem os casos do Javis. Nenhum link ou atalho para `/javis`, que passa a responder 404. Backup e restauração isolada aprovados sem o Javis. Dados tratados conforme a opção do usuário e registrados no HANDOFF.

### AUR-030 — Cópia de backup fora do servidor

**Situação hoje** — `AURORASERVER.md` diz que o backup não tem criptografia, cópia externa nem retenção automática.

**Requisitos**
1. Perguntar ao usuário o destino e quem guarda a chave. Os destinos possíveis são o PC DEV pelo Tailscale ou um armazenamento em nuvem. A chave nunca fica só no servidor, e o procedimento de recuperação dela precisa estar escrito.
2. Cópia diária criptografada (`restic` ou `age` + `rclone`), a partir do arquivo já verificado pelo `backup.py`, sem descriptografar fora do destino.
3. Retenção de 7 diários, 4 semanais e 6 mensais, tanto local quanto no destino.
4. Teste de restauração mensal a partir da cópia externa, com o mesmo `restore_check.py`.
5. Estado da cópia externa (última cópia, tamanho e resultado) em `/api/fitness-backup.json` ou num endpoint próprio, exibido no card Backup do Monitor.
6. Atualizar `AURORASERVER.md` e `ATUALIZACAO.md`.

**Aceite** — Uma cópia criptografada no destino e uma restauração isolada feita a partir dela, registradas no HANDOFF. A retenção foi testada com datas simuladas. Nenhum segredo foi parar no Git.

### AUR-031 — Testes automáticos no GitHub

**Requisitos**
- Criar `.github/workflows/ci.yml`, disparado em push na `rafael` e em PR para a `main`, com:
  - os testes Python de `docker/server` e de `docker/server/auth`, `mirror` e `javis` (este só enquanto existir);
  - `node --check` e as checagens `check_*.mjs`;
  - `node --test` das métricas do openGym;
  - `git apply --check` do `charts.patch` sobre o commit upstream fixado;
  - Vitest da camada Aurora;
  - `docker compose config --quiet` com variáveis de exemplo.
- Nenhum segredo real. Use fixtures.
- Selo de status no README.

**Aceite** — Workflow verde na `rafael`. Uma falha proposital, que não chega a ser commitada, deixa o job vermelho. Tempo total documentado.

### AUR-032 — Script único de implantação

**Problema** — Na 5.3, o deploy voltou sozinho para a imagem 47.0.0 porque checou a porta errada.

**Requisitos**
- `scripts/deploy.sh <serviço…> <versão>` executa, nesta ordem:
  - backup verificado;
  - build;
  - recriação só dos serviços informados;
  - checagem de saúde pela porta que o próprio container declara;
  - retorno automático para a imagem anterior se falhar;
  - resumo pronto para colar no HANDOFF.
- O script recusa rodar com alterações locais não commitadas ou com `COMPOSE_FILE` inválido.
- Modo `--dry-run`.

**Aceite** — Testes do script com Docker simulado: sucesso, falha de saúde com retorno e falha de build. Seção 8 do ATUALIZACAO atualizada para usar o script.

### AUR-033 — Avisos no celular

**Requisitos**
1. Perguntar ao usuário se o ntfy fica autohospedado (novo serviço no Compose, atrás do login único) ou se usa o ntfy.sh com tópico secreto.
2. O `alerts.py` envia aviso quando:
   - um serviço fica offline por mais de 2 minutos;
   - o disco passa de 90%;
   - o backup falha ou atrasa mais de 36 h;
   - o serviço volta.
   Sem repetir o mesmo aviso em menos de 1 hora.
3. O tópico e o token ficam em `secrets/` e nunca entram no Git.
4. Botão "Enviar aviso de teste" no Monitor, só para o administrador.

**Aceite** — Testes com envio simulado para cada caso, incluindo a regra de não repetir. Um aviso real recebido pelo usuário, registrado no HANDOFF.

### AUR-034 — Aposentar o Fitness legado

**Requisitos**
1. Confirmar com o usuário que o Fitness original não é mais usado.
2. Levantar no servidor o último acesso a `/fitness`, `/fitness-api` e `fitness*.html` pelos logs do Nginx.
3. Arquivar os dados (`backend/` SQLite e `/api/fitness-backup.json`) como na opção (a) da AUR-029.
4. Retirar o backend PHP, as três páginas, os scripts e CSS exclusivos, as rotas do Nginx, os itens do service worker e os testes, mantendo o portátil (`compose.yaml`) funcionando ou declarando a retirada dele.
5. O estado do backup hoje vem de `/api/fitness-backup.json`. Ele precisa ser mantido ou renomeado sem quebrar o Monitor.

**Aceite** — Portal e Monitor sem links para o Fitness, `/fitness` responde 404 ou redireciona para o openGym, testes passando, dados arquivados com SHA-256.

### AUR-035 — Organizar a documentação

**Requisitos**
- Mover as 31 `docs/RELEASE-*.md` para `docs/releases/`, corrigindo todos os links internos (README, CHANGELOG, VERSOES, CONTEXT e HANDOFF).
- Deixar no README só o que o projeto faz hoje e como começar, com o histórico apontando para o CHANGELOG.
- Mover para `docs/handoff/2026-11.md` as entradas do `HANDOFF.md` anteriores à última release, deixando no principal só o estado atual e o link para o arquivo.
- Atualizar o AGENTS.md, se ele citar caminhos.

**Aceite** — Nenhum link relativo quebrado, verificado por script. README com no máximo cerca de metade do tamanho atual. HANDOFF principal com menos de 10 KB.

### AUR-036 — Verificação mensal das dependências

**Requisitos**
- Uma tarefa recorrente (Renovate, Dependabot ou script com relatório) lista as versões novas e os avisos de segurança de:
  - openGym (commit fixado em `2d70e026`);
  - MagicMirror, Mealie e Actual;
  - imagens base (`python`, `node`, `nginx`);
  - `package-lock.json`.
- O relatório vai para o usuário decidir. Nenhuma atualização é aplicada automaticamente.

**Aceite** — Primeiro relatório gerado e registrado no HANDOFF, com a fonte de cada versão.

## AUR-037 — Excluir de vez o código do Fitness legado

**Origem** — Em 28/11/2026, o usuário confirmou que não usa mais o Fitness legado e autorizou a exclusão. A AUR-034 já fez a parte de produção no perfil servidor:
- dados arquivados, com SQLite e SHA-256 conferidos;
- `/fitness-api` responde 404;
- as páginas antigas redirecionam para `/opengym`.

O código continua no repositório, porque o modo portátil (`compose.yaml`) ainda usa o PHP.

**O que sai**

| Onde | Itens |
| --- | --- |
| Backend | Pasta `backend/` inteira (PHP, migrations, seeds, Repositories, testes) |
| Portal | `site/fitness.html`, `fitness-planos.html` e `fitness-exercicios.html`, mais os `.js` e `.css` exclusivos (`fitness.js`, `fitness-guided.js`, `fitness-plan-card.js`, `fitness-planos.*`, `fitness-exercicios.*` e `fitness.css`, se nada mais o usar) e as entradas no APP_SHELL do `site/service-worker.js` |
| Modo portátil | Serviço `php` do `compose.yaml`, `docker/php-entrypoint.sh`, o que for só do PHP no `docker/Dockerfile` e no `docker/nginx.conf`, e o volume `./data:/var/lib/fitness` |
| Servidor | Referências restantes em `monitor.py`, `backup.py`, `restore_check.py`, `offsite_backup.py`, `prepare.sh`, `mirror/api.py`, `MMM-Aurora.js`, nas checagens do gateway e do service worker e nos testes |
| Documentação | README (seção "Execução portátil" e menções ao Fitness), ESTRUTURA, ATUALIZACAO e AURORASERVER. CHANGELOG, `docs/releases/` e `docs/handoff/` ficam como histórico |

**Requisitos**
1. **Modo portátil.** Sem o Fitness, o `compose.yaml` fica só com o portal estático, que não tem dados de status fora do servidor. Em 30/11/2026 o usuário escolheu a opção (b):
   - (a) retirar o modo portátil por completo (`compose.yaml`, `docker/Dockerfile`, `docker/nginx.conf` e a seção do README). É a recomendação do Claude Code;
   - (b) manter um portátil só com o portal estático, sem PHP.
2. **Separar o legado do openGym.** Nem todo "fitness" no código é o legado. Exemplos: o estado do backup em `/api/fitness-backup.json`, que o Monitor lê, e as métricas de treino do Mirror vindas do openGym/Garmin. Para cada referência, decidir entre remover, renomear ou manter. Se um endpoint for renomeado, manter o nome antigo como apelido até a release seguinte, para não quebrar o Monitor em produção.
3. **Backups antigos.** O `restore_check.py` continua aceitando backups antigos que contêm o banco do Fitness, como já faz com o Jarvis. Backups novos não exigem nem coletam o Fitness.
4. **Rotas.** O Nginx de produção mantém o redirecionamento de `/fitness*` para `/opengym` e o 404 em `/fitness-api` por pelo menos uma release, para links e PWAs antigos.
5. **Limpeza local.** Apagar as pastas `__pycache__` não rastreadas no DEV, inclusive as de `docker/server/javis/`, que sobraram da AUR-029. Confirmar que estão no `.gitignore`.
6. **Testes.** CI (AUR-031) verde, sem os testes PHP e sem os casos exclusivos do Fitness.

**Aceite**
- `grep -ri "fitness"` só encontra o histórico (CHANGELOG, `docs/releases/`, `docs/handoff/`), os redirecionamentos do item 4, a compatibilidade de backups antigos e os nomes mantidos de propósito pelo item 2, cada um explicado no HANDOFF.
- Monitor e card de Backup funcionando em produção.
- Workflow do GitHub verde.
- Modo portátil retirado ou funcionando, conforme a escolha do usuário.
- Nenhum dado arquivado foi apagado.

## AUR-038 — Pontos de conferência após a 5.6

**Origem** — Revisão do Claude Code em 30/11/2026 sobre `rafael` em `4e5d0e1`, depois da publicação da release `aurora-5.6.0`. Todas as tarefas anteriores estão concluídas, mas dois pontos ficaram sem dono.

### 1. Versão registrada no Aurora Server

**Situação** — A última entrada do HANDOFF da 5.6 diz que "o servidor registra 5.5.0", embora os arquivos da 5.6 (portal, ntfy, script de implantação e retirada do Fitness) já estejam em produção.

**Requisitos**
1. Conferir no servidor, sem alterar nada:
   - o `VERSION` do checkout de produção;
   - o commit em uso (`git rev-parse HEAD` e `git status --short`);
   - as tags das imagens em execução (`docker compose ps` e `docker image ls 'auroralab-*'`);
   - o que o Monitor e o portal exibem como versão.
2. Comparar com `aurora-5.6.0` (`39f1c41`) e registrar no HANDOFF cada diferença encontrada.
3. Se só o registro estiver atrasado, atualizar o checkout de produção para `aurora-5.6.0` pelo procedimento do ATUALIZACAO. Usar `git pull --ff-only` e nunca `reset --hard`. Se o checkout estiver sujo ou divergente, parar e perguntar ao usuário.
4. Se algum serviço estiver numa imagem anterior à esperada, apontar qual e recriar só ele pelo `deploy.sh`, com autorização.

**Aceite** — O servidor registra `5.6.0`, no checkout em `39f1c41` ou posterior, e o HANDOFF mostra a comparação de antes e depois.

### 2. Atualização de segurança do Mealie e do Actual

**Situação** — O [relatório de dependências de 29/11/2026](dependencias/2026-11-29.md) apontou:

| Serviço | Versão atual | Avisos (Trivy) | Disponível |
| --- | --- | --- | --- |
| Mealie | `v3.29.0` | 685, sendo 148 altos ou críticos | [v3.31.0](https://github.com/mealie-recipes/mealie/releases/tag/v3.31.0) |
| Actual | `26.10.0` | 191, sendo 44 altos ou críticos | [v26.11.0](https://github.com/actualbudget/actual/releases/tag/v26.11.0) |

**Requisitos**
1. Ler as notas de versão oficiais entre a versão atual e a nova de cada projeto. Registrar no HANDOFF:
   - migrações de banco;
   - mudanças de configuração ou de variáveis;
   - mudanças que afetem o SSO (`auroralab-mealie-sso` e `auroralab-actual-sso`) e a leitura de refeições pela agenda do MagicMirror.
2. Trocar a tag e o digest em `compose.mealie.yaml` e `compose.actual.yaml`, obtendo o digest da imagem oficial nova. Não usar tag móvel sem digest.
3. Validar no DEV ou em staging, com dados sintéticos:
   - login pelo SSO nos dois;
   - refeições do Mealie na agenda do Mirror;
   - `docker compose config --quiet`;
   - CI verde.
4. Gerar o relatório de dependências de novo e registrar a queda dos avisos. Os avisos que continuarem também ficam registrados, porque nem todos dependem do Aurora LAB.
5. Produção, com autorização explícita do usuário:
   - `deploy.sh` com os serviços `mealie` e `actual` e os serviços SSO que mudarem, com backup e restauração isolada antes;
   - checagem de saúde de cada um;
   - o retorno automático fica disponível.
   É o primeiro uso real do script: registrar no HANDOFF qualquer ajuste que ele precisar.
6. Release `aurora-5.7.0` com título "Aurora LAB 5.7 — …", `VERSION`, CHANGELOG e `docs/releases/RELEASE-5.7.md`, conforme o [VERSOES.md](VERSOES.md).

**Aceite**
- Mealie em v3.31.0 e Actual em 26.11.0 em produção, saudáveis.
- Login pelo SSO e refeições na agenda funcionando.
- Novo relatório de dependências comparado com o de 29/11.
- Release 5.7 publicada.
- O HANDOFF registra o uso do `deploy.sh`, com o resultado da checagem de saúde e se houve retorno.

## AUR-040 — Testes automáticos do modo por pacote

**Origem** — Revisão do Claude Code em 01/12/2026 sobre `rafael` em `d6822d8`. O modo por pacote (`package_files` e `deploy_package` em `scripts/deploy.py`) implantou a 5.8 em produção. Mesmo assim, `scripts/test_deploy.py` tem só os 4 testes do modo por checkout, e nenhum teste da CI exercita `--package`, `--manifest-sha256` ou o `SHA256SUMS`. A validação anterior foi uma simulação manual registrada no HANDOFF.

### Requisitos

1. Acrescentar testes ao `scripts/test_deploy.py`, ou a um `test_deploy_package.py` na mesma pasta, que a CI já descobre. Usar o mesmo Docker simulado dos testes atuais e só diretórios temporários.
2. Cenários mínimos:
   - **Sucesso** — Pacote válido com `VERSION` e arquivos: o backup verificado vem antes da cópia, só os serviços informados são recriados e o `VERSION` é gravado só depois das checagens de saúde.
   - **Manifesto com hash errado** — Recusa antes de qualquer cópia, parada de serviço ou backup, sem nenhuma alteração no destino.
   - **Arquivo diferente do manifesto** — O SHA-256 de um arquivo não confere: a recusa acontece antes de copiar.
   - **Caminho proibido** — Entradas com `..`, caminho absoluto, link simbólico para fora do pacote, ou alvos como `data/` e `secrets/`, se o script os proibir: todas recusadas, sem tocar fora da raiz.
   - **Falha de saúde** — Arquivos, configurações e imagens anteriores restaurados, `VERSION` inalterado e código de saída diferente de zero.
   - **Simulação (`--dry-run`)** — Nada é copiado, parado ou recriado.
   - **Argumentos** — `--package` sem `--manifest-sha256` (e o contrário) é recusado. `VERSION` do pacote diferente da versão informada também é recusado.
3. Os testes rodam em Python 3.11 ou superior, a versão da CI. Registrar essa exigência no `docs/ATUALIZACAO.md`, porque `unittest` com `enterContext` falha no 3.10.
4. Não mudar o comportamento do script, salvo um defeito que os testes revelem. Nesse caso, corrigir com teste próprio e registrar no HANDOFF.
5. **`sudo` em produção** — Documentar no `docs/ATUALIZACAO.md` que os comandos administrativos do Aurora Server são executados pelo usuário e que os agentes só fazem conferências sem `sudo`. Registrar quais conferências ficam de fora por isso (estado dos containers, `docker compose ps` e imagens em uso) e como o usuário as faz depois de cada implantação.

### Aceite

- CI verde com os novos testes, e o número de testes do `deploy` registrado no HANDOFF.
- Uma alteração proposital no `package_files`, como pular a verificação do hash, faz pelo menos um teste falhar. Testar só localmente, sem commit.
- `docs/ATUALIZACAO.md` atualizado com a exigência de Python e a regra do `sudo`.

## Release 5.9 — Escopo acordado em 04/12/2026

1. **AUR-041.** Diagnosticar por que os backups locais mais novos não têm recibo de chegada ao PC. Validar o recebimento de um arquivo novo e restaurá-lo em ambiente isolado a partir da cópia do PC. Rafael mantém a chave privada.
2. **AUR-042.** Identificar usuários e serviços que escrevem em /srv/auroralab. Remover a escrita ampla na raiz e verificar o acesso esperado dos serviços e do processo de implantação.
3. **AUR-043.** Revisar e atualizar openGym 1.4.6, Mealie 3.32.0, Manyfold 0.154.4, Redis 7.4.12, Nginx estável 1.30.8, Tailscale 1.106.4, Portainer CE 2.45.4 LTS e Docker Engine 29.10.1. As versões refletem o levantamento de 04/12 e devem ser rechecadas na execução. Validar SSO e personalizações do openGym, refeições na agenda do MagicMirror, compatibilidade Manyfold/Redis e continuidade do acesso administrativo durante as mudanças de infraestrutura.

## Release 6.0 — Manyfold e Samba saem, OpenCloud e Home Assistant entram (AUR-045 a AUR-051)

**Pedido do usuário (05/12/2026).**
1. Remover o Manyfold.
2. Remover o Samba e migrar os backups para uma pasta no OpenCloud.
3. Instalar o Home Assistant, verificando as integrações com o calendário.
4. Instalar o OpenCloud como gerenciador de arquivos do servidor.

Plano escrito pelo Claude Code sobre `rafael` em `177a588` (5.9.1), com pesquisa em fontes oficiais nesta data. "Open claude" foi interpretado como **OpenCloud** (opencloud.eu). Confirme com o usuário na AUR-045.

**Numeração.** É a versão seguinte à 5.9: `VERSION 6.0.0`, tag `aurora-6.0.0`, título "Aurora LAB 6.0 — …" e `docs/releases/RELEASE-6.0.md`. O [VERSOES.md](VERSOES.md) pede conferir, antes de usar `6.0.0` em imagens, se o servidor não tem imagens antigas com essa tag.

### Regras comuns a toda a release

1. Siga o [AGENTS.md](../AGENTS.md) e o fluxo das releases anteriores. Antes de editar, marque **Em andamento** aqui e registre no HANDOFF os arquivos previstos.
2. Nenhum dado é apagado sem cópia verificada:
   - toda remoção arquiva antes em `/var/backups/aurora-<serviço>/`, com SHA-256 e conferência por `tar --compare` ou lista de hashes;
   - nunca use `docker compose down -v`.
3. Produção só pelo `scripts/deploy.sh --package`, com backup e restauração isolada antes e retorno automático. Toda etapa de produção espera autorização explícita do usuário. Os comandos com `sudo` seguem a regra do [ATUALIZACAO.md](ATUALIZACAO.md).
4. Imagens fixadas por versão **e** digest, obtidos da fonte oficial na data da execução, nunca de memória. Registre a fonte no HANDOFF.
5. Os serviços novos ficam publicados só em `127.0.0.1` e chegam aos aparelhos pelo Tailscale Serve, nunca em `0.0.0.0`. Cada serviço tem limite de memória, `no-new-privileges`, `cap_drop` mínimo e healthcheck.
6. Tudo o que for removido some do portal, do menu, do service worker, do monitor, do backup, da restauração, do SSO (`APPS`, `APP_PORTS`, `apps.json`, grants), dos testes e da documentação ativa. A restauração continua aceitando backups antigos que contenham o serviço, como já acontece com Javis e Fitness.
7. A CI precisa ficar verde a cada etapa. Os testes novos ficam na mesma pasta dos existentes, para a CI descobrir.
8. Memória: o servidor tem 11 GB de RAM. Hoje o Manyfold tem limite de 3 GB e o Redis dele, 192 MB. Depois da release, a soma dos limites não pode passar de 8 GB, deixando folga para o sistema.

### AUR-045 — Preparação

**05/12/2026.** O pedido para executar o plano todo foi interpretado como autorização para seguir as opções recomendadas D1(a), D2(a), D3(a) e D4(a). A migração cobre o compartilhamento `Prints`; os backups do sistema com segredos permanecem no destino protegido.

**Decisões do usuário.** Pergunte antes de implementar e registre as respostas aqui e no HANDOFF. Cada uma tem a opção recomendada.

| ID | Decisão | Opções | Recomendação |
| --- | --- | --- | --- |
| D1 | Login do OpenCloud | (a) contas do próprio OpenCloud (IdP interno), acesso só pelo Tailscale; (b) também atrás do login único do Aurora, com dois logins e só pelo navegador; (c) o Aurora vira provedor OIDC para o OpenCloud | **(a)**. O OpenCloud só autentica por OIDC (IdP interno ou externo, como Keycloak). O login único do Aurora não é OIDC, então (b) bloquearia os apps de celular e desktop, e (c) é um projeto à parte |
| D2 | O que vai para o OpenCloud | (a) só o conteúdo do compartilhamento Samba `Prints` (`data/prints`, cerca de 198 MB de arquivos da impressora e pacotes antigos); (b) também os backups do sistema (`/srv/auroralab/backups`) | **(a)**. Os backups do sistema contêm `secrets/` e não devem ficar num gerenciador de arquivos acessível pela web. Se o usuário quiser vê-los, só uma lista somente leitura, sem os arquivos |
| D3 | Acesso ao Home Assistant | (a) navegador pelo login único do Aurora e app Companion com login próprio do HA, ambos pelo Tailscale; (b) só pelo navegador | **(a)**. O app Companion não passa por um portão com cookie |
| D4 | Modelos do Manyfold | (a) copiar a biblioteca para a pasta `Arquivo/Manyfold` no OpenCloud e arquivar o banco; (b) só arquivar em `/var/backups` | **(a)**. Hoje `data/manyfold` tem menos de 1 MB |

**Inventário e linha de base**
1. Rode o diagnóstico somente leitura (`aurora-diagnostico.sh`, entregue pelo Claude Code em 01/12) e guarde o relatório fora do Git. Ele vira a comparação do fechamento.
2. Confira e registre:
   - quem usa o Samba hoje (sessões ativas com `smbstatus`, se houver; unidades mapeadas no Windows do usuário);
   - o conteúdo e o tamanho de `data/prints` e `data/manyfold/library`;
   - as portas do `tailscale serve status`;
   - imagens com tag `6.0.0` no servidor.
3. **Plano de portas do Tailscale Serve.** Ficam 443 (portal), 5006, 8081, 8446, 9090 e 9925. Saem 3214 (Manyfold) e 7777 (rota antiga do Javis). Entram 8123 (Home Assistant nativo), 8124 (entrada pelo login único) e 9200 (OpenCloud). Portas 8123 e 8124 têm rotas independentes para preservar o acesso do Companion com a conta nativa.

### AUR-046 — Remover o Manyfold

1. Arquive `data/manyfold/` (config com SQLite, library e plugins), `data/manyfold-redis/`, `secrets/manyfold.env` e `secrets/sso/manyfold.env` em `/var/backups/aurora-manyfold/`, com SHA-256. Se D4 = (a), copie a `library/` para o OpenCloud depois da AUR-047.
2. Retire `compose.manyfold.yaml` do repositório e do `COMPOSE_FILE`. Pare e remova só `manyfold` e `manyfold-redis`, depois as redes `auroralab_manyfold` e `auroralab_manyfold-backend`.
3. **Login único:**
   - remover `manyfold` de `APPS` (`store.py`), `APP_PORTS` (`server.py`), `render_gateway.py`, `apps.json`, `app.js` e da preparação;
   - criar uma migration que apague só os grants do `manyfold`, como a migration 2 da Release 31 fez com o Home Assistant;
   - testes de que usuários, sessões e os demais grants ficam intactos.
4. **Portal:** `/manyfold` responde **410**, como na retirada do Home Assistant. Tire o item de `aurora-layout.js` e do service worker, e atualize o nome do cache.
5. **Monitor, backup e restauração:** tire a checagem da porta 3214 e o bloco do `backup.py` que consulta `http://manyfold:3214/models`. O `restore_check.py` continua aceitando backups antigos com Manyfold.
6. Retire o `tailscale serve` da porta 3214. As imagens antigas do Manyfold e do Redis só são removidas depois da validação em produção.

**Aceite.** Testes de SSO, monitor, backup e restauração verdes. `/manyfold` responde 410. Os grants dos outros apps estão intactos. O arquivo do Manyfold tem SHA-256 conferido.

### AUR-047 — Instalar o OpenCloud

**Fonte.** [docs.opencloud.eu](https://docs.opencloud.eu/docs/admin/maintenance/upgrade). Em 05/12/2026, os canais **Production** eram 9.1.x, 7.2.x e 4.0.x, e o mais recente era [v9.1.1](https://github.com/opencloud-eu/opencloud/releases/tag/v9.1.1) (17/11/2026). Use a última **9.1.x Production** da imagem `opencloudeu/opencloud`, não a `opencloud-rolling`.

1. Crie `compose.opencloud.yaml` com um único container (`opencloud`):
   - porta `127.0.0.1:9200:9200`;
   - `OC_URL=https://<host-tailscale>:9200`, com o mesmo endereço que o navegador e os apps vão usar;
   - limite de 1,5 GB de memória.
2. **Armazenamento PosixFS** (padrão) em `data/opencloud/data`, com a configuração em `data/opencloud/config`.
   - Use o modo não colaborativo, sem `STORAGE_USERS_POSIX_WATCH_FS`.
   - A importação de arquivos fica na AUR-048, com o OpenCloud parado. A documentação de PosixFS pede parar o serviço antes de mudanças externas e preservar atributos estendidos e permissões.
3. **Login conforme D1.**
   - Com (a): IdP interno, conta administradora criada pelo usuário no primeiro acesso, com a senha digitada por ele. Contas para os perfis da família, se o usuário quiser.
   - Não use `PROXY_ENABLE_BASIC_AUTH` nem desligue a verificação TLS.
4. **Tailscale Serve:** `--https=9200 http://127.0.0.1:9200`. Nada em `0.0.0.0`.
5. **Portal:** card e atalho "Arquivos" no menu, abrindo `https://<host-tailscale>:9200`. Não passa pelo gateway, por causa de D1 (a). Status no monitor pelo healthcheck.
6. **Backup e restauração:**
   - incluir `data/opencloud/config` e `data/opencloud/data` no `backup.py`;
   - siga a orientação oficial de backup do OpenCloud para a consistência dos metadados (parada curta ou procedimento documentado) e registre a fonte;
   - o `restore_check.py` confere que um arquivo de teste e a configuração voltam;
   - incluir na cópia externa;
   - estimar o crescimento do backup e avisar o usuário se passar de 1 GB.
7. Testes: preparação idempotente, Compose válido, portas só em `127.0.0.1` e o backup contendo o OpenCloud.

**Aceite.**
- Login pelo navegador e pelo app de celular via Tailscale.
- Envio e download de um arquivo de teste.
- Backup e restauração isolada contendo o OpenCloud.
- Memória dentro do limite.
- Nenhuma porta nova em `0.0.0.0`.

### AUR-048 — Migrar o Samba para o OpenCloud e remover o Samba

**Situação.** O Samba (`docker/server/samba`) publica a porta 445 em `0.0.0.0` e compartilha `Prints` = `data/prints`, só para o usuário `rafael`. Os scripts `sanitize_print_backups.py` e `test_retire_print_archives.py` trabalham sobre esses arquivos.

1. Com D2 = (a), crie no OpenCloud o espaço ou pasta **`Backups/Impressora 3D`**, de propriedade do `rafael`.
2. **Migração:**
   - gere um manifesto com caminho, tamanho, data e SHA-256 de cada arquivo de `data/prints`;
   - pare o OpenCloud e copie os arquivos para o PosixFS do usuário, com dono e permissões corretos desde o início, preservando datas e sem links simbólicos;
   - suba o OpenCloud e espere a assimilação;
   - confira pelo WebDAV ou pela API que a quantidade e os hashes batem com o manifesto.
3. Mantenha `data/prints` intacto até o usuário confirmar no navegador que encontrou os arquivos. Depois, arquive em `/var/backups/aurora-samba/` junto com `data/samba` e `secrets/samba-users.txt`, com SHA-256.
4. Retire o serviço `samba` do `compose.server.yaml`, a pasta `docker/server/samba`, a porta 445, a checagem do monitor, os itens de backup e as menções na documentação ativa.
5. Adapte ou retire `sanitize_print_backups.py` e o teste dele, conforme ainda faça sentido com os arquivos no OpenCloud. Registre a decisão.
6. **Substituto no Windows:** documente o cliente desktop do OpenCloud ou o WebDAV para quem usava a unidade mapeada, e remova o mapeamento antigo.

**Aceite.**
- Manifesto idêntico antes e depois.
- Confirmação do usuário de que vê os arquivos no OpenCloud.
- Porta 445 fechada (`ss -tulpn`).
- Monitor e backup sem Samba.
- Restauração aceitando backups antigos com `prints/samba`.

### AUR-049 — Reinstalar o Home Assistant

**Histórico útil.** O Home Assistant existiu entre a Release 5.0.0 (`482c09f`) e a 31.0.0 (`bfa92f6`), que o removeu. Reaproveite do histórico do Git, depois de revisar, `compose.homeassistant.yaml`, `docker/server/homeassistant/prepare.py`, `http.initial.json`, o adaptador `docker/server/auth/ha_proxy.py` (liga os tokens do HA à identidade do login único) e `checks/ha_proxy_check.py`. Ajuste tudo ao login por senha e aos perfis familiares da 5.9.1.

1. **Imagem:** Home Assistant Container estável mais recente (`ghcr.io/home-assistant/home-assistant`), fixada por versão e digest. Em 05/12/2026 era a série **2026.12**, com lançamento previsto para 02/12. Confirme nas [notas oficiais](https://www.home-assistant.io/blog/).
2. **Rede:**
   - escuta em `127.0.0.1:8123`;
   - `use_x_forwarded_for` e `trusted_proxies` só para o gateway;
   - `tailscale serve --https=8123`;
   - rede `host` só se a descoberta de dispositivos na rede local for necessária, e decidida com o usuário; sem Docker socket e sem `privileged`;
   - limite de 1,5 GB de memória.
3. **Login único:** `homeassistant` em `APPS` e `APP_PORTS`, grants por usuário e o adaptador `ha_proxy` revisado com testes. A conta de proprietário do HA é criada pelo usuário. Com D3 = (a), documente o app Companion com login próprio do HA pelo Tailscale.
4. **Avisos:** configure a [integração oficial ntfy](https://www.home-assistant.io/integrations/ntfy/) apontando para o ntfy local, com um token de publicação próprio e um tópico separado dos alertas do servidor.
5. **Backup e restauração:** `data/homeassistant` com snapshot SQLite (como na Release 5.0), restauração isolada testada e cópia externa.
6. **Portal:** card, atalho e status no monitor. O `/homeassistant` deixa de responder 410 e volta a abrir o app.

**Aceite.**
- Login pelo portal com o login único.
- Proprietário criado.
- Aviso de teste do HA chegando no celular.
- Backup e restauração com o HA.
- Nenhuma porta nova em `0.0.0.0`.

### AUR-050 — Integração de calendário

**Fontes.**
- A API REST do HA tem `GET /api/calendars` e `GET /api/calendars/<entity_id>?start=&end=`, com token de longa duração em `Authorization: Bearer` ([referência](https://contributors.home-assistant.io/core/internals/rest-api/)).
- A integração [Remote Calendar](https://www.home-assistant.io/integrations/remote_calendar/) lê um calendário por URL `.ics`.
- Também existem integrações oficiais de [CalDAV](https://www.home-assistant.io/integrations/caldav), Google Calendar e Local Calendar.

**1. Home Assistant para a agenda do MagicMirror** (leitura):
- crie no HA um usuário **não administrador** `aurora-agenda` e um token de longa duração guardado em `secrets/`, nunca no Git;
- nova fonte `homeassistant` no `agenda.py`, com cor e rótulo próprios na legenda e no filtro (AUR-014);
- escolha por perfil familiar de quais calendários do HA aparecem;
- somente leitura;
- tempo limite curto e cache: uma falha do HA não pode quebrar a agenda, só esconder essa fonte com aviso.

**2. Aurora LAB para o Home Assistant** (automações):
- o `mirror-api` publica um feed `.ics` privado com compromissos, lembretes, treinos e refeições, por perfil, em URL com segredo aleatório, acessível só pela rede interna;
- o HA lê o feed pela Remote Calendar;
- os eventos que vieram do HA **não** entram nesse feed, para não criar um ciclo.

**3. Exemplos opcionais, desligados por padrão:** uma automação de lembrete antes do treino pelo ntfy, e outra que liga a luz da sala quando há compromisso. Só se o usuário pedir.

**4. Calendários externos** (Google, iCloud, CalDAV): ficam no HA, configurados pelo usuário. Assim aparecem na agenda pelo item 1, sem credenciais de terceiros no Aurora.

**Testes:** fonte HA com respostas simuladas (ok, 401, timeout, eventos de dia inteiro, fuso de São Paulo, recorrência), filtro por perfil, feed `.ics` válido, ausência de ciclo e conferência visual da agenda com dados sintéticos.

**Aceite.** Um evento criado num calendário do HA aparece na agenda do Mirror, e um compromisso criado no Aurora aparece no calendário do HA, ambos confirmados pelo usuário em produção.

### AUR-051 — Fechamento da 6.0

1. **Documentação:**
   - README, AURORASERVER, REDE-E-TAILSCALE (tabela de portas), ESTRUTURA e ATUALIZACAO;
   - um novo `docs/OPENCLOUD.md`, e o `docs/HOMEASSISTANT.md` atualizado sem o aviso de histórico;
   - CHANGELOG, VERSOES e `docs/releases/RELEASE-6.0.md`.
2. **Implantação por pacote**, em etapas separadas, cada uma com backup, restauração isolada e verificação antes da seguinte:
   1. OpenCloud;
   2. migração do Samba;
   3. remoção do Manyfold e do Samba;
   4. Home Assistant;
   5. calendário.
3. Rode o diagnóstico de novo e compare com a linha de base: portas, memória, containers, imagens e redes.
   - Remova as imagens e redes que sobrarem do Manyfold e do Samba **depois** da validação.
   - Mantenha uma imagem de retorno por serviço novo.
4. Publique a release `aurora-6.0.0` a partir da `main`, com os testes realmente realizados e os limites.

**Aceite.** Release publicada. A conferência visual no portal (OpenCloud, Home Assistant e agenda com a fonte HA) feita pelo usuário. O HANDOFF tem o resultado de cada etapa e o diagnóstico comparado.

## AUR-053 — Release 6.0.2

**Preparado pelo Claude Code em 09/12/2026, sem commit:**
- `VERSION` 6.0.2;
- `compose.mirror.yaml` com `auroralab-magicmirror:6.0.2`;
- CHANGELOG (6.0.2 como "Não publicado");
- `docs/releases/RELEASE-6.0.2.md`;
- a versão no CONTEXT.

**Falta, com o OpenAI Codex:**
1. Rodar a CI e confirmar que fica verde.
2. Datar a 6.0.2 no CHANGELOG, fazer commit na `rafael` e merge na `main`.
3. Implantar por pacote (`scripts/deploy.sh --package … magicmirror 6.0.2`), com backup e restauração isolada antes. A implantação reconstrói só o `magicmirror` com a tag 6.0.2 e grava o `VERSION` depois da checagem de saúde.
4. Publicar a release `aurora-6.0.2` com o título "Aurora LAB 6.0.2 — Correção do atalho do Home Assistant".
5. Registrar o resultado no HANDOFF.

**Aceite:**
- O rodapé do Mirror mostra 6.0.2.
- O atalho do Home Assistant abre para uma conta com permissão.
- Release publicada.

## AUR-054 — Diagnóstico pós-6.0 e Release 6.1

O usuário roda o `aurora-diagnostico.sh` (somente leitura) no Aurora Server. O Claude Code compara o resultado com a análise de 01/12/2026 e registra aqui as tarefas da Release 6.1, de segurança, com o que continuar em aberto:
- Portainer exposto;
- falta de firewall;
- `sudo` sem senha;
- `PermitRootLogin` e `X11Forwarding`;
- `unattended-upgrades`;
- desligamento seguro com bateria baixa;
- limpeza de Docker e journal;
- os demais achados.

## Release 6.1 — Segurança e organização do Aurora Server (AUR-055 a AUR-063)

**Origem.** Comparação do Claude Code entre os diagnósticos somente leitura de 01/12/2026 e de 09/12/2026 (14:48), com a produção em 6.0.1 e a correção `cd3b5a3`. Os relatórios brutos ficam fora do Git (`aurora-relatorio*.txt`, excluídos localmente).

### O que mudou entre 01/12 e 09/12

| Item | 01/12 | 09/12 |
| --- | --- | --- |
| Energia | Descarregando a 91% | Na tomada, 99%, "not charging" ✓ |
| Raiz `/srv/auroralab` | 777 | 755 ✓ (AUR-042) |
| Samba (445), Manyfold (3214), Javis (7777) | Publicados | Retirados ✓ |
| Memória | 2,8 GB em uso e 1,1 GB de swap | 2,6 GB em uso e swap zerado ✓ |
| Portainer em `0.0.0.0` (8000, 9000, 9443, também IPv6) | Sim | **Continua** |
| Firewall | Nenhum (`INPUT ACCEPT`) | **Continua** |
| Pacotes atualizáveis | 0 | **107, sendo 30 de segurança**, sem `unattended-upgrades` |
| `sudo` sem senha, `PermitRootLogin without-password`, `X11Forwarding yes` | Sim | **Continua** |
| Interface gráfica (lightdm, Xorg, CUPS, Avahi) | Ativa | **Continua** |
| Rede | Só Wi-Fi | **Continua**, com erros PCIe e `ath10k` no boot de 06/12 |
| Reinício | — | Em 06/12 às 17:12, **sem desligamento registrado** (sessões anteriores marcadas como `crash`) |
| Imagens Docker | 79 (14,8 GB) | **115 (24 GB, 11,6 GB recuperáveis)** |
| Cache de build | 32 GB | **35,8 GB (20,3 GB recuperáveis)** |
| Uso do disco | 74 GB | **89 GB** |
| Containers `mirror50-*-test` | Rodando | **Rodando**, reiniciados em 04/12 |
| Journal | 2,9 GB | 2,9 GB |

**Novos pontos de 09/12:**
- OpenCloud e Home Assistant rodam como projetos Compose separados (`auroralab-opencloud` e `auroralab-homeassistant`), fora do `COMPOSE_FILE`. O `docker compose ps` principal não os mostra.
- Imagens com tags avulsas (`auth:6.0-ha-sso`, `magicmirror:6.0.1-ha-route`, `mirror-api:6.0-feed`).
- Scripts de implantação avulsos em `/var/backups` (`aurora-mirror-dock-deploy.sh`, `aurora-mirror-footer-deploy.sh`, `aurora-mirror-ha-route-deploy.sh`). Correções entraram fora do `deploy.sh`.
- Continuam na produção: `backend/`, `compose.javis.yaml`, `compose.manyfold.yaml`, o `compose.yaml` antigo, `data/manyfold*`, `data/samba`, `data/prints` (já migrado para o OpenCloud), `data/javis`, `data/fitness`, `secrets/javis` e um container parado `portainer-aurora59-previous`.
- `deploy-state/` ainda tem arquivos graváveis por todos.
- O serviço em `0.0.0.0:9101` (python, usuário `nobody`) continua sem identificação.

### Regras comuns

As mesmas da Release 6.0: backup e restauração isolada antes de cada etapa, implantação por `deploy.sh`, `sudo` executado pelo usuário quando a sessão não tiver, nada apagado sem cópia verificada e CI verde. Toda mudança de acesso (SSH, `sudo`, firewall) é testada **numa segunda sessão aberta antes de fechar a primeira**, para não trancar o usuário para fora do servidor.

**Decisões do usuário**, perguntadas na primeira tarefa que depender delas:

| ID | Decisão | Recomendação |
| --- | --- | --- |
| D5 | Portainer: retirar, ou manter só pelo Tailscale e atualizado | Retirar. Ele não faz parte do Aurora LAB, e o Cockpit e o Monitor cobrem a operação |
| D6 | O notebook ainda é usado com tela, teclado e mouse? | Se não, iniciar em modo texto (`multi-user.target`) e desativar lightdm, CUPS e Avahi |
| D7 | Dá para ligar o cabo de rede? | Sim, se possível. Ação física do usuário, só registrada |

### AUR-055 — Atualizações de segurança

1. Listar os 107 pacotes e destacar os 30 de segurança (entre eles `apt`, `bind9`, `ca-certificates`, `krb5`, `gpgme`, `libgd`, `imagemagick`, `firefox-esr` e LibreOffice).
2. Aplicar com backup antes, em horário combinado com o usuário. Se o kernel ou a libc mudarem, reiniciar e conferir que todos os containers voltam saudáveis.
3. Instalar `unattended-upgrades` só com a origem `Debian-Security`, sem reinício automático, e com aviso no ntfy quando houver reinício pendente (`/var/run/reboot-required`).
4. Se a D6 for "sem tela", avaliar com o usuário a remoção de Firefox e LibreOffice, que só existem pela interface gráfica e trazem a maior parte dos avisos.

**Aceite.** `apt list --upgradable` sem itens de segurança, `unattended-upgrades` ativo e testado com `--dry-run`, e todos os serviços saudáveis depois do reinício.

### AUR-056 — Portainer

- Com D5 = retirar: arquivar `portainer_data` e o volume, remover os containers `portainer` e `portainer-aurora59-previous` e a imagem, e tirar qualquer menção do portal e dos documentos.
- Com D5 = manter: publicar só em `127.0.0.1:9443`, acessar pelo `tailscale serve`, versão LTS atual fixada por digest e senha forte definida pelo usuário.

**Aceite.** Nenhuma porta do Portainer em `0.0.0.0` nem `[::]`.

### AUR-057 — Firewall e portas

1. Identificar o serviço em `0.0.0.0:9101` (python, `nobody`) e passar para `127.0.0.1`, ou retirar.
2. O gateway publica 80 e 8088 em `0.0.0.0`. Confirmar se alguém usa pela rede local. Se não, publicar só em `127.0.0.1` e manter o acesso pelo Tailscale. Se a rede local precisar do portal, deixar só a porta 80, com o login único na frente.
3. Firewall em nftables (ou `ufw`, à escolha do Codex com justificativa):
   - **entrada:** permitir SSH (22) da rede local e do Tailscale, `tailscale0`, loopback, DHCP/ICMP necessários e o tráfego de retorno; bloquear o resto;
   - lembrar que portas publicadas pelo Docker passam pela cadeia `DOCKER-USER`, não pela `INPUT`. As regras dessas portas vão em `DOCKER-USER`, ou as portas ficam em `127.0.0.1`.
4. A regra persiste no reinício e tem procedimento de reversão documentado. Teste a partir de outro aparelho da rede local, sem Tailscale.

**Aceite.** `ss -tulpn` só com SSH em `0.0.0.0`, além do Tailscale e do mDNS se a D6 mantiver o Avahi. Varredura da rede local mostra só a porta 22. Todos os acessos pelo Tailscale funcionando.

### AUR-058 — Acesso administrativo

1. Trocar o `sudo` sem senha geral do `rafael` por uma regra em `/etc/sudoers.d/` limitada aos comandos de implantação (`scripts/deploy.sh` e `docker compose` na raiz), validada com `visudo -c`. Antes, abrir uma segunda sessão e confirmar que o `sudo` com senha funciona.
2. `sshd`: `PermitRootLogin no` e `X11Forwarding no`, validado com `sshd -t` e testado numa segunda sessão antes de recarregar.
3. Atualizar no ATUALIZACAO.md a regra de quem executa o quê.

**Aceite.** Login de root por SSH recusado. `sudo -n` só funciona para os comandos permitidos. A implantação por pacote continua funcionando.

### AUR-059 — Energia

1. Investigar o reinício de 06/12 às 17:12, que ocorreu sem desligamento registrado (`journalctl -b -1 -e`, `last -x`). Registrar a causa provável (falta de energia, travamento ou desligamento manual).
2. Configurar em `/etc/UPower/UPower.conf` `CriticalPowerAction=PowerOff`, com percentuais adequados à bateria de 77% de saúde (por exemplo, ação em 8% e aviso em 15%). Testar com um valor simulado, sem descarregar a bateria.
3. O Monitor avisa pelo ntfy quando o carregador desconecta, quando a bateria passa do nível de aviso e quando a energia volta.

**Aceite.** Ação crítica configurada e testada, aviso de carregador desconectado chegando no celular, e a causa do reinício registrada.

### AUR-060 — Servidor sem interface gráfica

Com D6 = sem tela:
- `systemctl set-default multi-user.target`;
- desativar `lightdm`, `cups` e `avahi-daemon` (este, só se o Home Assistant não depender de mDNS do host);
- reiniciar e conferir os serviços.

**Aceite.** Xorg e lightdm fora de execução, memória liberada registrada, todos os containers saudáveis.

### AUR-061 — Limpeza

**Etapa em andamento em 14/12:** OpenAI Codex prepara o inventário integral com `scripts/inventory_release61.py`. Após autorização, Rafael executará a coleta com backup e restauração isolada. A lista de descarte e as decisões do volume e da retenção serão submetidas antes de qualquer remoção.

1. **Containers:** remover `mirror50-api-test`, `mirror50-web-test` e `mirror50-gateway-test` e a rede `auroralab-mirror50-preview`. Descobrir o que os reiniciou em 04/12 e impedir que voltem. Remover também os parados `php` e `cockpit` (o Cockpit roda pelo `aurora-cockpit-sso`, não por esse container), depois de confirmar.
2. **Imagens:** manter a versão em uso e uma imagem de retorno por serviço. Remover as de releases antigas, `javis-os` (3,3 GB), as tags `staging`, `before-*` e `retorno-javis-*`, e as do Manyfold e do Samba. Depois, `docker builder prune` para o cache não usado. Registrar o espaço recuperado.
3. **Redes e volumes:** `auroralab_javis`, `auroralab_javis-outbound` e os 4 volumes órfãos, depois de conferir que estão vazios.
4. **Arquivos na produção:** arquivar com SHA-256 e remover:
   - `backend/`, `compose.javis.yaml`, `compose.manyfold.yaml` e o `compose.yaml` antigo;
   - `data/manyfold`, `data/manyfold-redis`, `data/samba`, `data/javis`, `data/fitness` e `secrets/javis`;
   - `data/prints`, só depois de conferir de novo o manifesto da AUR-048 contra o OpenCloud.
   A instalação por pacote deve passar a remover os arquivos que saíram do repositório, com uma lista explícita no manifesto.
5. **`deploy-state/`:** tirar a escrita para todos e definir quantas implantações antigas manter.
6. **Journal:** `SystemMaxUse=500M` no journald.
7. **Avulsos em `/var/backups`:** listar, manter só o que for retorno de dados verificado, e arquivar o resto.

**Aceite.** Uso do disco abaixo de 70 GB (era 89 GB), no máximo duas imagens por serviço, nenhum container de teste, journal limitado e os arquivos retirados arquivados com hash.

### AUR-062 — Padronizar a operação

**Etapa em andamento em 14/12:** OpenAI Codex registra os projetos separados e o backup em `AURORASERVER.md` e `ATUALIZACAO.md`. Os Compose e o instalador serão revisados após confirmar os IDs e os digests das imagens em execução.

1. Incluir `compose.opencloud.yaml` e `compose.homeassistant.yaml` no `COMPOSE_FILE` principal, ou documentar e testar o `deploy.sh` com vários projetos. O `docker compose ps` principal precisa mostrar todos os serviços.
2. As tags das imagens próprias seguem a versão do Aurora LAB (`auroralab-<serviço>:X.Y.Z`), sem sufixos avulsos. A AUR-053 (6.0.2) já começa assim.
3. Toda correção em produção passa pelo `deploy.sh --package`. Os scripts avulsos de `/var/backups` são retirados e a regra entra no AGENTS.md.
4. Duplicidade do Tailscale: o container `tailscale` roda junto com o `tailscaled` do host. Descobrir para que serve o container e, se for redundante, retirá-lo com cuidado, mantendo o `tailscale serve` do host.
5. O `restore_check.py` e o backup cobrem o OpenCloud (`data/opencloud`, com o snapshot diário de 396 MB) e o Home Assistant. Registrar o tamanho do backup e o crescimento local (3,8 GB em 09/12).

**Aceite.** `docker compose ps` lista todos os serviços, nenhuma tag avulsa em uso e o AGENTS.md com a regra de implantação.

**AUR-061 e AUR-062 concluídas em 14/12/2026.** Foram arquivadas e retiradas 73 imagens e o volume legado autorizado. O inventário final tem 35 imagens, sem contêiner de teste ou volume órfão, com 69,5 GiB em uso. As 11 retags por pacote mantiveram os IDs de origem; as 12 imagens próprias em execução usam `6.1.0`. As cópias de retorno, os dados designados para preservação e a retenção acordada constam no HANDOFF.

### AUR-063 — Fechamento da 6.1

Rodar o diagnóstico de novo, comparar com a tabela acima e publicar a release `aurora-6.1.0`, com o que foi feito, o que ficou por decisão do usuário e os limites.

**Concluída em 14/12/2026.** O inventário final confirmou a meta de disco, e o instalador dos projetos separados passou nas simulações de produção. A [release 6.1.0](https://github.com/marlima10/aurora-lab/releases/tag/aurora-6.1.0) foi publicada após a CI de `79c79dc`. A revisão de itens preservados da AUR-061 e a migração das tags antigas da AUR-062 seguem em aberto.

## Release 6.2 — Insights: página de relatórios de treino, começando pelo Wrapped 2026 (AUR-064 a AUR-068)

**Pedido do usuário (14/12/2026).** Criar no Aurora LAB uma página de relatórios de treino chamada **Insights**. O ícone fica **aberto e visível para todos** na página do Mirror. O primeiro relatório é o **"Wrapped" de treino de 2026**: uma retrospectiva do ano em slides, com os dados reais do Garmin.

**Adaptação ao Aurora, registrada pelo Claude Code.** O prompt original foi escrito para um script no computador do usuário, lendo a chave do cofre do Windows ou do Mac e gerando um `wrapped.html` numa pasta. No Aurora LAB, a chave da **API pessoal oficial do Garmin** já fica no servidor, guardada pelo conector `opengym-garmin` ([GARMIN.md](GARMIN.md)). Por isso:
- a chave é lida **só pelo conector, no servidor**, em memória, e nunca aparece em log, resposta, página, chat ou arquivo gerado;
- ninguém pede, cola ou cria chave;
- se a conta não tiver chave conectada, a página diz isso e aponta para `/garmin/`;
- é só leitura: nada muda na conta Garmin nem no openGym.

**Versão:** 6.2.0, tag `aurora-6.2.0`, conforme o [VERSOES.md](VERSOES.md).

### Regras do relatório (vindas do prompt do usuário)

1. **Só dados que existem na conta.** Se faltar um dado, o slide sai. Nada de estimativa, média preenchida ou valor de exemplo.
2. **Métricas:**
   - **Horas no ano:** soma do **tempo em movimento** (`movingDuration`) de todas as atividades. Se o campo não existir numa atividade, ela não entra nas horas, e a página avisa quantas ficaram de fora.
   - **Número de atividades:** total no período.
   - **Quilômetros por esporte:** corrida, pedal (inclui o virtual, como Zwift, dito no slide) e natação. O esporte com mais km é o número grande e os outros aparecem menores embaixo. Atividades sem distância entram só nas horas e no total.
   - **Mês mais forte:** o mês com mais horas.
   - **Atividade mais longa:** a de maior tempo em movimento, mostrando só o esporte, a duração e a data. **Sem o nome nem a descrição.**
   - **Maior sequência de dias seguidos:** dias com pelo menos uma atividade de qualquer tipo, pela data local.
   - **Média de sono:** média das noites com dado de sono no período.
   - **Body Battery:** métrica definida na decisão D9.
3. **Período:** se o ano não acabou, mostrar "1º de janeiro a <hoje>". Se a primeira atividade for depois de janeiro, informar a data dela no último slide.
4. **Formato:** durações sempre como "X h YY min". **Fonte e período** embaixo de cada número (por exemplo, "Garmin · API pessoal · 01/01 a 14/12/2026").
5. **Privacidade:** nada de nome ou descrição de atividade, cidade, mapa, rua, coordenada ou horário do dia. Só datas, totais, esportes e durações.
6. **Sem conselhos de treino.** A página só mostra o que foi feito.
7. **Slides:** de 6 a 8 verticais (9:16), um número grande por slide com uma frase curta embaixo. O último slide é o resumo do ano numa tela só.
8. **Visual no estilo dos resumos de fim de ano** (Spotify Wrapped):
   - cada slide com fundo chapado de cor forte (verde-limão, rosa, laranja, roxo, azul);
   - formas geométricas grandes;
   - letra sem serifa bem grossa e números gigantes;
   - passa com toque, deslize ou seta;
   - respeita `prefers-reduced-motion`.

### Regra geral: o Insights muda conforme o usuário logado

**Pedido do usuário (14/12/2026).** Os insights mudam de acordo com o usuário logado. Esta regra vale para as AUR-065 a AUR-071 e entra no aceite de cada uma.

1. **Identidade.** O servidor decide de quem são os dados pela sessão do login único (o usuário autenticado no Mirror), nunca por parâmetro na URL, campo do formulário ou valor guardado no navegador. Não existe `?usuario=` nem forma de pedir os dados de outra pessoa.
2. **O que é de cada usuário:**
   - as atividades, o sono e o Body Battery da **chave Garmin dele**;
   - o **peso do perfil openGym dele** (mapeamento identidade → perfil openGym da 5.9.1);
   - o cache dos agregados, separado por usuário e período;
   - a preferência de som e de "incluir peso nas imagens".
3. **O que é comum a todos:** o ícone, a página, o visual e a biblioteca de trilhas do OpenCloud.
4. **Contas sem Garmin próprio** (tablet e Família, ou quem ainda não conectou o Garmin). Pela D8, elas veem o **Insights da família**: os dados de todos os usuários com Garmin conectado, **somados**.
   - **Quem entra na soma:** todo usuário com chave Garmin conectada. Cada um pode sair dela pela opção "Não incluir meus dados no total da família", na página `/garmin/`. A opção fica ligada por padrão, por decisão do usuário.
   - **Como cada métrica vira família:**

     | Métrica | Na família |
     | --- | --- |
     | horas, número de atividades e km por esporte | a soma de todos |
     | período mais forte | calculado sobre as horas somadas |
     | atividade mais longa | a maior entre todos: só o esporte, a duração e a data, **sem dizer de quem** |
     | maior sequência | dias seguidos em que **alguém** da família treinou |
     | sono médio e Body Battery (D9) | média das noites e dos dias de todos os que têm o dado |
     | peso | **não aparece** (somar peso não faz sentido e é dado de saúde individual) |

   - **Textos:** o título vira "A família em 2026", "A semana da família" e assim por diante. Embaixo de cada número aparece "Soma de N pessoas", **sem nomes**.
   - **Uma pessoa só:** se só um usuário estiver na soma, a página mostra o aviso "Ainda não há dados suficientes para o total da família", com o link para `/garmin/`, porque o "total" seria o relatório dessa pessoa.
   - **Sem ninguém:** sem nenhum usuário na soma, aparece o aviso "conecte seu Garmin".
   - **Contas com Garmin próprio** continuam vendo só os próprios dados, nunca a soma.
   - **Cache:** o da família é separado e guarda só agregados. Ninguém vê os dados individuais de outra pessoa por esse caminho.
5. **Troca de usuário no mesmo aparelho** (por exemplo, o tablet do Mirror):
   - ao sair ou trocar de conta, a página descarta na hora os dados que estão na tela e na memória;
   - as respostas de `/api/insights/*` saem com `Cache-Control: private, no-store` e `Vary: Cookie`;
   - o service worker do PWA **não** guarda nada de `/api/insights/` nem as imagens geradas;
   - as preferências locais usam uma chave por usuário (um hash da identidade, nunca o e-mail em texto);
   - PNGs já gerados não ficam guardados na página depois da troca.
6. **Testes:**
   - dois usuários sintéticos com dados diferentes, que veem cada um só os seus em Semana, Mês e Ano;
   - troca de usuário na mesma aba, sem sobra de número do anterior;
   - tentativa de forçar outro usuário pela URL ou pelo cabeçalho, que é ignorada;
   - cache do servidor separado por usuário;
   - service worker sem resposta de `/api/insights/` guardada;
   - conta de tablet vendo a soma da família, sem nomes e sem peso;
   - soma com uma pessoa só, que mostra o aviso e não os dados;
   - usuário que saiu da soma, que não entra no total.

### AUR-064 — Decisões e conferência dos campos

**Decisões do usuário: respondidas em 14/12/2026.**
- **D8:** contas sem Garmin veem o Insights de todo mundo somado (regra geral, item 4).
- **D9:** a média do maior valor do dia.
- **D10:** o seletor com os anos que têm dados.

| ID | Decisão | Opções | Recomendação |
| --- | --- | --- | --- |
| D8 | O que contas sem Garmin próprio (tablet e Família) veem ao abrir Insights | (a) aviso "conecte seu Garmin", com link; (b) escolher uma pessoa da família que **autorizou** compartilhar o Wrapped; (c) nada além do ícone | **Escolhida:** soma de todos os usuários com Garmin, sem nomes e sem peso (regra geral, item 4) |
| D9 | Qual número de Body Battery mostrar | (a) média do **maior valor do dia**; (b) média da **carga recebida** (charged) por dia; (c) maior valor do ano | **Escolhida: (a)**. A frase explica a métrica |
| D10 | Anos disponíveis | (a) só o ano corrente; (b) seletor de ano com os anos que têm dados | **Escolhida: (b)**, com o ano corrente como padrão. O título de cada relatório é "Wrapped <ano>" |

**Conferência na conta real**, só leitura, sem gravar resposta bruta, registrando no HANDOFF apenas nomes de campos e contagens:
1. Atividades de 2026: confirmar `movingDuration`, `duration`, `distance`, `activityType.typeKey` e a data local. Listar os `typeKey` reais para mapear corrida, pedal (incluindo `virtual_ride` e indoor) e natação (piscina e águas abertas).
2. Sono: o endpoint oficial de resumos diários (`/sleep-service/sleep/dailySleepSummariesByDate`, até 31 dias por chamada) e o campo da duração total.
3. Body Battery: o endpoint de relatório diário (`/wellness-service/wellness/bodyBattery/reports/daily`, até 31 dias por chamada) e os campos da métrica escolhida em D9.
4. Confirmar os limites de página e de período e o comportamento com erro. Lembrar que o conector usa páginas de 25 e no máximo 1.000 atividades por consulta. Se o ano passar disso, paginar com segurança, sem relatório parcial marcado como completo.

**Aceite.** Tabela no HANDOFF com o campo, o endpoint e a disponibilidade de cada métrica, e as decisões D8, D9 e D10 respondidas.

**Conferência concluída em 14/12/2026.** O HANDOFF registra os campos e a disponibilidade de atividades, Body Battery e sono. Em sono, o segundo diagnóstico confirmou as chaves `calendarDate` e `sleepTimeSeconds` em 31 registros. A consulta inicial teve zero valores não nulos nesses campos; a agregação tratará essa condição como ausência de dados.

### AUR-065 — Agregação no servidor

1. Novo endpoint somente leitura no conector `opengym-garmin` (ou num serviço `insights` próprio, se for mais limpo, com justificativa), protegido pelo login único. O mapeamento identidade → perfil openGym → chave Garmin é o mesmo da 5.9.1.
   - Rota sugerida: `GET /api/insights/wrapped?year=2026`.
   - Cada conta só vê o próprio relatório. A conta de tablet segue a D8.
2. A resposta tem **só agregados**: totais, por mês, por esporte, a sequência, a atividade mais longa (esporte, duração e data), o sono, o Body Battery, o período, a data da primeira atividade, a fonte e a lista do que conferir. Nenhum nome, descrição, local, coordenada ou horário.
3. Cache por usuário e ano de no máximo 1 hora, só com os agregados, em `data/garmin/<hash>/insights/`. O botão "Atualizar" respeita o cache mínimo. Os dados brutos não são guardados.
4. **Erros:** sem chave, chave expirada (validade de até 1 ano), limite da API ou período incompleto. A resposta diz qual slide ficou sem dado, sem inventar valor.
5. **Testes com dados sintéticos:**
   - soma de `movingDuration`;
   - mês mais forte com empate (o critério de desempate fica documentado);
   - atividade mais longa;
   - sequência atravessando a troca de mês e de ano;
   - fuso de São Paulo;
   - pedal virtual contado no pedal;
   - atividade sem distância;
   - sono e Body Battery ausentes, que fazem o slide sair;
   - primeira atividade depois de janeiro;
   - ano corrente "até hoje";
   - formatação "X h YY min";
   - confirmação de que a resposta não contém nenhum campo de nome, descrição, local ou horário;
   - confirmação de que a chave nunca aparece em log nem na resposta.

**Aceite.** Testes verdes na CI. Uma chamada real, feita pelo usuário, devolve só agregados.

**Implementação no DEV:** rota `/auth/insights/wrapped`, cache privado e soma familiar com exclusão voluntária em `/garmin/`. A suíte local passou; faltam CI e a validação real da rota instalada.

### AUR-066 — Página Insights e ícone no Mirror

1. **Ícone "Insights"** na barra de aplicativos do Mirror (`MMM-Aurora.js`), **visível para todas as contas**, inclusive tablet e Família, e sem permissão especial. Se a configuração tiver o atalho, ele vem ligado por padrão (incluir `insights` em `SHORTCUTS`/`DEFAULTS` do `settings.py`, com migração que não quebre preferências salvas). Ícone SVG no padrão da AUR-017.
2. **Página** em `/mirror/insights` (ou rota equivalente atrás do login único). Começa com a lista de relatórios, hoje só o "Wrapped 2026", e o seletor de ano da D10. A estrutura fica pronta para relatórios futuros.
3. **Slides do Wrapped**, seguindo as regras 1 a 8:
   - formato 9:16 centralizado no celular e no tablet;
   - toque, deslize, setas do teclado e botões visíveis;
   - indicador de posição;
   - foco de teclado;
   - leitura por leitor de tela, com cada número tendo um texto alternativo completo.
4. **Estados:** carregando, sem Garmin conectado (com link para `/garmin/`), sem atividades no ano, API indisponível e slides omitidos por falta de dado (a página não mostra buracos).
5. **Testes:** conferência visual no Chrome headless com dados sintéticos, a 390×844 e a 1024×768, nos temas claro e escuro, mais a navegação por teclado e por toque simulado.

**Aceite.** Ícone visível para uma conta comum e para a de tablet. Slides passam com toque e seta. Nenhum slide com valor inventado.

### AUR-067 — PNGs e conferência

1. **"Baixar slides":** gera no navegador **um PNG por slide em 1080×1920**, pronto para os stories. Usar canvas, sem serviço externo e sem enviar a imagem a lugar nenhum. Nomes de arquivo `wrapped-2026-01.png`, `wrapped-2026-02.png` e assim por diante. Opção de baixar todos de uma vez, em zip montado no próprio navegador, se não precisar de dependência pesada.
2. Os PNGs têm o mesmo conteúdo da tela, incluindo fonte e período, sem nenhum dado além do que o slide mostra.
3. **"Conferir no Garmin Connect":** painel no último slide (ou ao lado) listando quais números o usuário confere e onde, por exemplo:
   - total de atividades e horas em *Relatórios → Atividades*;
   - km por esporte;
   - sono médio em *Sono*;
   - Body Battery.
   Cada item diz a métrica exata usada.
4. **Testes:** o PNG tem 1080×1920, o texto cabe sem corte nos maiores números e a cor de fundo é a do slide.

**Aceite.** O usuário baixa os PNGs no celular e posta um de teste nos stories, sem corte.

### AUR-069 — Períodos: Semana, Mês atual e Ano

**Pedido do usuário (14/12/2026).** Dentro do Insights, escolher o período: **Semana**, **Mês atual** ou **Ano**.

1. **Seletor fixo no topo do Insights**, com três botões: `Semana`, `Mês atual` e `Ano`. Ano é o padrão. A escolha fica na URL (`?periodo=semana|mes|ano`), para o link abrir no mesmo período. Acessível por teclado e com o estado marcado (`aria-pressed`).
2. **Definição dos períodos**, no fuso de São Paulo:

   | Período | De | Até |
   | --- | --- | --- |
   | Semana | segunda-feira da semana atual | hoje |
   | Mês atual | dia 1 do mês atual | hoje |
   | Ano | 1º de janeiro | hoje, ou 31/12 se o ano já acabou |

   O seletor de anos da D10 vale só para "Ano". Semana e mês são sempre os atuais nesta versão.
3. **Métricas por período.** Mesmas regras de cálculo, privacidade e formato da AUR-065, aplicadas ao intervalo escolhido:

   | Métrica | Semana | Mês atual | Ano |
   | --- | --- | --- | --- |
   | Horas (tempo em movimento) | sim | sim | sim |
   | Número de atividades | sim | sim | sim |
   | Km por esporte | sim | sim | sim |
   | Período mais forte | **dia** com mais horas | **semana** com mais horas (segunda a domingo, cortada no mês) | **mês** com mais horas |
   | Atividade mais longa | sim | sim | sim |
   | Maior sequência de dias seguidos | sim | sim | sim |
   | Sono médio | sim | sim | sim |
   | Body Battery (métrica da D9) | sim | sim | sim |
   | Peso (AUR-070) | sim | sim | sim |

   Na semana, o slide "dia mais forte" só aparece se houver pelo menos dois dias com atividade; com um dia só, ele sai (o número seria o mesmo da atividade mais longa).
4. **Textos.** O título muda com o período: "Sua semana", "Seu mês de dezembro", "Seu 2026". Fonte e período embaixo de cada número, por exemplo "Garmin · API pessoal · 14/12 a 14/12/2026". O slide-resumo final vale para os três.
5. **Cache e API.** `GET /api/insights/wrapped?periodo=semana|mes|ano&year=2026`. Cache por usuário e período de no máximo 1 hora. Sono e Body Battery respeitam o limite de 31 dias por chamada (a semana e o mês cabem numa só).
6. **PNGs (AUR-067).** Funcionam nos três períodos, com o período no nome: `insights-semana-2026-12-14-01.png`, `insights-mes-2026-12-01.png`, `wrapped-2026-01.png`.
7. **Testes sintéticos:** semana começando no domingo e na segunda, virada de mês no meio da semana, semana que atravessa o ano, mês com uma só atividade, período sem nenhuma atividade (estado vazio, sem slides inventados) e o "período mais forte" correto em cada um.

**Aceite.** Os três botões trocam os slides sem recarregar a página, os totais da semana e do mês batem com o Garmin Connect, e o link com `?periodo=` abre no período certo.

### AUR-070 — Peso corporal do openGym

**Pedido do usuário (14/12/2026).** Mostrar no Insights o peso registrado no openGym.

**Onde está o dado.** O estado do perfil openGym tem a lista `bodyweight` e a unidade `unit` (`kg` ou `lb`). O conector Garmin já lê esse estado pela API do openGym, sem alterá-lo (os testes `test_garmin.py` e `test_auto_sync.py` conferem que `bodyweight` fica intacto). O Insights usa a mesma leitura, **somente leitura**, com o mesmo mapeamento identidade → perfil openGym da 5.9.1.

1. **Conferir o formato real** dos registros de `bodyweight` (campo do peso, como `w`, e campo da data) e registrar no HANDOFF só os nomes dos campos, sem valores. Registros sem data válida ou com peso não numérico, zero ou negativo ficam de fora e são contados num aviso.
2. **Slide "Peso"** em cada período (Semana, Mês atual, Ano):
   - número grande: o **último peso registrado no período**, na unidade do openGym, com uma casa decimal (por exemplo "82,4 kg");
   - embaixo, menor: a **variação no período**, último menos primeiro registro do período (por exemplo "−1,6 kg desde 02/12"), e o **número de registros**;
   - no Ano: uma linha simples do peso mês a mês, só com os meses que têm registro (sem ligar pontos inventados entre meses vazios);
   - fonte e período embaixo: "openGym · peso registrado · 01/12 a 14/12/2026".
3. **Regras.** Nada de meta, IMC, faixa "ideal", comentário ou conselho. Só o que foi registrado. Sem registro no período, o slide sai. Com um só registro, mostra o número e diz "1 registro no período", sem variação. Quando o peso veio de importação Garmin (RELEASE-45), ele conta como qualquer outro registro do openGym.
4. **Slide-resumo.** Entra uma linha com o último peso e a variação, se houver.
5. **Conferir.** A lista de conferência (AUR-067) ganha o item "Peso: openGym → Peso corporal".
6. **Privacidade.** O peso é dado de saúde. Ele segue a mesma regra dos demais: cada conta vê só o próprio, e a conta de tablet ou Família segue a D8. O PNG do slide de peso só é gerado se o usuário marcar "incluir peso nas imagens", desmarcado por padrão.
7. **Testes sintéticos:** kg e lb, um registro só, nenhum registro, registros fora de ordem, dois registros no mesmo dia (vale o último gravado), dados inválidos ignorados, e confirmação de que o estado do openGym fica igual depois da leitura.

**Aceite.** O slide de peso aparece em Semana, Mês e Ano quando há registro, os números batem com o openGym, e nenhum dado é gravado no openGym.

### AUR-071 — Trilha sonora do OpenCloud

**Pedido do usuário (14/12/2026).** O usuário vai subir no OpenCloud uma biblioteca de **13 músicas**, cada uma com o nome do mês e o ano no final (por exemplo `Janeiro 2026`), para servir de trilha sonora do Insights.

**Decisão do usuário: respondida em 14/12/2026.** D11 = (a). A 13ª faixa é a do ano inteiro (nome `2026` ou `Ano 2026`), e a pasta é `Aurora / Insights / Trilhas`.

| ID | Decisão | Opções | Recomendação |
| --- | --- | --- | --- |
| D11 | O que é a 13ª música e a pasta onde ficam | (a) uma faixa do ano inteiro, por exemplo `2026` ou `Ano 2026`, tocada no período Ano; (b) dezembro do ano anterior ou janeiro do seguinte | **(a)**. A pasta sugerida é `Aurora / Insights / Trilhas` |

1. **Origem, somente leitura.** O Insights lê só a pasta combinada no OpenCloud, por WebDAV, com um **token de aplicativo** criado pelo usuário só para isso.
   - O token fica em `secrets/` (por exemplo `secrets/opencloud_insights_token`), montado como segredo do Docker.
   - Nunca aparece em log, resposta, página ou chat. O Codex não lê nem imprime o valor.
   - Nada é gravado, renomeado ou apagado no OpenCloud.
2. **Cópia local controlada.** Um job (na subida e a cada 6 horas) lista a pasta e copia as faixas para `data/insights/trilhas/`, conferindo o tamanho e o SHA-256. Só troca uma faixa quando a cópia nova estiver completa.
   - Formatos aceitos: `mp3`, `m4a`/`aac` e `ogg`/`opus`. Outros ficam de fora com aviso.
   - Limite de 30 MB por faixa e 300 MB no total. Arquivo acima disso é ignorado com aviso.
   - Se o OpenCloud estiver fora do ar, continua usando a cópia anterior.
3. **Correspondência pelo nome, sem depender de maiúsculas, acentos ou extensão:**

   | Nome do arquivo | Usada em |
   | --- | --- |
   | `Janeiro 2026` a `Dezembro 2026` (com `Março` ou `Marco`) | período **Mês atual** daquele mês e período **Semana** cuja segunda-feira cai naquele mês |
   | faixa do ano, conforme a D11 | período **Ano** daquele ano |

   Sem faixa para o período, o Insights abre **sem música**, sem trocar por outra faixa. Nomes repetidos ou fora do padrão aparecem num aviso na tela de status, sem quebrar a página.
4. **Reprodução na página.**
   - Os navegadores bloqueiam áudio automático. A música começa no **primeiro toque** ("Tocar com música") ou no botão de som, e nunca sozinha.
   - O botão de som fica sempre visível no canto, com estado claro (tocando ou mudo) e `aria-label`.
   - A preferência (com ou sem som) fica salva por pessoa no navegador, com `try/catch`.
   - A faixa toca em loop, com entrada e saída suaves (cerca de 1 s) ao abrir, trocar de período e sair.
   - Ao trocar de período, troca de faixa. Ao passar slides, a música continua.
   - Pausa quando a aba fica em segundo plano e volta ao retornar.
   - No Mirror, o volume começa em 60%.
5. **Entrega do áudio.** Rota `GET /api/insights/trilha?periodo=…` atrás do login único, com suporte a `Range` (para o celular avançar e voltar), `Cache-Control` privado e tipo MIME correto. A rota não revela caminho nem nome de arquivo do OpenCloud, só a faixa do período.
6. **PNGs.** Imagem não tem som, então a AUR-067 não muda. Um vídeo dos slides com a trilha fica fora desta versão e pode virar uma task futura.
7. **Direitos.** As faixas são do usuário, para uso pessoal no Aurora. A página não publica nem compartilha áudio fora do login.
8. **Testes sintéticos** (com arquivos de áudio curtos gerados no teste):
   - correspondência dos 12 meses e do ano, com e sem acento;
   - faixa ausente, que deixa a página sem som;
   - formato não aceito e arquivo grande demais;
   - OpenCloud fora do ar, que mantém a cópia anterior;
   - `Range` devolvendo 206;
   - token ausente da resposta e do log;
   - nenhuma gravação no OpenCloud (só `PROPFIND` e `GET` no WebDAV).

**Aceite.**
- O usuário sobe as 13 faixas.
- Em até 6 horas, ou com o botão "Atualizar trilhas", o Insights toca a faixa do mês em Semana e Mês atual e a do ano em Ano, só depois do primeiro toque.
- O botão de som silencia na hora.

### AUR-068 — Fechamento da 6.2

1. **Documentação:** `docs/INSIGHTS.md` com as métricas, as fontes, a privacidade e o que conferir, mais README, GARMIN.md, MAGICMIRROR.md, CHANGELOG, `docs/releases/RELEASE-6.2.md` e o cache do PWA.
2. **Implantação por pacote** (`deploy.sh --package`), com o segredo do token do OpenCloud criado pelo usuário antes, de `opengym-garmin` (ou `insights`), `mirror-api` e `magicmirror`, com backup antes, tags `6.2.0` e retorno automático.
3. **Validação do usuário em produção:**
   - abre Insights pelo Mirror e passa todos os slides em Semana, Mês atual e Ano;
   - confere o slide de peso com o openGym;
   - ouve a trilha do mês e a do ano, depois do primeiro toque;
   - baixa os PNGs;
   - confere no Garmin Connect os números da lista e confirma que batem.
4. Publicar a release `aurora-6.2.0`.

### AUR-072 — Insights do openGym

Trocar a fonte para openGym em Semana, Mês atual e Ano. Entregar treinos, duração registrada, sequência, modalidade, calorias com cobertura, peso individual e séries preenchidas. Selecionar os anos com dados. Distância fica fora. Validar por pacote no Aurora Server.

### AUR-073 — Distância nos Insights do openGym

- Ler apenas dados já registrados no openGym. Validar unidades e cobertura de distância direta ou séries concluídas de cardio com duração e velocidade positivas. O importador Garmin grava minutos e velocidade em km/h.
- Testar a reconstrução por velocidade × minutos ÷ 60, mapear modalidades com evidência e evitar dupla contagem. Tratar ausência de dados como indisponibilidade. Identificar distância calculada e mostrar quantos treinos contribuíram.
- Mostrar total e detalhamento por modalidade em Semana, Mês atual e Ano. Omitir o slide quando não houver distância válida e manter as regras de privacidade, exportação e soma familiar.
- Validar casos sintéticos de unidade, dados ausentes e dupla contagem. No Aurora Server, comparar uma amostra de treinos com os dados do openGym e conferir os três períodos antes de fechar.

## Proposta da próxima atualização do Aurora LAB (6.3.3)

A 6.3.2 confirmou play, pausa e som no Chrome autenticado. A proposta concentra a próxima atualização na experiência de uso dos Insights e em testes repetíveis do novo visual. A versão 6.3.3 é sugerida porque o escopo preserva a fonte openGym e as métricas atuais.

### AUR-075 — Controles e navegação em telas pequenas

- Ajustar o enquadramento ao abrir o relatório para manter acessíveis as barras de progresso e os controles em telas baixas, principalmente em paisagem.
- Refinar os gestos nas extremidades da apresentação. No primeiro e no último slide, deve ser possível continuar rolando a página no sentido sem slide, inclusive para alcançar os botões de exportação.
- Preservar play e pause independentes do som, suporte a teclado, movimento reduzido e botões visíveis em telas de toque. Manter a revelação por mouse e foco em desktop.
- **Aceite.** Validar em celular e tablet em retrato e paisagem e no Chrome desktop. Conferir avanço, pausa, repetição e acesso aos botões de exportação sem corte de controles.

### AUR-076 — Testes automatizados da apresentação

- Cobrir avanço, pausa e retomada, fim da apresentação, troca de período, movimento reduzido e aba em segundo plano. Usar dados sintéticos para os perfis individual e familiar.
- Cobrir a troca entre trilha mensal e anual, faixa indisponível, silenciar e reativar. Conferir que PNG e ZIP excluem o peso por padrão e que a visão familiar exclui peso.
- **Aceite.** Os cenários rodam na CI, com dados e áudio sintéticos e sem acesso ao Aurora Server ou ao OpenCloud de produção.

### AUR-077 — Documentação dos Insights e do portal

- Corrigir o README, que ainda apresenta o cabeçalho 5.6.0 e descreve os Insights como agregados Garmin. Consolidar o guia INSIGHTS.md para mostrar o openGym como fonte atual, explicar distância calculada e cobertura e registrar as regras de peso e da visão familiar.
- **Aceite.** README e guia descrevem a mesma fonte, períodos, privacidade, controles e trilhas. A versão informada aponta para VERSION ou para a release vigente.

### AUR-078 — Fechamento da próxima release

- Executar as verificações locais e a CI. Com autorização, preparar a implantação seletiva pelo deploy.sh --package, com backup verificado e restauração isolada.
- **Aceite.** Conferir Semana, Mês atual e Ano, play, pausa, trilha mensal e anual e exportação no servidor. Registrar os resultados no HANDOFF e publicar a release após a integração na main e a CI verde.

## Proposta da próxima atualização do Aurora LAB (6.3.4)

A AUR-080 validou uma cópia temporária do gerador no Aurora Server. O gateway ativo já atende ao MUSE, e o novo teste verifica o texto gerado. A próxima atualização pode consolidar a atualização do gerador instalado, automatizar testes contra Nginx e documentar a manutenção da credencial.

### AUR-081 — Teste de integração do gateway na CI

- Reutilizar o ensaio em `docker/server/auth/checks/gateway_check.py` com Nginx e upstreams sintéticos. Conferir o encaminhamento do bearer, a remoção de cookies e de cabeçalhos de identidade e a resposta 401 em JSON preservada.
- **Aceite.** O ensaio confirma que somente GET nas duas rotas exatas chega ao upstream com o token, que os demais métodos nessas rotas são rejeitados e que o portal e as demais rotas seguem o fluxo de SSO. O teste roda isolado, sem credenciais nem dados reais.

### AUR-082 — Atualização verificável do gerador instalado

- Conferir por hash a cópia do gerador instalada no Aurora Server. Preparar a atualização pelo fluxo aprovado, com retorno verificável e validação do candidato em arquivo temporário. Comparar as regras renderizadas com as do gateway ativo, sem registrar valores privados.
- **Aceite.** O gerador instalado corresponde à versão validada no Git. Uma nova renderização preserva o SSO e as duas rotas do MUSE. A validação inclui `nginx -t` no candidato e conferência pela tailnet. Só recarregar o gateway se houver mudança necessária na configuração ativa.

### AUR-083 — Guia de operação do MUSE

- Registrar no guia de atualização como criar um token com **Treinos → Ver**, armazená-lo no cofre, verificar a validade, renovar e revogar. Documentar o teste de acesso e o retorno da configuração do gateway.
- **Aceite.** O guia permite testar pelo MUSE informando apenas os códigos HTTP e a presença do histórico. Explica como diferenciar falta de token, falha de rede e redirecionamento para o SSO.

## Próxima atualização do Aurora LAB (6.3.5)

### AUR-087 — Resumos do openGym nos Insights

- Fazer o atalho **Insights** abrir os resumos nativos de **Mês** e **Ano** do openGym, reaproveitando a interface e os cálculos do aplicativo.
- Retirar a página de Insights atual do Mirror, incluindo a apresentação própria de slides e o seletor Semana desse atalho. Redirecionar os links antigos dos Insights para o novo destino.
- Manter a trilha ao abrir os Insights conforme a preferência e a interação exigida pelo navegador. Usar a faixa mensal no resumo de Mês e a anual no de Ano, com controle de escutar e silenciar e parada do áudio ao sair.
- **Aceite.** Conferir que o atalho e os links antigos abrem o resumo correto, que as métricas coincidem com as do openGym e que a troca de período seleciona a faixa certa. Confirmar o acesso por perfil no SSO e a ausência de dados individuais em contas de tablet sem permissão. Validar em desktop e tablet antes de implantar.

## Proposta da próxima atualização do Aurora LAB (6.3.6)

### AUR-088 — Escolha de período

- Oferecer acesso direto a **Mês atual** e **Ano** pelo atalho Insights, usando os resumos nativos do openGym.
- **Aceite.** Os dois períodos abrem pelo Mirror sem precisar fechar um resumo para selecionar o outro. Os links antigos e a permissão do SSO continuam funcionando.

### AUR-089 — Trilha no navegador

- Automatizar testes com áudio sintético para iniciar, silenciar e parar a faixa ao fechar o resumo. Cobrir a preferência por perfil, a pausa em segundo plano e o estado de faixa indisponível.
- **Aceite.** A CI verifica a faixa correta de cada período e a recuperação pelo botão quando o navegador bloqueia a reprodução automática.

### AUR-090 — Validação em tablet e fechamento

- Conferir em tablet físico o acesso autorizado, os controles de som e a ausência do atalho para contas sem permissão do openGym. Repetir a conferência em desktop.
- **Aceite.** Registrar os resultados no HANDOFF, atualizar o guia dos Insights e publicar após validação em produção, merge e CI verde.

## Proposta da próxima atualização do Aurora LAB (6.3.7)

A 6.3.6 oferece trilha no mês atual e no resumo anual. Ao abrir um mês anterior pelas Estatísticas do openGym, o controle de áudio fica oculto. A proposta é usar a faixa do mês selecionado quando ela estiver disponível na biblioteca.

### AUR-091 — Trilhas de meses anteriores

- Enviar o ano e o mês do resumo selecionado ao serviço de trilhas. Validar o período e manter compatíveis os pedidos atuais sem mês explícito.
- **Aceite.** O mês atual, um mês anterior e o resumo anual usam suas respectivas faixas. Quando a faixa não existir, o resumo continua acessível e o controle indica indisponibilidade. O SSO e a preferência de som por perfil continuam valendo.

### AUR-092 — Reprodução real no navegador

- Complementar os testes simulados da 6.3.6 com um ensaio de navegador que reproduza um arquivo curto de teste e verifique o encerramento ao fechar o resumo.
- **Aceite.** Conferir reprodução e silenciamento, seleção de um mês anterior e resposta quando faltar faixa, usando dados e áudio de teste.

### AUR-093 — Validação e fechamento

- Atualizar o guia dos Insights e, após autorização de produção, conferir no desktop e no tablet o mês atual, um mês anterior e o ano.
- **Aceite.** Registrar a validação no HANDOFF e publicar após integração na main e CI verde.
