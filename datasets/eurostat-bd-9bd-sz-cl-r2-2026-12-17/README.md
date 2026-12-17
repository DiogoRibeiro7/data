# Eurostat business demography by size class and NACE Rev. 2 activity (bd_9bd_sz_cl_r2, 2004-2020): enterprise births and the number of each birth cohort still active one to five years later (snapshot of 2026-12-17)

Source: Eurostat (European Commission), from the national business registers (structural business statistics), https://ec.europa.eu/eurostat/databrowser/view/bd_9bd_sz_cl_r2/default/table. Licence: [Eurostat free re-use policy (Commission Decision 2011/833/EU)](https://ec.europa.eu/eurostat/help/copyright-notice).

## Why the bytes are stored here

Consumers used to download these files from the live host, which can change or remove them. These are the exact files listed in the consumer contract, downloaded on 2026-12-17 and checked against it (every file matched its pin). The live-host history stays in [`external/eurostat-business-demography`](../../external/eurostat-business-demography/).

## Files

1 files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.

## Consumers

`medium-research-lab/survival-analysis-for-data-scientists`, through the contract named in `metadata.yaml`. See `consumers/`.

## Data notes

- One JSON-stat 2.0 response: dimensions `freq`, `indic_sb` (`V11920` births in t, `V11941` to `V11945` enterprises born in t-1 to t-5 still active in t), `sizeclas` (`TOTAL`), `nace_r2` (sections B to N and `B-N_X_K642`), `geo` (40 codes) and `time` (2004 to 2020). 32,855 values are present.
- A cohort born in year c is followed through `V11920` in c and `V1194k` in c+k. 3,102 combinations of geography, section and cohort have births and all five survivor counts, 3,035 of them for single countries rather than EU aggregates. In 103 of those a survivor count is higher than the one before, which reactivations and late registrations can produce.
- Status flags mark provisional values (`p`), breaks (`b`), estimates (`e`), differing definitions (`d`), low reliability (`u`) and confidential cells (`C`).
