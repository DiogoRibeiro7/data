# EIA state electricity historical tables (U.S. EIA)

The U.S. Energy Information Administration publishes state-level historical tables built from its plant surveys (EIA-767, EIA-906, EIA-920 and EIA-923) and from Form EIA-861. Four of them are recorded here: estimated power-sector emissions of CO2, SO2 and NOx by state, producer type and energy source (1990-2024), net generation by the same dimensions (1990-2025), and retail sales of electricity by state and sector (1990-2009 and 2010-2025).

- Source: [eia.gov/electricity/data/state](https://www.eia.gov/electricity/data/state/), files `emission_annual.xlsx`, `annual_generation_state.xlsx`, `xls/861/HS861 1990-2009.xlsx` and `xls/861/HS861 2010-.xlsx`.
- Snapshot of 8 December 2026: `datasets/eia-state-electricity-data-2026-12-08`.

## Rights

U.S. federal government work, public domain.

## Data notes

- Emissions are EIA estimates from fuel consumption, not stack measurements. The power-sector total of a state is producer type `Total Electric Power Industry` with energy source `All Sources`.
- The generation workbook has a title row above the header.
- The HS861 workbooks take three header rows (sector, measure, unit). Sheet `Total Electric Industry` covers all providers.
- EIA replaces each file in place when a new year is published, which is why the bytes are kept as a dated snapshot.

## Consumer contracts

- `Medium-Blog/carbon-pricing-power-emissions`: power-sector CO2 by state for the RGGI states and the donor states, the generation mix and retail sales, 1990-2024.
