# US interstate migration: economic controls and tax-source review

## Historical acquisition receipt

PR [#409](https://github.com/DiogoRibeiro7/data/pull/409) was merged after all three workflows passed. Acquisition [run 48374408904](https://github.com/DiogoRibeiro7/data/actions/runs/48374408904), artifact 16318971536, contains 26 source files and one manifest. The downloaded archive SHA-256 and every source SHA-256 were independently verified against the recorded receipt.

- ZIP SHA-256: `68760cd6c4147efe106fa79d3a3fdf3c2118ce627c385100ad4517724cdd4c0a`.
- Manifest SHA-256: `f0d7542db9468273f002200e1fafd14e69aebfd2cc8060a24fc0e13bca2336c9`.
- 1 historical Census CSV, 16 bilateral IRS files and 9 gross migration files (408 rows each).
- These are verified acquisition candidates, not canonical pins. Retain the artifact before expiration and promote reviewed source bytes through the canonical registry.

## Public federal controls

Require 2014–2024 inclusive for lagged 2015–2025 models. Preserve additional years in the source files, including 2025 when available; do not force unavailable values into a balanced panel.

| Provider | Measures | Source |
| --- | --- | --- |
| BEA | Regional price parities (all items and housing rents); inspect real-income tables included in archive | https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area |
| BLS LAUS | Annual unadjusted employment and unemployment rates | https://www.bls.gov/lau/tables.htm |
| FHFA | Quarterly all-transactions state house price index | https://www.fhfa.gov/data/house-price-index |

The acquisition captures the original federal source responses with SHA-256 receipts, validates complete state/year or state/quarter coverage for core measures, and reports all source failures. Do not equate an HPI index with the absolute price level of housing. RPP rents measure spatial relative price levels, while HPI measures within-location price change. LAUS employment measures employed residents, not workplace payroll jobs.

The registry already holds [ACS housing costs, 2022 and 2023](https://github.com/DiogoRibeiro7/data/tree/main/datasets/census-acs-housing-costs-msa); inspect actual state coverage and reuse compatible data. The Census API requires a key as of May 2026 ([Census API guidance](https://www.census.gov/data/developers/guidance/api-user-guide.API_Key.html)); prefer public bulk tables for missing years or use a separately configured secret-backed workflow without logging the key. The 2020 ACS standard one-year release is unavailable.

The initial workflow validated all 561 BEA state/year RPP observations and all 2,244 FHFA state/quarter observations, but BLS bulk-file access returned HTTP 403. The replacement uses the [public BLS API v1](https://www.bls.gov/developers/api_signature.htm) with ten bounded requests (at most 25 series and ten years per request). It requires all 1,122 published M13 observations. If that distribution channel is inaccessible or incomplete, discard the entire partial API capture and retrieve the [published annual LAUS series through FRED](https://fred.stlouisfed.org/series/LAUST010000000000003A), not averages of monthly rates. Record the distributor and API failure in the manifest; do not combine vintages or infer missing observations.

## Tax sources: distinguish concepts and rights

1. **Statutory rates and brackets:** Tax Foundation provides a historical 2015–2025 workbook linked from https://taxfoundation.org/data/all/state/state-income-tax-rates/. Direct workbook: https://taxfoundation.org/wp-content/uploads/2025/02/State-Individual-Income-Tax-Rates-and-Brackets-2015-2025_fv.xlsx. Its [copyright notice](https://taxfoundation.org/copyright-notice/) states that its own materials generally use CC BY-NC 4.0. Commercial reuse needs appropriate rights; do not mirror the workbook in a public CI artifact or repository without review. Prefer official state statutes or a permissively licensed independent dataset for a commercial-publication workflow.
2. **Effective tax incidence:** ITEP's [Who Pays? seventh edition](https://itep.org/whopays-7th-edition/) and [methodology](https://itep.org/who-pays-7th-edition-methodology-and-discussion/) cover state and local taxes across seven income groups, using January 2024 law at 2023 income levels and excluding seniors. The original summary table is available at https://itep.org/wp-content/uploads/APPENDIX-A-Who-Pays-7th-Edition.pdf. Redistribution permissions are not established; keep it source-linked pending review. Do not create annual incidence observations by repeating the cross-section, and do not equate state-relative income percentiles with nationwide IRS AGI bins.
3. **Additional candidate:** public Census state and local government finance statistics may support aggregate tax-revenue controls, but collections divided by personal income are not household tax incidence. Keep this distinction in the manuscript and all models.

No third-party tax-source bytes are acquired or uploaded by this PR. No hosted database changes, canonical promotions, or regression results are asserted. The archive members and actual real-income coverage must be verified before analysis; income, statutory rates and additional ACS controls remain explicit acquisition gaps if the reviewed federal inputs cannot supply them.
