# US Census Bureau, Business Dynamics Statistics (BDS), 2023 release: firms, employment and firm deaths by firm age, 1978 to 2023, national, by sector and by state (snapshot of 2026-12-17)

Source: US Census Bureau, from the Longitudinal Business Database, https://www.census.gov/programs-surveys/bds.html. Licence: [US public domain (work of the US federal government, 17 U.S.C. 105)](https://www.usa.gov/publicdomain/label/1.0/).

## Why the bytes are stored here

Consumers used to download these files from the live host, which can change or remove them. These are the exact files listed in the consumer contract, downloaded on 2026-12-17 in GitHub Actions, which recorded their sizes and SHA-256 in `metadata.yaml` because the contract could not pin them in advance. The live-host history stays in [`external/census-business-dynamics-statistics`](../../external/census-business-dynamics-statistics/).

## Files

3 files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.

## Consumers

`medium-research-lab/survival-analysis-for-data-scientists`, through the contract named in `metadata.yaml`. See `consumers/`.

## Data notes

- Columns: `year`, the firm age class `fage` (or `sector` and `fage`, or `st` and `fage`), then `firms`, `estabs`, `emp`, `denom`, establishment entry and exit, job creation and destruction and their rates, and `firmdeath_firms`, `firmdeath_estabs` and `firmdeath_emp`. Years 1978 to 2023. Sectors are the 19 two-digit NAICS sectors (31-33, 44-45 and 48-49 combined), states the 50 states and the District of Columbia by FIPS code.
- `firmdeath_firms` is `X` for firm age 0, and for ages 1 to 5 `firms` of age a in t plus `firmdeath_firms` of age a in t is close to `firms` of age a-1 in t-1. Deaths therefore appear to be classed by the age the firm would have had in t, and firm deaths divided by that sum serve as an annual exit hazard by age.
- `X` marks cells that are not applicable, and `D` cells withheld to avoid disclosure (2 cells in the sector table). Values carry the Census Bureau's noise infusion.
