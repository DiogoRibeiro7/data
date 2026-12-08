# Eurostat: LFS unemployment rate and general government gross debt, EU-27, 1995–2025

Canonical snapshot of two Eurostat API responses: the annual Labour Force
Survey unemployment rate and general government gross debt in percent of GDP,
for the 27 member states.

## Why this dataset is canonical

`DiogoRibeiro7/medium-research-lab` (study
`statistics/lagged-policy-correlations`) needs annual unemployment and gross
debt for every member state from 1995 to reproduce its lagged correlation
matrices exactly. The registry already holds the fiscal ratios, real GDP
growth and HICP inflation the study uses
(`eurostat-government-spending-gdp-2026-11-28`,
`eurostat-debt-adjustment-incidence-2026-12-01`), but no snapshot holds a
complete EU-27 unemployment rate or gross debt series. Eurostat's API serves
only the current vintage, so the responses are kept byte for byte with
checksums.

`une_rt_a`, the headline unemployment table, now starts in 2009 for most
member states. `lfsa_urgan` keeps the Labour Force Survey series from 1995
(later for some members), with Eurostat's break flags.

## Upstream identity

- Publisher: Eurostat (European Commission)
- Service: dissemination API, JSON-stat 2.0
  (`https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data`)
- Retrieved: **2026-12-08T23:37:56Z** to **2026-12-08T23:37:57Z** with
  `scripts/acquire_eurostat_unemployment_gross_debt.py`
- `raw/manifest.json` records the exact URL, size, SHA-256, upstream `updated`
  stamp and retrieval time of every file.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/lfsa_urgan.json` | 14,193 | `691b7d5c0482c0e31a90d9a0b0af04d7ccb581067bfe40b623b3f69f5b04b283` |
| `raw/gov_10dd_edpt1.json` | 13,197 | `f70f10824e9f5e288114934095577b50438c10de3796a2410b402847736cae05` |
| `raw/manifest.json` | | `0366c61b9389c291bcc652a8737ab10f70d169bc137307900fe82d429e446641` |

What each file holds:

- `lfsa_urgan.json`: unemployment rate, percent of the labour force, total
  sex, ages 15 to 74, all citizenships, annual, 1995 onward (upstream updated
  2026-10-30). 796 observations. Bulgaria, Cyprus and Malta start in 2000,
  Croatia in 2002, and several others between 1996 and 1998.
- `gov_10dd_edpt1.json`: general government (S13) gross debt (GD), percent of
  GDP, annual, 1995 onward, from the excessive deficit procedure notification
  tables (upstream updated 2026-10-21). 832 observations. Denmark starts in
  2000.

## Known limits

- Eurostat flags 127 breaks in time series (`b`, including three `bd`) in
  `lfsa_urgan`. They cluster in 2005 (27 flags) and 2021 (27 flags, the
  integrated European social statistics regulation). A change in the rate
  across a break year mixes economic change with a change in measurement.
- `lfsa_urgan` is the Labour Force Survey series, not the monthly
  unemployment series behind `une_rt_a`; annual values can differ slightly
  between the two tables.
- Recent years are subject to revision upstream; this snapshot keeps the
  values as retrieved.

## Reading the files

They are JSON-stat 2.0 documents. Observations sit in a flat `value` object
keyed by the row-major position over the dimensions in `id`, with sizes in
`size`. Missing observations are absent. Status flags are in `status`, keyed
the same way.

## Licence and attribution

Eurostat data may be reused free of charge for commercial and non-commercial
purposes, with acknowledgement of the source, under the Commission's reuse
policy (Decision 2011/833/EU), subject to the exceptions in Eurostat's
copyright notice. Use the attribution:

> Source: Eurostat.

The canonical metadata records `redistribution: allowed`.
