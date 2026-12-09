# ECB structural financial indicators: banking concentration, EU-27, 2008-2025

Canonical snapshot of one ECB data portal response: the share of the five
largest credit institutions in total assets (CR5) and the Herfindahl index of
credit institutions' total assets, annual, for the 27 member states.

## Why this dataset is canonical

`DiogoRibeiro7/medium-research-lab` (study
`economics/concentration-owner-class`) uses banking as a descriptive case
beside the business statistics, because finance and insurance have no
structural business statistics by size class. No registry snapshot holds these
indicators and the portal serves only the current vintage, so the response is
kept byte for byte with its checksum. The study design was recorded before
acquisition at
https://github.com/DiogoRibeiro7/medium-research-lab/blob/1be497babc2265d966583213207286a07f65524d/studies/economics/concentration-owner-class/README.md.

## Upstream identity

- Publisher: European Central Bank
- Service: ECB data API, SDMX-CSV (`https://data-api.ecb.europa.eu/service/data/SSI/`)
- Retrieved: **2026-12-09T14:57:18Z** with `scripts/acquire_ecb_banking_concentration.py`
- `raw/manifest.json` records the exact URL, size, SHA-256 and retrieval time.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/ssi_concentration.csv` | 470,520 | `5ef075a1af75b222815bdc71dcd51a1d22ebd4edc287887a84f1c739ae43c396` |
| `raw/manifest.json` | | `0e7d825bfabad85221cee3b3f3fb1dbb8a67bbd3e51ecbddec2a44eb84848f66` |

`ssi_concentration.csv` holds 1,310 rows: CR5 (SSI indicator `S10`) with
counterpart area `A1` (2008 to 2025, Croatia from 2012) and `U6` (2008 to
2020, empty for some countries), and the Herfindahl index of total assets
(`H10`, `A1`, 2008 to 2025). Greece is `GR` in ECB area codes.

## Known limits

- Where both counterpart areas hold a CR5 value they agree, except five
  observations (Cyprus 2016 and 2020, Czechia, Spain and Luxembourg 2020).
  Use one area for a series, `A1` for the full period.
- Concentration is measured over credit institutions' total assets at national
  level. It says nothing about local markets or about lending to small firms.
- Recent years are subject to revision upstream; this snapshot keeps the
  values as retrieved.

## Licence and attribution

ECB statistics may be reused with attribution under the ECB's statistics reuse
policy. Use the attribution:

> Source: European Central Bank, Structural Financial Indicators.

The canonical metadata records `redistribution: allowed`.
