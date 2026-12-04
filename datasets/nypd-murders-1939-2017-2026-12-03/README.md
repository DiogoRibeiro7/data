# New York City murders, 1939-2017

The historical murder count table printed in the New York City Police Department press release of 5 January 2018, *Fewest Annual Murders and Shooting Incidents Ever Recorded in the Modern Era*, published on the [NYC Government Publications Portal](https://a860-gpp.nyc.gov/downloads/k3569494s?locale=en). Transcribed by hand on 3 December 2026 because the portal could not be reached from the compiling environment, so the original PDF is not stored here.

## File

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/nypd_murders_1939_2017.csv` | 79 | 4 | year, murders, rate per 100,000, population basis |

SHA-256 checksums are in `metadata.yaml`.

## Interpretation

- The NYPD notes that all crime statistics in the release are preliminary and subject to revision. Other NYPD publications give slightly different totals for some years, for example 2,262 rather than 2,245 for 1990.
- The rates are printed truncated, not rounded. Every row except 1959 and 1960 reproduces from the count and the population basis to one decimal. For 1959 and 1960 the printed rate is 4.6 while the count and population give 5.0. The values are kept as printed.
- The population basis changes only when a new census or estimate is adopted, so the rates move in steps with it. Use the counts for year-on-year comparisons.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `new-york-dance-clubs` (contract `data_sources/nypd-murders-1939-2017-2026-12-03.json`).
