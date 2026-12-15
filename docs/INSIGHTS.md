# Insights no Aurora LAB

Abra o Mirror com sua conta Aurora LAB e selecione **Insights**. Os botões de período atualizam o relatório. O link guarda a seleção.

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
- **Tocar com música** inicia a trilha após o toque. Semana usa o mês da segunda-feira, Mês atual usa a faixa mensal e Ano usa a faixa anual. Use **Silenciar** para parar. A biblioteca privada é sincronizada em modo somente leitura a cada seis horas.
- A configuração do OpenCloud e a implantação estão no [guia de atualização](ATUALIZACAO.md#trilhas-dos-insights-no-opencloud).
