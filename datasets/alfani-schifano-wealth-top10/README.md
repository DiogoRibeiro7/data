# Alfani and Schifano: historical top 10% wealth shares, 1820-2010 (snapshot of 2026-12-09)

Source: Guido Alfani and Sonia Schifano; Clio Infra / DataverseNL, https://doi.org/10.34894/AYMP5W. Licence: [CC0 1.0 (DataverseNL release 1.2)](https://creativecommons.org/publicdomain/zero/1.0/).

## Why the bytes are stored here

Consumers used to download these files from the live host, which can change or remove them. These are the exact files listed in the consumer contract, downloaded on 2026-12-09 and checked against it (every file matched its pin). The live-host history stays in [`external/alfani-schifano-wealth-top10`](../../external/alfani-schifano-wealth-top10/).

## Files

2 files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.

## Consumers

see consumers/, through the contract named in `metadata.yaml`. See `consumers/`.

## Source documentation review

The exact, checksum-pinned `raw/Wealth_Top10_percent_share.doc` describes
Global Wealth Inequality, Alfani and Schifano, production date 10 March
2020, original version 1. It defines country-level top-decile wealth share
as a percentage and reports coverage of 39 countries in 1820–2010.
It refers readers to the [OECD chapter](https://www.oecd.org/en/publications/how-was-life-volume-ii_3d96efc5-en/full-report/component-10.html)
for collection methods, underlying sources and data quality (Table 5.1).
No additional reuse condition is stated in this source document. The
DataverseNL v1.2 deposit grants CC0 1.0; see the linked external record.
The chapter's text and figures are not included in that grant.

## Normalized observations

`derived/wealth_top10_observations.csv` contains exactly 240 populated estimates for 39 country
names and 39 original country codes, spanning 1820–2010. The source
workbook's 551 year headings are not 551 years of observations per country.

| Column | Meaning |
| --- | --- |
| webmapper_code | Original Webmapper entity string |
| webmapper_numeric_code | Original Webmapper numeric identifier |
| ccode | Original country code, not independently harmonized |
| country_name | Original country name |
| start_year, end_year | Map entity boundary dates, not observation coverage |
| year | Year of the source cell |
| wealth_top10_percent | Share of aggregate wealth held by the top 10%, in percent |
| source_row | Original one-based row on Sheet1 |

The natural key is `(ccode, year)` for this exact vintage. All nonblank
estimates are retained with their source numeric text, including
reconstructions and estimates preceding the map entity's start date.
A missing country-year is absent, never zero or an imputed estimate.
Do not identify the Webmapper codes with ISO codes or interpret the
boundary dates as the start/end of historical series. The source
workbook does not distinguish measurement quality at the cell level;
consult the cited chapter and its underlying sources before comparing
levels or trends.

Reproduce or verify the committed CSV without network access:

```bash
python scripts/normalize_wealth_top10.py
python scripts/normalize_wealth_top10.py --check
python -m unittest discover -s tests -p test_normalize_wealth_top10.py -v
```

The transformation is pinned to the original workbook SHA-256, preserves
all 240 estimates and validates the unique country-code/year key.
The derived CSV is a reusable registry asset, not a hosted publication.
The platform can consume it using its existing CSV Silver recipe.
