from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("world_happiness_report_2005_2025.csv")
OUTPUT_FILE = Path(__file__).with_name("world_happiness_kb.pl")


def slugify_country(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    ascii_text = ascii_text.lower()
    ascii_text = re.sub(r"[^a-z0-9]+", "_", ascii_text).strip("_")
    return ascii_text or "unknown"


def field_or_na(value: str | None) -> str:
    if value is None:
        return "na"
    value = value.strip()
    return value if value else "na"


def build_fact(row: dict[str, str]) -> str:
    year = field_or_na(row.get("year"))
    country = slugify_country(row.get("country", ""))
    rank = field_or_na(row.get("rank_in_year"))
    score = field_or_na(row.get("happiness_score"))
    log_gdp = field_or_na(row.get("explained_log_gdp_per_capita"))
    social = field_or_na(row.get("explained_social_support"))
    health = field_or_na(row.get("explained_healthy_life_expectancy"))
    freedom = field_or_na(row.get("explained_freedom"))
    corruption = field_or_na(row.get("explained_corruption"))

    return (
        "happiness("
        f"{year}, {country}, {rank}, {score}, {log_gdp}, "
        f"{social}, {health}, {freedom}, {corruption}"
        ")."
    )


def main() -> int:
    if not INPUT_FILE.exists():
        print(f"Input file not found: {INPUT_FILE}")
        return 1

    lines: list[str] = [
   "",
        ":- use_module(library(lists)).",
        
        """/*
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
      */"""
    ]

    count = 0
    with INPUT_FILE.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            lines.append(build_fact(row))
            count += 1

    
    OUTPUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT_FILE} with {count} facts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
