# Eurostat: farmland tenure, legal form, land prices and rents, and agricultural accounts, EU-27 and UK, retrieved 11 December 2026

Five Eurostat API responses kept byte for byte: agricultural area by tenure and by legal status of the holding, farmland prices and rents, and selected items of the economic accounts for agriculture, for the EU-27 aggregate, each member state and, where published, the United Kingdom. National aggregates only.

## Upstream identity

- Publisher: Eurostat (European Commission)
- Retrieved: **2026-12-11** with `python scripts/acquire_farmland_aggregates.py eu --output <folder>`
- `raw/manifest.json` records the exact URL, size, SHA-256 and retrieval time of every file.

## Files

| File | Bytes | SHA-256 | Content |
| --- | ---: | --- | --- |
| `raw/ef_mp_tenure.json` | 125,649 | `ae94cf4c13baf0e6a9616f415fd282656891b7b2a884770a9460dac10de059f5` | Utilised agricultural area and holdings by tenure and size class, 2005-2023. |
| `raw/ef_m_farmleg.json` | 75,637 | `84187b4c255b8720860f4b3708223119e6f4a5533ea200a042a53f72c736249e` | Area and holdings by legal status of the holding and size class, 2010-2023. |
| `raw/apri_lprc.json` | 13,653 | `3d61f82f57d2deb7fb783ffb20940393547867fa184ac5139ccdde085ccbd861` | Agricultural land prices, euro per hectare, 2011-2024. |
| `raw/apri_lrnt.json` | 11,282 | `3ec61393dffc58a8162578caa36b0a9bab14c33c6b9313baf07604713e366c5c` | Agricultural land rents, euro per hectare and year, 2011-2024. |
| `raw/aact_eaa01.json` | 81,050 | `ce580dd9ae98c379d87d2df61c198db490bfe0b27c3a338cec70f5a9098be2de` | Agricultural output, factor income, rents paid, interest paid and received and entrepreneurial income, million euro, current prices. |
| `raw/manifest.json` | 3,446 | `29119ee2fe8449790068e479d236b487a40b52d3fb35d14bb4546dc4c4953632` | Retrieval record: URL, size, SHA-256 and time for every file. |

## Known limits

- Tenure and legal status describe the holding that farms the land, not the owner of rented land.
- The UK is present to 2016 for tenure and legal status, to 2018 for land prices and to 2020 for the accounts.
- National series can break between survey rounds. Rented land in France falls from 21.5 to 16.9 million hectares between 2016 and 2020 in this table; check national metadata before reading such a change as real.
- Cells flagged `C` are confidential and have no value.
- Land price coverage is uneven: some member states publish few years.

## Licence and attribution

Eurostat free re-use policy (Commission Decision 2011/833/EU): <https://ec.europa.eu/eurostat/help/copyright-notice>.

> Source: Eurostat.
