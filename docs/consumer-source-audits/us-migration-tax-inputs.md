# US interstate migration: taxation source acquisition

## Verified preceding inputs

PR [#414](https://github.com/DiogoRibeiro7/data/pull/414) merged after all three workflows passed. Acquisition [run 48417442847](https://github.com/DiogoRibeiro7/data/actions/runs/48417442847), artifact 16340432256, was independently downloaded and checked against its manifest.

- ZIP SHA-256: `b2e6fd874684f2e07807e6e74f3b8874c7775e9f8fa732d201c1ed8849b770c7`.
- Manifest SHA-256: `800f176dcee8e57b4c0100e91524c89ae6d37be924d554322afac5642db9a19f`.
- All 13 source checksums matched; BEA 561 state-years, FHFA 2,244 state-quarters and 1,122 LAUS annual observations.
- LAUS was obtained entirely from published annual BLS series via FRED, after the official API response lacked 250 required annual observations. No partial channels were combined.
- The two preceding Census/IRS artifacts were also rechecked: 3 and 26 source files respectively, all matching their manifests. All three acquisitions remain candidates pending registry promotion.

## Tax sources and boundaries

| Measure | Source and intended use |
| --- | --- |
| State tax collections | [US Census STC historical database](https://www.census.gov/programs-surveys/stc/data/datasets.html), fiscal year, nominal amounts. Capture the federal workbook and inspect the historical sheet inventory. Confirm item codes, units and geographical coverage during curation. |
| Recent statutory tax schedules | [TaxMath version 9](https://taxmath.org/data/v9/), published 2026-11-26, explicitly CC BY 4.0 including commercial use. Pin the publisher's manifest and three CSVs; verify exact byte hashes and row counts. Use as a secondary comparison for 2022–2025 only, after validating original citations. |
| Historical statutory rates | [ITEP historical state tax rate data](https://itep.org/historical-state-tax-rate-data/), release 2026.2, June 2026. Covers top personal/corporate income tax and general sales tax rates. Use original state-law citations for changes and verify timing. The optional public acquisition inspects workbook identity, records the hash and sheet names, and discards all original bytes. |
| Household tax incidence | [ITEP Who Pays? seventh edition](https://itep.org/whopays-7th-edition/). Retain as a separate source-linked cross-section; do not infer historical incidence from the statutory-rate panel. |

The TaxMath publisher explicitly licenses its compilation under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and distinguishes official
from provisional figures. Its 2022–2023 coverage has incomplete original
bracket citations, so the file is a candidate for corroboration rather than
a replacement for primary sources. Citation: TaxMath, TaxMath tax tables,
version 9 (2026-11-26), https://taxmath.org/data/v9/. Rates are decimal
fractions, brackets are for single filers, and federal/Canadian rows are
outside the state panel.

The Census workbook measures state-government collections, not combined
state-local collections or household incidence. A revenue-to-personal-income
ratio measures aggregate collections relative to economic resources, not the
tax rate paid by a household. Add combined state-local finance data separately
if needed.

ITEP's historical rates are end-of-year statutory rates on broadly defined
earned income; the source does not establish a redistribution licence.
The inspection records workbook identity only, not validated observations,
and explicitly reports unavailability. Do not copy ITEP workbook bytes or
Who Pays? tables into a public artifact or repository. A permitted private
source archive or other approved source-linked route is needed before
pinning those inputs; no hosted writes are performed here. Do not impute
2014–2021 from the newer CC BY source or substitute tax collections for
statutory rates.

## Promotion and research gate

The required public acquisitions are verified by publisher identity, exact
checksums and file/row contracts. No canonical promotion or numerical
migration result is asserted. Next, preserve the successful Census/IRS,
BEA, FHFA, LAUS and tax candidates using reviewed registry contracts, then
curate an offline state/year panel. Confirm the full historical statutory-rate
coverage and the available ACS controls before any tax-effect estimation.
