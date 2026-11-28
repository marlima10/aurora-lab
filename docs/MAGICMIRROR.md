# Configurar o MagicMirror

Entre como administrador e abra **Configurar tela** no rodapé, ou `/auth/mirror/configurar`. As preferências ficam no banco do servidor e são compartilhadas com os aparelhos.

## Cidade do clima

1. Em **Relógio, clima e notícias**, digite a cidade e o estado, por exemplo `Jacareí, SP`.
2. Clique em **Buscar cidade** e selecione o resultado correto.
3. Clique em **Salvar configurações**.

A previsão usa o centro da cidade escolhida; não solicita GPS nem depende de permissão de localização. No AuroraServer, Jacareí–SP foi a cidade solicitada pelo proprietário. Outras instalações começam sem cidade e devem selecioná-la. Dados públicos de Open-Meteo / GeoNames; consultas e cache permanecem no conector separado. Desabilitar o bloco não apaga a cidade.

## Mês, semana e feriados

Escolha **Mês** ou **Semana** no calendário para mudar a visualização durante o uso. As setas avançam ou recuam o período selecionado. Para definir o padrão compartilhado que será usado ao abrir a página, salve **Visualização inicial** nas configurações.

**Agenda de feriados** permite Brasil + São Paulo + Jacareí, Brasil + São Paulo, somente nacionais, ou ocultar. A seleção regional é independente da cidade meteorológica: escolher outra cidade do clima não cadastra automaticamente seus feriados municipais.

O catálogo de 2026 a 2030 é gravado em holiday_events de forma idempotente. Os eventos pessoais e treinos aparecem juntos na agenda; os feriados possuem cor própria e link para sua fonte. Não é necessário importar arquivos em cada aparelho. O calendário não adiciona esses feriados aos treinos openGym nem aos seus lembretes.

Datas futuras são projeções das regras permanentes verificadas em novembro de 2026, e não decretos anuais ainda não publicados. Não são incluídos Carnaval, emendas ou outros pontos facultativos. Em 03/04/2026, aniversário da cidade e Sexta-feira Santa são dois feriados no mesmo dia, exibidos juntos.

Fontes: [feriados nacionais — Lei 662](https://www.planalto.gov.br/ccivil_03/leis/l0662.htm), [Nossa Senhora Aparecida — Lei 6.802](https://www.planalto.gov.br/ccivil_03/leis/l6802.htm), [Consciência Negra — Lei 14.759](https://www2.camara.leg.br/legin/fed/lei/2023/lei-14759-21-dezembro-2023-795091-publicacaooriginal-170522-pl.html), [data magna de SP — Lei 9.497](https://www.al.sp.gov.br/repositorio/legislacao/lei/1997/original-lei-9497-05.03.1997.html) e [Lei Orgânica de Jacareí, art. 222](https://www.jacarei.sp.leg.br/geral/lei-organica-do-municipio-de-jacarei-teste/).

## Agenda unificada

O calendário mostra no mesmo lugar os compromissos e lembretes pessoais, os treinos do openGym/Garmin e as refeições planejadas no Mealie. Treinos e refeições são somente leitura e se editam no aplicativo de origem.

1. Clique em **＋** no calendário para criar um compromisso. A data é obrigatória e o horário é opcional.
2. Lembretes aceitam data e horário opcionais. Sem data, aparecem só na lista de lembretes; com data, aparecem também no calendário.
3. Clique em um compromisso ou lembrete para editar ou excluir. O horário é o de Brasília.
4. Use **Mês / Semana**, as setas e **Hoje** para navegar. **Ver agenda do período** abre a lista com data, horário, situação e origem.

Cada dia mostra até três itens, com compromissos e lembretes à frente de treinos e refeições, e um botão **＋N itens** para os demais. Quando a tela deixa menos espaço por dia, o botão reúne também os itens que não couberem. Os feriados continuam à parte. Os treinos aparecem como **Planejado** ou **Realizado**. As datas passadas mostram só os treinos realizados. As refeições mostram o tipo, como almoço ou jantar. Clicar em um treino ou refeição abre o aplicativo responsável.

A agenda usa as contas openGym e Mealie vinculadas ao seu login AuroraLAB. Sem esse vínculo, a fonte aparece como **Acesso não configurado**. Se um aplicativo estiver fora do ar, a agenda avisa e continua mostrando o restante. Os dados são relidos a cada atualização da tela, com cache de até 60 segundos, e o botão de atualizar faz uma nova leitura.

A agenda não envia notificações, não sincroniza com Google ou Outlook e não cria treinos ou refeições. Para atualizar ou voltar à versão anterior, consulte [RELEASE-50.md](releases/RELEASE-50.md).

## Jarvis no tablet

A barra de aplicativos ajusta suas linhas ao espaço disponível. O Jarvis tem ícone de robô e texto **JARVIS**. Em **Atalhos de aplicativos**, mantenha Jarvis selecionado. O serviço continua reservado ao administrador; uma conta sem essa permissão não passa a ter acesso por causa da mudança visual. Reabra a tela para carregar a versão nova.

## Validação e recuperação

Testes sintéticos Python em docker/server/mirror/test_*.py, autenticação em docker/server/auth/test_auth.py e test_mirror_facade.py e verificações Node check_settings.mjs, check_calendar.mjs, check_backgrounds.mjs e check_pwa.mjs. Executar os scripts Node passando a raiz do repositório. As imagens alteradas são magicmirror, mirror-api e auth; openGym/Garmin e suas imagens não precisam ser reconstruídos.

O backup inclui mirror.sqlite3, preferências, catálogo e dados pessoais. Ao voltar para código anterior à release 48, restaurar coerentemente o snapshot anterior do Mirror: seu esquema antigo de configurações não reconhece as novas chaves. Não sobrepor um banco em uso. Seguir ATUALIZACAO.md.

## Imagens de fundo

Entre como administrador e abra **Configurar tela → Imagens de fundo**.

1. Em **Adicionar imagens**, escolha uma ou mais fotos do computador, tablet ou celular.
2. Clique em **Enviar imagens** e aguarde a confirmação. Os arquivos já ficam guardados na pasta do servidor; fotos repetidas não são duplicadas.
3. Marque as fotos que devem participar. Escolha **Alternar imagens selecionadas**, **Uma imagem selecionada** ou **Pôr do sol original**.
4. Informe **Trocar a cada (segundos)**, de 15 até 3.600, e clique em **Salvar configurações**.

O padrão inicial é 60 segundos. As fotos seguem a ordem em que são selecionadas; a opção fixa usa a primeira. A seleção é compartilhada com os usuários do portal. Enviar fotos não ativa a sequência até salvar a configuração. A troca pausa em segundo plano e só aplica uma foto depois de ela carregar.

Aceita JPG, PNG e WebP sem animação, até 12 MiB e 50 megapixels por imagem, com até 50 fotos na galeria. HEIC não é formato de envio: exporte a foto como JPEG quando o aparelho não fizer essa conversão. As cópias exibidas são ajustadas para a tela, respeitam a orientação e não carregam EXIF; os originais enviados permanecem privados no servidor. Não são enviados a serviços de IA.

Nesta instalação, a pasta é `/srv/auroralab/data/mirror/backgrounds`. Também é possível copiar fotos por SSH/SFTP com permissão administrativa; os arquivos devem ser legíveis pelo serviço Mirror (UID 65534). Depois clique em **Atualizar galeria** para selecionar os novos arquivos. O envio pelo próprio painel dispensa mexer em permissões. A pasta `.rendered` é gerada pelo serviço e contém as cópias de exibição; não é o local para colocar fotos novas.

Desmarcar uma foto a retira da sequência, preservando o arquivo. Esta release não acrescenta exclusão definitiva pelo navegador. Arquivos inválidos, links simbólicos e itens além do limite não são disponibilizados na galeria. Uma foto retirada manualmente da pasta deixa de ser disponibilizada; se uma imagem selecionada não carregar, o aplicativo tenta outra ou usa o fundo original.

A pasta e as preferências entram no backup Mirror já existente. Para retorno a código anterior à release 49, use o snapshot anterior do SQLite com suas imagens/código correspondentes: o esquema estrito anterior não reconhece os novos campos. Consulte ATUALIZACAO.md antes de restaurar sobre qualquer banco.
