# US manufactured housing finance: HMDA source proposal

**Review date:** 2026-12-02  
**Status:** proposed external sources; no downloaded bytes or verified consumer contracts.  
**Intended consumer:** [Medium-Blog](https://github.com/DiogoRibeiro7/Medium-Blog), manufactured housing credit pricing study.  
**Research protocol:** [private editorial PR 334](https://github.com/DiogoRibeiro7/research-articles-medium/pull/334) (merged; access restricted).

## Registry decision and reuse audit

The study requires national annual public mortgage applications and originations (2018–2025), loan and borrower characteristics, geographic codes and time-varying lender ownership. This is a concrete downstream reuse trigger under CONTRIBUTING.md.

The current registry tree, canonical catalog and external catalog were inspected for HMDA, CFPB, manufactured housing and mortgage-related records. No equivalent HMDA or lender ownership source was identified; existing ECB Portugal and Freddie Mac benchmark rate records do not supply US loan-level observations. The shared platform guide documents GDP and ONS analytical adapters; no HMDA archive has been verified. Search the deployed R2 or verified local catalogue before acquisition. Hosted access was unavailable for this review.

Propose metadata-only external references initially. National loan-level releases are too large to assume Git storage is appropriate and contain privacy-modified borrower characteristics. Keep source bytes in approved local storage; avoid public redistribution of borrower-level records, reidentification or joining records to identify households. Any canonical promotion, private archival or hosted curation requires separate review and explicit storage decisions. No third-party data, placeholder checksums, generated catalogue modifications or claims of successful acquisition are included in this proposal.

## Source inventory

| Proposed external ID | Authoritative source | Material and intended use |
| --- | --- | --- |
| us-hmda-national-loan-level | [FFIEC/CFPB Data Publication](https://ffiec.cfpb.gov/data-publication) | National LAR and transmittal sheets; applications, originations, pricing, income, geography, collateral and land interest |
| us-hmda-lender-file-avery | [Philadelphia Fed HMDA Lender File](https://www.philadelphiafed.org/surveys-and-data/consumer-finance-data/home-mortgage-disclosure-act-lender-file) | 2018–2025 XLSX, version dated 2026-07-15; filer identifiers, lender characteristics and parent linkages |
| us-cfpb-manufactured-housing-finance-2021 | [CFPB research report, 2021-05-27](https://www.consumerfinance.gov/data-research/research-reports/manufactured-housing-finance-new-insights-hmda/) | Published 2019 benchmarks for pricing, denial rates, financing types and concentration; reference evidence rather than a loan-level dataset |

The CFPB's [legal notices](https://www.consumerfinance.gov/privacy/website-privacy-policy/) state that Bureau-created information is in the public domain while third-party material may have separate rights. HMDA is a public statutory disclosure with privacy modifications; do not extend the general notice to unrelated material or assume that public availability alone satisfies the registry's redistribution policy. The [Philadelphia Fed privacy notice](https://www.philadelphiafed.org/about-us/privacy-notice) identifies possible third-party copyright and restrictions on website usage. Review workbook-specific terms, use attributed aggregate results, and do not mirror the workbook before resolving its redistribution status.

## Annual HMDA release selection

Prefer corrected, fixed national releases for the longitudinal analysis; separately identify the original 2019 snapshot if necessary to replicate the CFPB benchmark. The following candidate freeze dates come from the [official dataset filtering FAQ](https://ffiec.beta.cfpb.gov/documentation/tools/data-browser/data-browser-faq) and annual publication pages. These are publisher-stated release identities, not verified file hashes.

| Activity year | Preferred release | Advertised freeze date | Publication page |
| --- | --- | --- | --- |
| 2018 | Three-year | 2021-12-31 | [2018](https://ffiec.cfpb.gov/data-publication/three-year-national-loan-level-dataset/2018) |
| 2019 | Three-year | 2022-12-31 | [2019](https://ffiec.cfpb.gov/data-publication/three-year-national-loan-level-dataset/2019) |
| 2020 | Three-year | 2023-12-31 | [2020](https://ffiec.cfpb.gov/data-publication/three-year-national-loan-level-dataset/2020) |
| 2021 | Three-year | 2024-12-31 | [2021](https://ffiec.cfpb.gov/data-publication/three-year-national-loan-level-dataset/2021) |
| 2022 | Three-year | 2025-12-31 | [2022](https://ffiec.cfpb.gov/data-publication/three-year-national-loan-level-dataset/2022) |
| 2023 | One-year | 2025-05-19 | [2023](https://ffiec.cfpb.gov/data-publication/one-year-national-loan-level-dataset/2023) |
| 2024 | One-year | 2026-06-02 | [2024](https://ffiec.cfpb.gov/data-publication/one-year-national-loan-level-dataset/2024) |
| 2025 | Snapshot | 2026-06-02 | [2025](https://ffiec.cfpb.gov/data-publication/snapshot-national-loan-level-dataset/2025) |

The [FFIEC release announcement of June 23, 2026](https://www.ffiec.gov/news/press-releases/2026/an-06-23) confirms release of the 2025 snapshot and revised 2024 and 2022 products, but describes the 2025 snapshot as of June 1 rather than June 2. Preserve that discrepancy, record the actual file metadata, and do not equate release date, retrieval date and freeze date. The Philadelphia Fed methodology also reports different version dates for several years; use its source table as comparison evidence, not as the authoritative LAR freeze-date record.

**Acquisition blocker:** The publication pages are JavaScript-driven; retrieved text for several national files says "File not found". This does not establish that the datasets have been removed. No direct bulk-file URL or response bytes have been verified. Discover actual download links through the normal publisher interface on an operator machine and record the LAR and TS URLs, release names, response metadata, size, retrieval timestamp and SHA-256. Do not construct guessed object-store paths.

### Smaller-scope fallback

The official [Data Browser](https://ffiec.cfpb.gov/data-browser/data/) supports 2018–2025 filtered CSV downloads. If national static archives are inaccessible or impractical, use its normal download interface, or the [documented CSV download endpoint](https://ffiec.cfpb.gov/documentation/api/data-browser/) if approved by the operator. Example of a documented parameter combination (not executed):

```text
https://ffiec.cfpb.gov/v2/data-browser-api/view/nationwide/csv?years=2019&construction_methods=2
```

Construction method 2 selects manufactured housing; preserve all action categories initially. A separate site-built comparison needs a separately documented selection; never substitute manufactured-only records for the national denominator. Validate the actual data vintage returned by the browser for each year, nationwide coverage (including treatment of territories and missing geography), header, row counts, selection filters, and content hash. Do not combine overlapping geographic extracts or silently omit unknown-geography records. Use bounded sequential downloads, resume only verified compatible files, and avoid excessive requests. The browser's selected annual vintages may differ from the original snapshots, so treat them as separate dependencies.

## Schema and ownership requirements

Use the [public LAR field definitions](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields), annual file specifications and corresponding TS documentation. Confirm annual presence and codes for the following logical variable groups before designing a common schema:

- Identity and geography: activity_year, lei, state_code, county_code, census_tract, derived_msa-md.
- Population: action_taken, loan_purpose, occupancy_type, lien_status, construction_method, total_units, loan_type, open_end_line_of_credit, reverse_mortgage, business_or_commercial_purpose.
- Manufactured housing: manufactured_home_secured_property_type and manufactured_home_land_property_interest.
- Outcomes and covariates: rate_spread, interest_rate, loan_amount, loan_term, income, debt_to_income_ratio, combined_loan_to_value_ratio, tract income measures and reported demographic categories, subject to annual availability.

Preserve identifiers as strings, original categories and rounding; distinguish exemption, missing, not applicable and numeric zero. Income is reported in thousands of dollars, whereas loan amount is reported in dollars; verify year-specific transformations. Individual credit scores, realized defaults and lender funding costs are not available in the public LAR. Retain all records needed to distinguish originated loans, denials, other application outcomes and purchased loans.

The Philadelphia Fed's [methodology](https://www.philadelphiafed.org/surveys-and-data/consumer-finance-data/hmda-lender-methodology) and [field definitions](https://www.philadelphiafed.org/surveys-and-data/consumer-finance-data/hmda-lender-variable-definitions) document the annual lender and parent identifiers. Use YEAR + LEI as the candidate join key, validate uniqueness and require many-to-one joins with before/after counts. Its parent assignments are research estimates, especially incomplete for independent mortgage companies. Verify Clayton, Vanderbilt and 21st Mortgage affiliation independently with corporate or regulatory records for each activity year. Preserve unmatched or ambiguous lenders; do not group them all into a fictitious single parent. Compute concentration by filer and verified parent, with sensitivity to unresolved links.

The methodology flags possible duplicate filer identifiers in revised 2018/2019 releases, a 2021 test record and duplicate records in the 2023 one-year release. Review its documented examples against the actual selected vintages; record any exclusion/correction rule, affected counts and sensitivity. Do not globally deduplicate loans based on visible public attributes, which can coincide legitimately.

## Acquisition and handoff gates

1. Confirm registry and local/shared catalogue discovery, including the actual archived vintages and storage budget. Reuse an exact compatible input if available.
2. First acquire 2019 manufactured-home data and the 2018–2025 lender file for a pilot; acquire a matching site-built benchmark where justified. Confirm terms, headers, expected formats, coverage, file sizes and computed SHA-256. Store only approved inputs outside Git.
3. Produce a machine-readable source inventory with upstream URL, publisher, release type/year/date, retrieved timestamp, byte size, checksum, licence/reuse decision, schema reference, row count and local cache key. Keep errors and missing files explicit; never pass a failed HTTP or HTML response off as a dataset.
4. Expand the same verified acquisition path to all eight activity years. For large inputs, stream and partition local Parquet/DuckDB with deterministic lineage and per-partition checksums; do not upload raw national archives to Git or create a warehouse schema per article. The shared v1 archive currently limits artifacts to 64 MiB, so large reusable curation needs a reviewed partitioned adapter.
5. The public companion should implement typed acquisition/validation code, deterministic offline fixture tests, population filters, ownership joins, descriptive benchmarks and sensitivity analyses. Commit source receipts and aggregate evidence only, not borrower records.
6. After source-specific terms and actual assets are reviewed, register verified external source metadata and regenerate required registry catalogs, provenance, quality and distribution outputs. Use canonical consumer contracts only for approved canonical bytes with exact registry commit/path/hash. Keep external source pins distinct from canonical contracts.
7. Validate the acquisition and companion pipeline before any numerical claims are added to the manuscript. Missing years or lender mappings must remain visible.

This proposal intentionally does not trigger the canonical acquisition workflow: no exact consumer contract or approved storage plan exists yet. Review as a documentation-only PR; subsequent acquisition and registration changes require their normal full validation.
