# Eurostat greenhouse gas emissions by source sector (env_air_gge)

Eurostat's table env_air_gge republishes the greenhouse gas inventories that EU member states and EEA countries submit to the UNFCCC, by gas and inventory (CRF) category. The record covers CO2 from category 1.A.1.a, public electricity and heat production, for every reporting country, 1990-2024.

- Source: [Eurostat, env_air_gge](https://ec.europa.eu/eurostat/databrowser/view/env_air_gge/default/table), API request in `metadata.yaml`.
- Snapshot of 8 December 2026: `datasets/eurostat-power-sector-co2-crf1a1a-2026-12-08`.

## Rights

Eurostat free re-use policy, attribution required.

## Data notes

- Category 1.A.1.a includes public heat plants, so countries with large district heating report more in it than countries without.
- The United Kingdom is not in the current release. Its 1.A.1.a series is in `external/desnz-final-uk-greenhouse-gas-emissions`, from the same inventory year (submission of 2026).

## Consumer contracts

- `Medium-Blog/carbon-pricing-power-emissions`: CO2 from public electricity and heat production in EU and EEA countries, 1990-2024, as the donor pool of a synthetic control for the UK Carbon Price Support.
