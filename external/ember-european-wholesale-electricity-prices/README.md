# Ember European wholesale electricity price data

Day-ahead wholesale electricity prices for European countries, from the ENTSO-E transparency platform (with EMR for the UK and SEMOpx for Ireland), cleaned by Ember and averaged by day and by month with hourly load as weights.

- Source: [ember-energy.org/data/european-wholesale-electricity-price-data](https://ember-energy.org/data/european-wholesale-electricity-price-data), files `european_wholesale_electricity_price_data_daily.csv` and `european_wholesale_electricity_price_data_monthly.csv`.
- Snapshot of 8 December 2026: `datasets/ember-european-wholesale-prices-2026-12-08`.

## Rights

CC BY 4.0. Cite Ember.

## Data notes

- One price per country. Countries with several bidding zones (Italy, the Nordic countries) are averaged by Ember.
- Missing hours are interpolated from nearby values before averaging.
- Ember replaces the files in place every month. Use the dated snapshot.

## Consumer contracts

- `Medium-Blog/iberian-exception-prices`: monthly day-ahead prices of Spain and the donor countries for a synthetic control of the Iberian gas price cap of 2022-2023.
