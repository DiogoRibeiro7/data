# Ember yearly electricity data (global release)

Ember, an energy think tank, compiles yearly electricity generation, capacity, demand, net imports and power-sector emissions by country and source from Eurostat, national statistics, EIA, the Energy Institute and the UN.

- Source: [ember-energy.org/data/yearly-electricity-data](https://ember-energy.org/data/yearly-electricity-data/), file `release_generation_yearly_global.csv`.
- Snapshot of 8 December 2026: `datasets/ember-yearly-electricity-data-2026-12-08`.

## Rights

CC BY 4.0. Cite Ember.

## Data notes

- Long format: one row per area, year and electricity source.
- Emissions are generation times lifecycle emission factors, so they move only with the generation mix. They are not inventory emissions and should not be mixed with them in one series.
- Ember refreshes the file in place about twice a month. Use the dated snapshot.

## Consumer contracts

- `Medium-Blog/carbon-pricing-power-emissions`: generation mix, demand and net imports of the UK and EU countries, 1990-2025, as predictors of a synthetic control and as a check on the UK's imports.
