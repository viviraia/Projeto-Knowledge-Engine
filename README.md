# Projeto Knowledge Engine - World Happiness

## Dataset
- Arquivo: world_happiness_report_2005_2025.csv
- Fonte: World Happiness Report (Kaggle)

## Campos selecionados (9)
- year
- country
- rank_in_year
- happiness_score
- explained_log_gdp_per_capita
- explained_social_support
- explained_healthy_life_expectancy
- explained_freedom
- explained_corruption

## Como gerar a base Prolog
Execute: python generate_kb.py

Isso gera o arquivo world_happiness_kb.pl com os fatos no formato:
- happiness(Year, Country, Rank, Score, LogGdp, SocialSupport, HealthyLife, Freedom, Corruption).

## Como rodar no Prolog
1. Carregue world_happiness_kb.pl na area Program.
2. Rode as queries na area Query.

## Perguntas e queries sofisticadas
1. Top 5 paises com maior media de felicidade entre 2019 e 2024.
   Query:
   ?- findall(Country, happiness(_, Country, _, _, _, _, _, _, _), Countries0),
      sort(Countries0, Countries),
      findall(Avg-Country,
            (member(Country, Countries),
             findall(Score,
                   (happiness(Year, Country, _, Score, _, _, _, _, _),
                  number(Score),
                  Year >= 2019,
                  Year =< 2024),
                   Scores),
             Scores \= [],
             sum_list(Scores, Sum),
             length(Scores, N),
             Avg is Sum / N),
            Pairs),
      sort(Pairs, Sorted),
      reverse(Sorted, Desc),
      length(Top, 5),
      append(Top, _, Desc).


2. Paises com maior melhora de felicidade do primeiro ao ultimo ano da base.
   Query:
   ?- findall(Country, happiness(_, Country, _, _, _, _, _, _, _), Countries0),
      sort(Countries0, Countries),
      findall(Delta-Country,
              (member(Country, Countries),
               setof(Year-Score,
                     (happiness(Year, Country, _, Score, _, _, _, _, _),
                      number(Score)),
                     YearScores),
               YearScores = [_FirstYear-FirstScore|_],
               last(YearScores, _LastYear-LastScore),
               Delta is LastScore - FirstScore),
              Pairs),
      sort(Pairs, Sorted),
      reverse(Sorted, Desc),
      length(Top, 5),
      append(Top, _, Desc).


3. Qual ano teve a maior media global de felicidade.
   Query:
   ?- findall(Year, happiness(Year, _, _, _, _, _, _, _, _), Years0),
      sort(Years0, Years),
      findall(Avg-Year,
            (member(Year, Years),
             findall(Score,
                   (happiness(Year, _, _, Score, _, _, _, _, _),
                  number(Score)),
                   Scores),
             Scores \= [],
             sum_list(Scores, Sum),
             length(Scores, N),
             Avg is Sum / N),
            Pairs),
      sort(Pairs, Sorted),
      last(Sorted, Avg-Year).

## Observacoes
- Valores ausentes nos campos explicativos sao gravados como na.
- As queries usam agregacao e ordenacao.
