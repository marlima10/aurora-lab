# Insights no Aurora LAB

Abra o Mirror com sua conta Aurora LAB e selecione **Insights**. Os botões de período atualizam o relatório. O link guarda a seleção.

A apresentação vertical avança a cada sete segundos e para no último slide. Passe o mouse sobre o slide ou use Tab para revelar os controles no computador. No celular, os controles ficam visíveis, deslizar troca de slide e tocar no cartão pausa ou retoma. As setas também trocam de slide. Com movimento reduzido, a apresentação começa pausada.

| Período | Intervalo no calendário de São Paulo |
| --- | --- |
| Semana | Segunda-feira até hoje |
| Mês atual | Primeiro dia do mês até hoje |
| Ano | Primeiro de janeiro até hoje ou até 31 de dezembro de um ano encerrado |

## Métricas e conferência

Semana, Mês atual e Ano usam os registros do openGym. O seletor anual lista anos com treinos ou peso e abre no ano corrente. Importações Garmin entram como treinos já gravados no openGym.

| Métrica | Onde conferir no openGym |
| --- | --- |
| Treinos, duração e modalidade | Histórico. A duração usa os horários de início e fim registrados. |
| Calorias | Histórico. O slide mostra o total registrado e quantos treinos tinham calorias. |
| Intervalo mais forte, treino mais longo e sequência | Histórico. A duração é agrupada por dia, semana ou mês conforme o período. A sequência usa dias consecutivos com treino. |
| Séries e rotinas | Histórico de séries com carga ou repetições e rotinas cadastradas do perfil individual. |
| Peso | Peso corporal. Último valor e variação desde o primeiro registro válido no período. O gráfico anual usa o último valor de cada mês. |

O menu **Conferir no openGym** explica cada cálculo. Slides sem dados são omitidos. O primeiro cálculo pode levar alguns instantes.

## Privacidade, imagens e trilhas

- A sessão do Aurora LAB seleciona o perfil. A visão familiar agrega treinos de pelo menos dois perfis participantes, sem identificação individual nem peso.
- O openGym é consultado em modo somente leitura. O peso fica fora das imagens por padrão, inclusive no resumo.
- **Baixar slide (PNG)** gera um arquivo de 1080 × 1920. **Baixar todos (ZIP)** reúne os slides no navegador. Marque **Incluir peso nas imagens** só quando quiser exportar esse dado.
- **Escutar trilha** inicia o áudio após interação. Semana usa o mês da segunda-feira, Mês atual usa a faixa mensal e Ano usa a faixa anual. **Silenciar trilha** para o áudio sem interromper os slides. A biblioteca privada é sincronizada em modo somente leitura a cada seis horas.
- Veja a configuração do OpenCloud no [guia de atualização](ATUALIZACAO.md#trilhas-dos-insights-no-opencloud).

## Distância nos Insights

O slide apresenta quilômetros por modalidade em Semana, Mês atual e Ano. O cálculo multiplica os minutos pela velocidade em km/h de cada série concluída de cardio e divide por 60. Essa é a unidade que o openGym grava, inclusive quando a interface exibe mph. Atividades importadas usam a modalidade registrada. Séries sem modalidade identificável aparecem em **cardio**. O slide informa quantos treinos tinham dados suficientes para calcular a distância.
