# Business Dynamics Statistics (BDS), firm age tables

The BDS are annual tabulations of the Census Bureau's Longitudinal Business Database: firms and establishments, their births and deaths, and job creation and destruction, by firm age, size, sector and geography, from 1978.

- Source: [Business Dynamics Statistics](https://www.census.gov/programs-surveys/bds.html), [data tables](https://www.census.gov/data/tables/time-series/adrm/bds-firm-establishment-characteristics.html) and [codebook](https://www.census.gov/content/dam/Census/programs-surveys/business-dynamics-statistics/bds-codebook.pdf). Files under `https://www2.census.gov/programs-surveys/bds/tables/time-series/2023/`.
- Snapshot: `datasets/census-bds-2023-firm-age-2026-12-17`, the firm age tables for the nation, by sector and by state, 1978 to 2023.

## Rights

Public domain, as a work of the US federal government. Cite as: US Census Bureau, Business Dynamics Statistics, 2023 release.

## Data notes

- Firm age is employment based. A firm born before 1977 is of unknown age and is classed as left censored. Firm age classes are 0, 1, 2, 3, 4, 5, 6 to 10, 11 to 15, 16 to 20, 21 to 25 and 26 and over, and the oldest classes fill up only as the database ages.
- A firm death is the exit of all establishments of the firm. A firm whose legal entity disappears through a merger or acquisition is not a death.
- Changes are measured from March of the prior year to March of the current year. In the state tables a firm with establishments in several states is counted once in each state, so state totals add up to more than the national total.
- The Census Bureau adds noise to the cells, and suppressed cells are marked in the files.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 8 of the survival series, frailty models, on exit hazards by firm age.
