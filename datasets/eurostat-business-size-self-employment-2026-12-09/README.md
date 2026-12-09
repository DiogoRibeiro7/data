# Eurostat: business statistics by size class, LFS self-employment by industry and population 15-64, EU-27

Canonical snapshot of eight Eurostat API responses: structural business
statistics by employment size class (the four 2008-2020 tables and the table
compiled from 2021), Labour Force Survey self-employment with and without
employees and employment by NACE section, and population aged 15 to 64, for
the 27 member states.

## Why this dataset is canonical

`DiogoRibeiro7/medium-research-lab` (study
`economics/concentration-owner-class`) tests whether the people who own their
own work fell more in the EU country-industry cells where large firms took a
larger share of employment. It needs the size-class distribution of
enterprises, persons employed and turnover by industry, self-employment by
industry and a population denominator. No registry snapshot holds business
statistics by size class or self-employment by industry, and Eurostat's API
serves only the current vintage, so the responses are kept byte for byte with
checksums. The study design was recorded before acquisition at
https://github.com/DiogoRibeiro7/medium-research-lab/blob/1be497babc2265d966583213207286a07f65524d/studies/economics/concentration-owner-class/README.md.

## Upstream identity

- Publisher: Eurostat (European Commission)
- Service: dissemination API, JSON-stat 2.0
  (`https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data`)
- Retrieved: **2026-12-09T14:56:36Z** to **2026-12-09T14:57:00Z** with
  `scripts/acquire_eurostat_business_size_self_employment.py`
- `raw/manifest.json` records the exact URL, size, SHA-256, upstream `updated`
  stamp and retrieval time of every file.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/sbs_sc_ind_r2.json` | 3,322,485 | `86a94d3e0a51332079e38b929941e35c9ac888b144290e388040669c5dcb9970` |
| `raw/sbs_sc_con_r2.json` | 354,731 | `72b51d4bff0da8aa0e00a64b00ad9c3cf26c3c42d86b04b4f41fd71b5a927b37` |
| `raw/sbs_sc_dt_r2.json` | 433,406 | `9fc23f7d877d7624ea7cc2d2c744c30dc025b83e31b8113eaca0ed61771a3f5f` |
| `raw/sbs_sc_1b_se_r2.json` | 3,640,310 | `e7cf401cdc0d2190e9b604a7b9e00474ccd31b3685303f07685d1bc7f88925c9` |
| `raw/sbs_sc_ovw.json` | 3,038,507 | `4ac584721bed1d8bcf81f216b65e125af5c1e8936431941297371d9d21037db0` |
| `raw/lfsa_esgan2.json` | 446,293 | `a5e7d896c3f2fa1e8b6dcc357bdde9eb4adec18347c18fd66ec1fc1454e8bbe0` |
| `raw/lfsa_egan2.json` | 167,271 | `8b5b9da4bba4668c3eebb61fdad290627baa0d438845ba7deca7f90a0c15c46e` |
| `raw/demo_pjanbroad.json` | 10,926 | `030fafa43b7f58c15c2a040588f4c55f5b6929fc0ff809c78f6fa8c03f11b208` |
| `raw/manifest.json` | | `4350e48d912d07a3865f622989b6bef3fc916555a99e8bc76c1d306a42f3dd47` |

What each file holds:

- `sbs_sc_ind_r2.json`, `sbs_sc_con_r2.json`, `sbs_sc_dt_r2.json`,
  `sbs_sc_1b_se_r2.json`: enterprises (V11110), persons employed (V16110) and
  turnover (V12110) by employment size class for industry (B to E),
  construction (F), distributive trades (G) and services (H to N, S95), NACE
  sections and 2-digit divisions, 2008 to 2020. Industry and construction use
  the size class 0-9; trade and services split it into 0-1 and 2-9.
- `sbs_sc_ovw.json`: enterprises (ENT_NR), persons employed (EMP_NR),
  employees (SAL_NR) and net turnover (NETTUR_MEUR) by size class, sections and
  divisions B to N plus S95, 2021 onward.
- `lfsa_esgan2.json`: self-employed persons (SELF), with employees (SELF_S) and
  without employees (SELF_NS), by NACE section, ages 15 and over, thousands,
  2008 onward.
- `lfsa_egan2.json`: employment by NACE section, ages 15 and over, thousands,
  2008 onward.
- `demo_pjanbroad.json`: population on 1 January aged 15 to 64, 2008 onward.

## Known limits

- The 2008-2020 size-class tables and `sbs_sc_ovw` break with each other: the
  later table follows the European business statistics regulation (statistical
  unit, coverage and some definitions change). Never splice them.
- Many size-class cells are confidential and absent, especially the class of
  250 or more persons employed in small member states. Their status flags
  (`C`) are kept. Break (`b`), provisional (`p`), estimated (`e`) and
  low-reliability (`u`) flags are kept as published.
- The Labour Force Survey series break in 2021 (integrated European social
  statistics regulation) and carry many low-reliability flags (`u`) for small
  sections in small member states.
- The two sources count owners differently: the Labour Force Survey counts
  people who incorporated their business as self-employed, while business
  statistics count enterprises.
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
