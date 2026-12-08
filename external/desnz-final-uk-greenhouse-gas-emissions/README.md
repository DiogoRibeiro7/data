# Final UK greenhouse gas emissions statistics, 1990 to 2024 (DESNZ)

The UK's territorial greenhouse gas emissions from the national inventory (the Greenhouse Gas Inventory of the NAEI), published by the Department for Energy Security and Net Zero as accredited official statistics. The dataset of emissions by source breaks every year from 1990 down by gas, inventory (CRT) category, source, fuel and activity.

- Source: [gov.uk, Final UK greenhouse gas emissions statistics: 1990 to 2024](https://www.gov.uk/government/statistics/final-uk-greenhouse-gas-emissions-statistics-1990-to-2024), file `final-greenhouse-gas-emissions-2024-by-source-datasets.xlsx`.
- Snapshot: `datasets/desnz-final-uk-ghg-emissions-1990-2024-by-source`.

## Rights

Open Government Licence v3.0. Contains public sector information licensed under the Open Government Licence v3.0.

## Data notes

- `UK_by_source` covers the UK; rows with `Included in UK territorial total = No` are international aviation and shipping. `UNFCCC_by_source` adds the Crown Dependencies and some Overseas Territories.
- Power-sector CO2 in inventory terms is CRT category 1.A.1.a: `1A1ai` (public electricity generation) plus `1A1aiii` (public heat plants).
- The whole series is revised at every edition. Do not combine years from different editions.

## Consumer contracts

- `Medium-Blog/carbon-pricing-power-emissions`: UK CO2 from category 1.A.1.a, 1990-2024, as the treated unit of a synthetic control for the Carbon Price Support.
