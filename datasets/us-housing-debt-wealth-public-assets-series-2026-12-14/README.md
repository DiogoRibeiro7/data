# US: homeownership, mortgage debt and arrears, wealth shares and public fixed assets, long series retrieved 14 December 2026

Long national series kept byte for byte: homeownership rate, household mortgage debt, annual GDP, mortgage delinquency, current-cost net stocks of government and private fixed assets and federal debt held by the public (FRED CSV files of US Government series), and the Federal Reserve Distributional Financial Accounts (shares and levels by wealth, income, age and other groups). Quarterly GDP is already in us-federal-fiscal-macro-baseline-2026-12-12. Published totals and shares only.

## Upstream identity

- Publisher: US Census Bureau; Board of Governors of the Federal Reserve System; Bureau of Economic Analysis; Office of Management and Budget (distributed by FRED, Federal Reserve Bank of St. Louis)
- Retrieved: **2026-12-14** with `python scripts/acquire_time_series_aggregates.py us --output <folder>`

## Files

| File | Bytes | SHA-256 | Content |
| --- | ---: | --- | --- |
| `raw/RHORUSQ156N.csv` | 3,981 | `45716f45b19ed7b190b8355d3eb045f80e4f3e542b809c2fad13086e54b4d1bb` | FRED series RHORUSQ156N. URL: https://fred.stlouisfed.org/graph/fredgraph.csv?id=RHORUSQ156N |
| `raw/HHMSDODNS.csv` | 5,951 | `4c0b1404c179a735cabad719bdf55ddd4f666bcd83ec5aeebb2ea25fb8f96d7e` | FRED series HHMSDODNS. URL: https://fred.stlouisfed.org/graph/fredgraph.csv?id=HHMSDODNS |
| `raw/GDPA.csv` | 1,938 | `bfab3d233f383e8fa2e52eff0e3cc4e699c288326427ce851ad20abc99977a60` | FRED series GDPA. URL: https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPA |
| `raw/DRSFRMACBS.csv` | 2,329 | `603bb0d27e9022b002318d85d3385747c49d0679b58594ad735e95363b97d286` | FRED series DRSFRMACBS. URL: https://fred.stlouisfed.org/graph/fredgraph.csv?id=DRSFRMACBS |
| `raw/K1GTOTL1ES000.csv` | 1,885 | `1bb68ad4b48ddf6f94ea86631b4d5ed3c4643feccca1948ace17ff551515559a` | FRED series K1GTOTL1ES000. URL: https://fred.stlouisfed.org/graph/fredgraph.csv?id=K1GTOTL1ES000 |
| `raw/K1PTOTL1ES000.csv` | 1,938 | `b0a24a4e8e5b21baddf14e2b5c3f13a6719d946ce175556953a7b60496d4beb8` | FRED series K1PTOTL1ES000. URL: https://fred.stlouisfed.org/graph/fredgraph.csv?id=K1PTOTL1ES000 |
| `raw/FYPUGDA188S.csv` | 1,771 | `f3d31af4b6282c4e4ed03978e299acfe6a7ce9a886443132bce8e84aa6576bbc` | FRED series FYPUGDA188S. URL: https://fred.stlouisfed.org/graph/fredgraph.csv?id=FYPUGDA188S |
| `raw/dfa.zip` | 895,897 | `1ad0370f9e4a49216892f8271f9011e4a821479c1e7d5ab484fa4c1d1ab1ce42` | URL: https://www.federalreserve.gov/releases/z1/dataviz/download/zips/dfa.zip |
| `raw/manifest.json` | 2,348 | `7a0ab82e5b74fc930c8d86c0d92307d4e37c02ebde34ccd8231498790e3d94dd` | Retrieval record. |

## Scope

Every file is a national total or a group share. No record describes a person, household or property.

## Known limits

- FRED serves the latest vintage. Series are revised, so later downloads can differ; the manifest records what was read.
- The delinquency rate covers loans held by commercial banks only.
- The Distributional Financial Accounts allocate national totals to groups with a model. Groups are not followed over time.
- Government fixed assets cover federal, state and local government. The stock changes with investment, depreciation, revaluation and sales, which the series does not separate.
- Federal debt held by the public is for fiscal years and excludes state and local debt.

## Licence and attribution

US Government work, public domain (17 U.S.C. 105): <https://www.law.cornell.edu/uscode/text/17/105>.

> US Census Bureau, Federal Reserve Board, BEA and OMB series via FRED (Federal Reserve Bank of St. Louis); Federal Reserve Board, Distributional Financial Accounts, release of 9 December 2026. Retrieved 14 December 2026.
