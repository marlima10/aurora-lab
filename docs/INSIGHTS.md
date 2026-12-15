# Insights no Aurora LAB

Abra o Mirror com sua conta Aurora LAB e selecione **Insights**. Os botões de período atualizam o relatório. O link guarda a seleção.

A apresentação vertical avança a cada sete segundos e para no último slide. Passe o mouse sobre o slide ou use Tab para revelar os controles no computador. No celular, os controles ficam visíveis, deslizar troca de slide e tocar no cartão pausa ou retoma. As setas também trocam de slide. Com movimento reduzido, a apresentação começa pausada.

| Período | Intervalo no calendário de São Paulo |
| --- | --- |
| Semana | Segunda-feira até hoje |
| Mês atual | Primeiro dia do mês até hoje |
| Ano | Primeiro de janeiro até hoje ou até 31 de dezembro de um ano encerrado |

## Métricas e conferência

| Métrica | Fonte e cálculo |
| --- | --- |
| Atividades e tempo em movimento | Garmin Connect → Relatórios → Atividades. A soma usa apenas atividades com tempo em movimento preenchido. |
| Distância | Garmin Connect → Relatórios → Atividades. Corrida, pedal, incluindo virtual, e natação são agrupados por esporte. |
| Intervalo mais forte | Maior soma de tempo em movimento por dia, semana ou mês. A semana é cortada no limite do mês quando necessário. |
| Atividade mais longa e sequência | Garmin Connect → Atividades e Calendário. A duração é o tempo em movimento. A sequência usa as datas locais das atividades. |
| Sono e Body Battery | Garmin Connect → Sono e Body Battery. Média das noites com dados e média dos picos diários válidos, respectivamente. |
| Peso | openGym → Peso corporal. Último valor no período, variação desde o primeiro registro válido e último valor de cada mês no gráfico anual. |

O próprio relatório lista onde conferir as métricas exibidas. Slides sem dados são omitidos. O primeiro cálculo pode levar alguns instantes.

## Privacidade, imagens e trilhas

- O login central determina o perfil. Contas com Garmin próprio veem o relatório individual. A visão familiar apresenta somas de pelo menos dois perfis participantes, sem identificação individual e sem peso. A inclusão na soma pode ser alterada em **Garmin**.
- O servidor guarda apenas agregados Garmin por perfil e período por até uma hora. O openGym é consultado com GET. O peso fica fora das imagens por padrão, inclusive no resumo.
- **Baixar slide (PNG)** gera um arquivo de 1080 × 1920. **Baixar todos (ZIP)** reúne os slides no navegador. Marque **Incluir peso nas imagens** só quando quiser exportar esse dado.
- **Escutar trilha**, no ícone do alto-falante, inicia a música após o toque. Semana usa o mês da segunda-feira, Mês atual usa a faixa mensal e Ano usa a faixa anual. Use **Silenciar trilha** para parar a música. A biblioteca privada é sincronizada em modo somente leitura a cada seis horas.
- A configuração do OpenCloud e a implantação estão no [guia de atualização](ATUALIZACAO.md#trilhas-dos-insights-no-opencloud).

## Fonte dos Insights a partir da 6.3.0

Semana, Mês atual e Ano consultam somente os registros do perfil openGym. O seletor anual lista anos com treinos ou peso, e começa no ano corrente. Atividades importadas entram como registros já gravados no openGym. O relatório usa a duração registrada entre início e fim, contagem por modalidade, calorias preenchidas com a indicação de cobertura, sequência de dias e séries com carga ou repetições. Rotinas cadastradas aparecem no resumo individual como informação de planejamento. O peso individual mantém a proteção na exportação. Distância, sono e Body Battery ficam fora desta atualização.

No painel **Conferir no openGym**, veja onde consultar os números. A visão familiar exclui peso e exige treinos de pelo menos dois perfis que participam do total. A sincronização e a importação Garmin permanecem disponíveis no openGym.

## Distância nos Insights

O slide apresenta quilômetros por modalidade em Semana, Mês atual e Ano. O cálculo multiplica os minutos pela velocidade em km/h de cada série concluída de cardio e divide por 60. Essa é a unidade que o openGym grava, inclusive quando a interface exibe mph. Atividades importadas usam a modalidade registrada. Séries sem modalidade identificável aparecem em **cardio**. O slide informa quantos treinos tinham dados suficientes para calcular a distância.
