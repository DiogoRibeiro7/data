# Registry quality and coverage

This report is generated deterministically from committed repository state.
It makes no live network requests.

## Canonical registry

- Canonical datasets: **39**
- Canonical files: **289**
- Files with verified SHA-256: **289**
- Canonical datasets with complete licence metadata: **39**

## External sources

- External source records: **104**
- Redistribution resolved / unresolved: **50 / 54**
- Sources pinned to an immutable Git commit: **16**

External source usage annotations:

- Referenced consumer repositories: **37**
- Source usage references: **98**

- `causal-uplift-marketing-campaign`
- `cpd-stress-test`
- `crop-protection-predictive-science`
- `displacement-risk-lab-dynamodb`
- `ds-projects-portfolio`
- `empirical-analysis-r`
- `medium-blog/airline-operations-optimization`
- `medium-blog/auction-entry-boem`
- `medium-blog/bid-rigging-screens`
- `medium-blog/curvature-prior`
- `medium-blog/estado-novo-legacy`
- `medium-blog/europe-industrial-regions`
- `medium-blog/europe-pay-ratchet`
- `medium-blog/growth-finite-world`
- `medium-blog/letter-loops`
- `medium-blog/llm-spending-centre`
- `medium-blog/long-horizon-stock-risk`
- `medium-blog/model-swap-tails`
- `medium-blog/oecd-health-austerity`
- `medium-blog/oecd-health-spending-outcomes`
- `medium-blog/pca-monitoring-pumps`
- `medium-blog/portugal-realtime-output-gap`
- `medium-blog/post-cutoff-forecasting`
- `medium-blog/ranking-extremes`
- `medium-blog/rent-or-buy-us`
- `medium-blog/social-contract-break-dates`
- `medium-blog/suffrage-public-health`
- `medium-blog/sugar-rush-evidence-audit`
- `medium-blog/uk-innovation-ownership`
- `medium-statistical-dynamics`
- `perishable-inventory-decision-lab`
- `porto-metro-demand-analysis`
- `portugal-housing-generations`
- `portugal-living-standards-reassessment`
- `productivity_taxation_inequality_project`
- `social-security-housing-investment`
- `wealth_rentier_dynamics`

## Canonical consumer adoption

- Active consumer repositories: **4**
- Active canonical relationships: **40**
- Deprecated relationships: **0**
- Pinned contracts: **40 / 40**
- Pinned contract coverage: **100%**
- Canonical datasets with >=1 active consumer: **36**
- Canonical datasets with zero active consumers: **3**
- Canonical dataset adoption coverage: **92%**
- Lifecycle migration coverage: **100%** (0 / 0)
- Migration required / planned / retained / migrated: **0 / 0 / 0 / 0**

Active consumers:

- `city-wage-cost-global`
- `data-platform-lab`
- `displacement-risk-lab-dynamodb`
- `medium-blog`

## Canonical expansion

- Baseline snapshot: **snapshot-2026.10.05**
- Baseline canonical datasets: **2**
- Current canonical datasets: **39**
- Added since baseline: **37**
- Added with active consumers: **34**
- Added with exemptions: **3**
- Uncovered canonical datasets: **0**

Datasets added since baseline:

- `bls-cpi-rent-us-metros`
- `boem-gulf-of-mexico-lease-sale-bids-2026-12-02`
- `census-acs-housing-costs-msa`
- `ec-ameco-autumn-2026-2026-11-27`
- `ecb-distributional-wealth-accounts-2026-12-01`
- `european-football-club-control-2026-27`
- `eurostat-debt-adjustment-incidence-2026-12-01`
- `eurostat-eu-convergence-education`
- `eurostat-europe-quality-of-life-2026-12-01`
- `eurostat-food-vat-incidence`
- `eurostat-government-capital-subsectors-2026-12-01`
- `eurostat-government-ppp-off-balance-2026-12-01`
- `eurostat-government-spending-gdp-2026-11-28`
- `eurostat-government-subsector-accounts-2026-12-01`
- `eurostat-income-consumption-wealth-2026-12-01`
- `eurostat-material-use`
- `eurostat-portugal-government-finance-2026-12-01`
- `eurostat-regional-employment-pt-2026-12-01`
- `eurostat-services-energy-time`
- `eurostat-services-relative-prices`
- `eurostat-urban-audit-cities-fuas-2026-12-01`
- `imhof-wallimann-bid-rigging-tenders-2026-12-02`
- `ine-portugal-centre-users-homes-2026-12-01`
- `ine-portugal-metro-ridership-2026-12-01`
- `ine-portugal-municipal-infrastructure-2026-12-01`
- `ine-portugal-municipal-population-2023`
- `ine-portugal-new-lease-rents`
- `oecd-household-distribution-sector-debt-2026-12-01`
- `oecd-share-prices-bond-yields-cpi`
- `ons-gross-median-weekly-pay`
- `portal-base-contracts-extract-2026-11-29`
- `shi-2026-ssb-adhd-study-estimates`
- `sports-franchise-relocation-1950-2025`
- `structural-break-ar1-benchmark-2026`
- `unhcr-refugee-population-2024`
- `world-bank-cwon-2024-gdp-resilience-2026-11-26`
- `world-bank-wdi-gdp-resilience-2026-11-26`

Adoption exemptions:

- `boem-gulf-of-mexico-lease-sale-bids-2026-12-02`: Acquired on 2026-12-01 from the files listed in https://raw.githubusercontent.com/DiogoRibeiro7/Medium-Blog/4985bab8b346df1c1a3e3859b52ae89d031bf3e1/data_sources/boem-gulf-of-mexico-lease-sale-bids.json. medium-blog/auction-entry-boem switches to these files in a following commit. Remove this exemption when consumers/ records that consumer commit, the merged registry commit and the SHA-256 of the files it reads.
- `imhof-wallimann-bid-rigging-tenders-2026-12-02`: Acquired on 2026-12-01 from the files listed in https://raw.githubusercontent.com/DiogoRibeiro7/Medium-Blog/4985bab8b346df1c1a3e3859b52ae89d031bf3e1/data_sources/imhof-wallimann-bid-rigging-tenders.json. medium-blog/bid-rigging-screens switches to these files in a following commit. Remove this exemption when consumers/ records that consumer commit, the merged registry commit and the SHA-256 of the files it reads.
- `ine-portugal-new-lease-rents`: Source promotion precedes the planned data-platform-lab INE adapter. The reviewed contract is pinned at cf1bd2f9de0ecdc95e6f1390c185f00b08df84db (https://github.com/DiogoRibeiro7/data-platform-lab/pull/106); it is not an implemented consumer. Remove this exemption when the platform registers its actual implementation commit, merged registry commit, canonical paths and all source hashes.

## Legacy quarantine

- Remaining packages: **2**
- Unresolved packages: **2**

## Provenance and licensing debt

- Total debt items: **57**
- External actionable / terminal: **22 / 28**
- Legacy actionable / terminal: **0 / 2**
- Oldest review date: **2026-10-05**
- Oldest deterministic debt age (days): **57**

Debt by blocker category:

- `authoritative-source-identity`: **2**
- `dataset-vs-repository-licence-scope`: **4**
- `exact-snapshot-identity`: **5**
- `historical-export-route`: **1**
- `redistribution-rights`: **40**

## Generated catalog freshness

- Canonical catalog current: **true**
- External catalog current: **true**
- Consumer catalog/graph current: **true**

## Snapshot coverage

- Snapshot/release count available from committed repository state: **false**
- Note: Published snapshot tags/releases are not counted because their presence depends on Git fetch depth and remote state rather than committed files.

## Interpretation

An unresolved redistribution state is not treated as an invalid record. It means the registry intentionally lacks sufficient evidence to claim redistribution permission.
Canonical consumer adoption is measured only from formal `consumers/` records. External-source consumer annotations remain separate source-usage hints and are not counted as canonical consumer contracts.
