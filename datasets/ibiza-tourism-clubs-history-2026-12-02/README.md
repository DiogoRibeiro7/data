# Ibiza 1900-2025: population, beds, flights, club tickets and a timeline

Ten small tables compiled by hand on 2 December 2026 for an essay on the history of Ibiza, from the hippie years of the 1960s to the hyperclub of 2025. Every row carries the URL of the source used. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *Ibiza 1900-2025: population, tourist beds, hotel concentration, airport traffic, club ticketing and a dated timeline*, DiogoRibeiro7/data.

## Files

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/ibiza_town_share_1900_1978.csv` | 11 | 5 | Ibiza town population and its share of the island, 1900-1978 |
| `raw/island_population.csv` | 8 | 7 | Island population at dated points 1978-2025, with the type of series |
| `raw/airport_passengers_2000_2025.csv` | 26 | 6 | Airport passengers and aircraft movements, 2000-2025 |
| `raw/airport_monthly_2025.csv` | 8 | 6 | Airport passengers by month in 2025, January to May combined |
| `raw/lodging_structure_1960_2000.csv` | 34 | 5 | Lodgings by type and average beds, Ibiza and Formentera, every five years 1960-2000 |
| `raw/hotel_top5_companies_1970_2000.csv` | 35 | 5 | The five largest hotel companies and their share of hotel beds, 1970-2000 |
| `raw/hotel_concentration_indices_1970_2000.csv` | 7 | 9 | Printed C5, Herfindahl index, representative firm size and equivalent firms, 1970-2000 |
| `raw/club_ticketing_ims.csv` | 5 | 8 | IMS club ticketing revenue, events per venue, prices and tickets, 2019 and 2022-2025 |
| `raw/tourism_pressure_indicators.csv` | 10 | 8 | Tourists, stays and spending in 2024, tourist pressure, peak human pressure |
| `raw/timeline.csv` | 27 | 7 | Dated events in venues, ownership and policy, 1966-2025 |

SHA-256 checksums are in `metadata.yaml`.

## Interpretation

- **Population before 1978** is not printed for the island as a whole in the source. The 1979 field guide by Joan Vilà Valentí and Rosa Vallès gives the population of Ibiza town and its percentage of the island, so the island figure is implied as town population divided by share. Rounding of the share to two decimals moves the implied figure by about ten people. The implied 1978 value (about 53,960) matches the guide's own rounded estimate of 54,000. Before 1960 Spanish censuses counted the population present (de hecho), from 1960 the resident population (de derecho), and 1965 and 1975 are register years.
- **Population after 1978** mixes four products, flagged in `series_type`. Growth between two rows of different types mixes a measurement change with a population change, so the companion only compares long spans. For 1 January 2023 the municipal register (157,805) and the INE figure (159,180) differ by 1,375 people.
- **Lodgings 1960-2000** cover Ibiza and Formentera together, as in Cirer Costa (2010). Beds are not printed and are implied as lodgings times average beds. The apartment row of Table 1 has seven values and is placed in 1970-2000, the only placement under which inns, apartments and hotels add up to the printed total of lodgings in every year. The implied totals agree with the printed overall averages and, within rounding, with the representative firm size times the number of equivalent firms in Table 3.
- **Hotel concentration** shares are percentages of hotel beds. In every year the sum of the squared top-five shares exceeds the all-lodgings Herfindahl index, so they cannot be shares of all lodgings, and it sits below the hotel index, as it must. The printed C5 differs from the sum of the five shares by up to one point in 1990-2000, which is rounding. Fiesta is the Matutes group, later Fiesta Hotel Group and, from 2012, Palladium Hotel Group.
- **Airport passengers** count arrivals and departures, so a visitor who flies in and out counts twice, and residents' trips count too. The 2025 monthly rows come from Aena's monthly releases and add up exactly to the cumulative totals those releases print, which also confirms that the undated May, June and August releases refer to 2025.
- **Club ticketing** is the IMS Business Report figure, compiled by MIDiA Research, nominal euros, tickets only, VIP and drinks excluded. Events per venue are an average across the venues counted, and the set of venues changes (Privilege closed after 2019, [UNVRS] opened in 2025). The 2022 ticket count (2.5 million) and average price (EUR 44) multiply to EUR 110 million, not the EUR 124 million printed, so at least one of the three is on a different basis.
- **Human pressure** is Ibestat's estimate of the number of people on the island on a given day, residents and visitors. Ibiza and Formentera are separated from 2016. Annual and monthly releases print different peaks for the same day, and the notes give both. Treat the figures as orders of magnitude.
- **Timeline** is a documented list of events, not a census of venues. Where sources disagree on a date or a price (Ku 1978 or 1979, the end of Manumission at Privilege, the 2023 Pacha price) the note gives both.

## Related data

Spain's annual HICP, used to put club ticketing in constant euros, is not repeated here. It is `datasets/eurostat-services-relative-prices/raw/prc_hicp_aind.json` at registry commit `61f630990532bd6bcf6793621d6646d50be23d5c`, which the companion reuses at that pinned commit.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `ibiza-history` (contract `data_sources/ibiza-tourism-clubs-history-2026-12-02.json`).
