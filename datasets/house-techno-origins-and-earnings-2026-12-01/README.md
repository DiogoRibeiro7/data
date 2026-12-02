# House and techno: the cities, the machines and who earns now

Six small tables compiled by hand on 1 December 2026 for an essay on the Black and Latino DJs and producers who built house and techno in Chicago, New York and Detroit, and on who earns from the industry that grew out of their work. Every row carries the URL of the source used. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *House and techno: the cities, the machines and who earns now*, DiogoRibeiro7/data.

## Files

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/city_population.csv` | 16 | 5 | Census population of Detroit and Chicago (city limits), 1950-2020 |
| `raw/roland_machines.csv` | 3 | 8 | Roland TR-808, TB-303, TR-909: production years, US list price, approximate units made |
| `raw/tb303_price_points.csv` | 3 | 6 | TB-303: list price (1981), mid-1980s second-hand lower bound in Chicago, 2014 second-hand lower bound |
| `raw/forbes_top10_djs_2012_2019.csv` | 80 | 8 | Forbes' highest-paid DJs, top ten positions, 2012-2019, earnings in USD million, country of the act |
| `raw/djmag_number_one_1997_2026.csv` | 30 | 5 | DJ Mag Top 100 DJs public poll, number one each year, country |
| `raw/founding_figures.csv` | 19 | 4 | Reference list of founding-generation DJs and producers (Chicago, New York, Detroit) |

SHA-256 checksums are in `metadata.yaml`.

## Interpretation

- **Forbes lists are reproduced from press coverage.** Forbes' own pages are not always accessible; each year is taken from one press outlet that reproduced the list (`source_url`). Ties are kept as published in `rank_as_published`; `position` is the order 1-10. Two published totals check the rows: the 2016 top ten sums to USD 270.5 million, the total Forbes reported, and the 2014 top ten sums to USD 267.5 million against a reported "268 million".
- **Earnings are Forbes estimates**, pre-tax, for the twelve months to June of the list year, before agent, manager and lawyer fees.
- **Country** is the nationality usually given for the act (ISO 3166 alpha-3). Zedd is recorded as German (born in Russia, raised in Germany); Carl Cox as British (born in Oldham to Barbadian parents); Swedish House Mafia and The Chainsmokers as duos or groups of one nationality.
- **No race or ethnicity is coded** for any person in these tables. The founding-figures list is defined by role and scene from the sources cited, not by identity; presence checks in the companion code are exact name matches against it.
- **City population** is for city limits, not metropolitan areas; Detroit's suburbs grew while the city shrank.
- **Machine figures are approximate.** Roland gives "around" 12,000 TR-808 and 10,000 TB-303 units; production end years differ by a year between Roland's pages and Wikipedia, and the file notes which is used.
- **Price points are lower bounds** where the source says "as little as" or "over".

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `house-techno-origins` (contract `data_sources/house-techno-origins-and-earnings-2026-12-01.json`).
