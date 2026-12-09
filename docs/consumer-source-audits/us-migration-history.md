# US migration historical acquisition

The first acquisition passed in [run 48351279397](https://github.com/DiogoRibeiro7/data/actions/runs/48351279397), artifact 16306723841. The downloaded ZIP was inspected and all three source SHA-256 values matched its manifest.

| File | Rows | SHA-256 |
| --- | ---: | --- |
| NST-EST2025-ALLDATA.csv | 66 | 92188e29cb0a67dcf95afa7d6c47359409782f086478b70ea4128eb70e223ca9 |
| stateoutflow2324.csv | 2852 | 362b99905718aa09207d6e8b63dae4d063fde730a99ea79294ad4963cdc2119a |
| stateinflow2324.csv | 2852 | da98fc3bf695ab6da8215f0e60f6345b40163def055da0fa910a2a5aa5c54224 |

These are still acquisition candidates, not canonical dataset pins.

## Second acquisition

- One [Census Vintage 2020 evaluation-estimates CSV](https://www.census.gov/programs-surveys/popest/technical-documentation/research/evaluation-estimates/2020-evaluation-estimates/2010s-state-total.html) for 2015–2019. Preserve the 2020 census-base discontinuity; do not calculate change across incompatible vintages.
- Sixteen [IRS bilateral flow files](https://www.irs.gov/statistics/soi-tax-stats-migration-data) covering eight filing-year pairs from 2015–2016 through 2022–2023. Reuse the already captured 2023–2024 pair.
- Nine IRS gross migration files (2015–2016 through 2023–2024). These supply state-level income and age strata, not bilateral flows stratified by income.
- Census Vintage 2020 names its natural-increase fields `NATURALINC<year>`, unlike Vintage 2025 (`NATURALCHG<year>`). Validate the historical fields against births minus deaths and preserve the original headers in the raw snapshot.
- The script verifies source family, schema, geography and receipt hashes. It deliberately does not convert suppression markers into zeros, derive rates, or harmonize vintages.

## Interpretation constraints

The [2022–2023 IRS user guide](https://www.irs.gov/pub/irs-soi/2223inpublicmigdoc.pdf) documents a return-matching revision increasing the number of included returns by about 5% relative to the prior matching method. The method break must be separated from real behavioral change. IRS filing years are not Census July-to-July periods. Income is tied to tax returns, not necessarily the place where it was earned, and nonfilers are outside the matched-return universe.

Gross migration data exclude negative AGI and may combine sparse income bands. Use appropriate matched-return denominators rather than state population for filer-specific rates. Keep age strata, AGI strata and aggregate rows distinct. Compare within method regimes and use Census estimates as an independent population-level check.

## Next gate

Review the new artifact, verify its exact bytes and source licensing, then promote verified snapshots through the existing canonical registry process. Historical controls (housing, regional prices, jobs, tax incidence and statutory rates) are still required before estimating tax effects.
