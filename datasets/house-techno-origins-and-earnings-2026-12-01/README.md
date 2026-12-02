# House and techno: the cities, the machines and who earns now

Six small tables compiled by hand on 1 December 2026 for an essay on the Black and Latino DJs and producers who built house and techno in Chicago, New York and Detroit, and on who earns from the industry that grew out of their work. Every row carries the URL of the source used. Source URLs were checked row by row on 2 December 2026, and mirror or mismatched URLs were replaced with canonical sources. No value changed. Cite as: Ribeiro, D. (2026), *House and techno: the cities, the machines and who earns now*, DiogoRibeiro7/data.

## Files

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/city_population.csv` | 16 | 5 | Census population of Detroit and Chicago (city limits), 1950-2020 |
| `raw/roland_machines.csv` | 3 | 9 | Roland TR-808, TB-303, TR-909: production years, US list price, approximate units made |
| `raw/tb303_price_points.csv` | 3 | 6 | TB-303: list price (1981), mid-1980s (1984-1987) second-hand lower bound in Chicago, 2014 second-hand lower bound |
| `raw/forbes_top10_djs_2012_2019.csv` | 80 | 8 | Forbes' highest-paid DJs, top ten positions, 2012-2019, earnings in USD million, country of the act |
| `raw/djmag_number_one_1997_2026.csv` | 30 | 5 | DJ Mag Top 100 DJs public poll, number one each year, country |
| `raw/founding_figures.csv` | 19 | 4 | Reference list of founding-generation DJs and producers (Chicago, New York, Detroit) |

SHA-256 checksums are in `metadata.yaml`.

## Sources and terms

The upstream publishers are named row by row in `source_url`: the U.S. Census Bureau (Working Paper 27 tables, QuickFacts and the history pages), WDET, FHFA, Roland Corporation, Wikipedia, Attack Magazine, Forbes (as reproduced by Synthtopia, Spin, Alternative Press, Complex, DJ Mag, The Fader, MusicRadar and Yahoo), DJ Mag, VRT NWS, Rolling Stone, Chicago magazine and Resident Advisor.

What the tables take from those pages is facts, namely counts, years, prices, names, ranks and roles, plus a few short phrases quoted with attribution in the `note` columns. No article text, table layout or image is reproduced. The upstream pages keep their own terms: the Census Bureau and FHFA pages are U.S. government works in the public domain, Wikipedia text is CC BY-SA 4.0, and the Roland, magazine and press pages are under their publishers' copyright. The [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) licence of this dataset covers the compilation, that is the selection, arrangement, codes and notes, and grants no rights over the upstream texts.

## Interpretation

- **Forbes lists are reproduced from press coverage.** Forbes' own pages are not always accessible, so each year is taken from one press outlet that reproduced the list (`source_url`). Ties are kept as published in `rank_as_published`, and `position` is the order 1-10. Two published totals check the rows: the 2016 top ten sums to USD 270.5 million, the total Forbes reported, and the 2014 top ten sums to USD 267.5 million against a reported "268 million".
- **Earnings are Forbes estimates**, pre-tax, for the twelve months to June of the list year, before agent, manager and lawyer fees.
- **Country** is the nationality usually given for the act (ISO 3166 alpha-3). Zedd is recorded as German (born in Russia, raised in Germany), Carl Cox as British (born in Oldham to Barbadian parents), and Swedish House Mafia and The Chainsmokers as duos or groups of one nationality.
- **DJ Mag number ones** come from Wikipedia's list of poll winners for 1997-2014 and 2025, and from DJ Mag or press reports of the poll for the other years.
- **No race or ethnicity is coded** for any person in these tables. The founding-figures list is defined by role and scene from the sources cited, not by identity, and presence checks in the companion code are exact name matches against it.
- **City population** is for city limits, not metropolitan areas. Detroit's suburbs grew while the city shrank. Chicago's 1960, 1970 and 1980 counts come from the Census Bureau's tables of the 100 largest urban places (Working Paper 27).
- **Machine figures are approximate.** Roland gives "around" 12,000 TR-808 and 10,000 TB-303 units (`source_url`). List prices and production end years come from Wikipedia (`secondary_source_url` for the TR-808 and TB-303). Roland's pages give end years about a year apart from these, and for the TR-909 Wikipedia's infobox says 1983-1985 while its text says production stopped after one year, with the TR-707 following in 1984. The file keeps the infobox years and the `note` column says so.
- **Price points are lower bounds** where the source says "as little as" or "over". The Chicago second-hand price is undated by its source, which places it after Roland discontinued the TB-303 and sold off its stock and before Acid Tracks (1987), so `mid-1980s` means 1984-1987. The 2014 price comes from Wikipedia's citation of The Guardian (15 February 2014). The copy read on 1 December 2026 said over GBP 1,000 and the current article says over GBP 1,200, so 1,000 is kept as the lower bound both versions support.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `house-techno-origins` (contract `data_sources/house-techno-origins-and-earnings-2026-12-01.json`). The consumer is pinned to registry commit `bccfde5`, which holds the same values with the earlier source URLs.
