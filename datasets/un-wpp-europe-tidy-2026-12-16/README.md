# European population in twelve revisions of the UN World Population Prospects, 1992 to 2024

Source: United Nations, Department of Economic and Social Affairs, Population Division; tidied by Diogo Ribeiro, <https://population.un.org/wpp/>. Licence: [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/).

One tidy table of the estimates and projections that the United Nations published for 40 European countries in twelve revisions, so that old projections can be scored with the history known at their own date, plus the annual variants and the components of change of WPP 2024. Built from three stored snapshots by scripts/build_un_wpp_europe_tidy.py; no value is interpolated or adjusted. Serbia, Montenegro and Kosovo have no comparable entry before 2010, and the 1992 Revision has no separate entry for the successor states of the Soviet Union (except the Baltic states), Czechoslovakia and Yugoslavia.

## Files

- `derived/population_by_revision.csv` (30,703 rows): Total population in thousands at multiples of five years, by revision (1992, 1994, 1996, 1998, 2000, 2002, 2010, 2012, 2015, 2017, 2019, 2024) and variant: estimate, medium, high and low (1992 to 2002 and 2024), lower80, upper80, lower95 and upper95 (2012 to 2024). "estimate" marks years up to the last five-year estimate of the revision; for 2019 that includes 2020, published in June 2019 and therefore a projection in substance.
- `derived/wpp2024_annual.csv` (58,400 rows): WPP 2024 mid-year population in thousands, annual, every published variant; "estimate" is the medium variant up to 2023.
- `derived/wpp2024_components.csv` (6,080 rows): WPP 2024 births, deaths and net migration in thousands, population at 1 January and 1 July, total fertility and life expectancy at birth, annual, estimates to 2023 and medium variant after.

## Checks

- The 2002 Revision values for Portugal equal the printed annex table (10,016 thousand in 2000, 10,030 in 2015, 9,834 in 2025).
- The 2025 to 2100 changes of the WPP 2024 medium variant equal the figures of a published map of Europe for 38 of 39 countries at its rounding; Germany is 13.2 million here and 13.1 million there (13,175 thousand).
- Age groups are complete for every country and year from 1990 in the 2010 to 2019 tables, or the build stops.

## Rebuild

```bash
pip install xlrd pyyaml
python -I scripts/build_un_wpp_europe_tidy.py
```

## Consumers

`medium-research-lab/population-forecast-backtest`.
