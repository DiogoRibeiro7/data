# US: farmland tenure, farm sector debt and bankruptcy filings by chapter, retrieved 11 December 2026

USDA ERS farm income and wealth statistics (December 2026 release), US Courts Table F-2 for eight calendar years, and national rows on owned and rented land and farm size extracted unchanged from the USDA NASS Quick Stats bulk file. Aggregates only.

## Upstream identity

- Publisher: USDA Economic Research Service; USDA National Agricultural Statistics Service; Administrative Office of the US Courts
- Retrieved: **2026-12-11** with `python scripts/acquire_farmland_aggregates.py us --output <folder>`
- `raw/manifest.json` records the exact URL, size, SHA-256 and retrieval time of every file.

## Files

| File | Bytes | SHA-256 | Content |
| --- | ---: | --- | --- |
| `raw/december-2-2026-release.zip` | 6,375,518 | `7175f6c8643c438e35550f98975f7bd9b1c776399a59a961bba2e23b5e934c3b` | One CSV with US and state farm income and balance sheet series; farm debt stocks are national. |
| `raw/bf_f2_1231.2016.pdf` | 85,588 | `4f55e27f835a25e9c8b5530b427db3c64f67e5a29caa783f7f86c6f7e8f395df` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `raw/bf_f2_1231.2017.pdf` | 97,806 | `4bea453ac533293ddb7c0126e08adbaf3bca25a11de1007a349294ad1778e702` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `raw/bf_f2_1231.2018.pdf` | 98,273 | `d072b706000c1cd5a160c3ef96d78aeeec4fd7c0a002f0a2ab7b06bc2bcdbf92` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `raw/bf_f2_1231.2021.pdf` | 98,113 | `dc7c0b98f41e7339e166a005dc1951ebceed9da3bdb40682eefc61bab7ac20a3` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `raw/bf_f2_1231.2022.pdf` | 70,167 | `8f1639c6ac5318c042f76a5153c6192914e8e5e0bd721fbec8b80af60cb26764` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `raw/bf_f2_1231.2023.pdf` | 94,349 | `6abdc27e7bb679e6ccd6566dd4b2f43f3ded64677dad376446e6989d0f66c0bd` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `raw/bf_f2_1231.2024.pdf` | 94,640 | `1c95f3e8e122da5c1ead4d4208927e7ec9be2e0a107e74edbb584096aba3b099` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `raw/bf_f2_1231.2025.pdf` | 94,775 | `b2f94605597bb6bc54cc8b5bdd28ac0fa42979f6c530f1a82a5922a2a6c02514` | Table F-2, bankruptcy cases commenced by chapter, calendar year; Chapter 12 covers family farmers and fishermen. |
| `derived/nass_census_land_tenure_national.tsv` | 155,838 | `87150ea27cfff458dca71ee6a7fbd70862d8f66bfd6850ca1b2c650d90d22ef7` | National Census of Agriculture and TOTAL survey rows on owned and rented land and on farms by size class. Rows are unchanged; suppressed values stay as (D). |
| `raw/manifest.json` | 3,293 | `6b6a90e592bf65846af55bc3c1c7eac70d17e7b3e795a0854c0d1ddf0f6a2675` | Retrieval record: URL, size, SHA-256 and time for every file. |

## Known limits

- Table F-2 is stored for 2016-2018 and 2021-2025. The 2019 and 2020 editions could not be retrieved (HTTP 503) and are missing, not zero.
- Chapter 12 filings undercount farm distress: farmers also file under other chapters or leave without filing.
- ERS values for 2026 are forecasts. The file contains non-ASCII padding in the unit column.
- The Quick Stats bulk file (585,410,190 bytes) is not stored; the manifest records its SHA-256. USDA replaces the dated file regularly, so the link may stop working.
- Census rows for 2014 and 2024 come from the TOTAL landlord survey, not the five-yearly census, and some of its categories changed between the two rounds.

## Licence and attribution

US Government work, public domain (17 U.S.C. 105): <https://www.law.cornell.edu/uscode/text/17/105>.

> USDA and US Courts data are US Government works. Cite the agencies as sources.
