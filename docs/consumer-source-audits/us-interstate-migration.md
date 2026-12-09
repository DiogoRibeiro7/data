# US interstate migration and tax incidence: source intake

Study: Does taxation predict interstate migration after accounting for housing,
earnings, employment, age and the pandemic? New standalone Medium programme,
planned for medium-research-lab; manuscript to remain in research-articles-medium.
No empirical findings are asserted here.

## Scope and estimands

- Reconstruct the motivating map for 1 April 2020–1 July 2025 using Vintage 2025,
  50 states and DC. Decompose population change into births minus deaths, net
  domestic and international migration, and residual. Use the estimates base as
  denominator; do not annualize the April–June 2020 stub as a full year.
- For migration models target annual domestic migration rates and bilateral
  origin-destination counts, not total population change. Study 2015–2025 where
  compatible source coverage permits; separate pre-pandemic and later regimes.
- Distinguish filer counts, exemptions/person proxies, AGI totals in thousands
  of nominal USD (verify documentation), and income-band migration rates.
  An AGI total divided by returns is not an income distribution.
- Compare total state/local effective tax incidence by income group, separately
  from marginal statutory personal income tax. The ITEP 2024 cross-section
  describes state-relative non-senior groups; do not extrapolate it into a panel
  or join it mechanically to IRS absolute income bins.
- Model associations first, using lagged housing prices/rents, purchasing power,
  labor-market conditions and demographics. Bilateral PPML with origin/year and
  destination effects and distance where identified; test actual policy changes
  with event studies only after evaluating anticipation, pre-trends, comparison
  groups and concurrent shocks. Do not equate conditional association with causation.

## Initial candidate acquisition

| Provider | Release | Source |
|---|---|---|
| Census Population Estimates | Vintage 2025, April 2020–July 2025 | https://www.census.gov/data/datasets/time-series/demo/popest/2020s-state-total.html |
| IRS Statistics of Income | 2023–2024 filing-year bilateral flows | https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024 |

The registry catalogue search did not identify compatible population estimates
or IRS bilateral snapshots. The ACS housing-costs MSA dataset already exists;
inspect its geography coverage and reuse if compatible. The deployed R2
analytical catalogue could not be inspected in this session; search it before
promoting or curating duplicate inputs.

The acquisition script records source URLs, raw byte hashes, row counts, UTC
retrieval times, and validation status. The workflow uploads candidates for
review, not canonical promotion. Census CSV layout:
https://www2.census.gov/programs-surveys/popest/technical-documentation/file-layouts/2020-2025/NST-EST2025-ALLDATA.pdf

## Remaining source gaps (not acquired)

| Source | Use | Coverage / caveat |
|---|---|---|
| IRS SOI historical migration | Prior bilateral flow periods and separate state AGI/age strata | https://www.irs.gov/statistics/soi-tax-stats-migration-data ; matching methodology changes in 2022–23; suppressed flows are not zero |
| Census ACS state-to-state flows | Independent survey validation | https://www.census.gov/data/tables/time-series/demo/geographic-mobility/state-to-state-migration.html ; 2020 standard one-year disruption, sampling uncertainty |
| ITEP Who Pays? 7th edition | State/local tax incidence across seven income groups | https://itep.org/whopays-7th-edition/ ; 2024 law, 2023 incomes, non-senior population; review redistribution terms before archiving |
| Historical statutory tax rates | Annual personal income tax exposure | https://taxfoundation.org/data/all/state/state-income-tax-rates/ ; verify annual tax-law dates, licences and income thresholds |
| BEA regional price parities and income | Housing rent relative price and real income | https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area ; distinguish vintages |
| BLS LAUS and CES | Employment opportunities and unemployment | https://www.bls.gov/lau/ ; https://www.bls.gov/sae/ |
| ACS housing, demographics and poverty | Rent, home values, age, remote work and poverty | https://www.census.gov/programs-surveys/acs/data.html ; preserve denominators and survey breaks |

Obtain only verified missing inputs. Record source terms, immutable receipts,
and actual canonical or curated pins before the lab consumes data. No provider
credentials or third-party restricted data belong in the repository.

## Research literature and motivating example

- Visual Capitalist, 3 March 2026:
  https://www.visualcapitalist.com/mapped-americas-fastest-growing-and-fastest-shrinking-states-2020-2025/
- Young et al. (2016): https://doi.org/10.1177/0003122416639625
- Kleven et al. (2020): https://doi.org/10.1257/jep.34.2.119
- Cassidy et al. (2024): https://doi.org/10.1257/pol.20210388
- Young and Lurie (2025): https://doi.org/10.1086/737165

Treat the tax-flight claim as a testable hypothesis, not a predetermined
conclusion. Income heterogeneity and location-specific human capital matter.
