# Energy-Charts electricity load, generation, day-ahead prices and forecasts

[Energy-Charts](https://www.energy-charts.info), run by Fraunhofer ISE, publishes European
electricity data through a token-free API at https://api.energy-charts.info.

Series used:

- **Load**: `GET /public_power?country=<cc>&start=<date>&end=<date>`, the series named
  `Load`, in MW, at the resolution the response declares (15 minutes or hourly).
- **Day-ahead load forecast**: `GET /public_power_forecast?country=<cc>&production_type=load&forecast_type=day-ahead`,
  the transmission system operators' day-ahead forecast of load.
- **Generation by type** (Germany): `GET /public_power?country=de`, the series `Wind onshore`, `Wind offshore`,
  `Solar` and `Cross border electricity trading`.
- **Day-ahead generation forecasts** (Germany): `GET /public_power_forecast?country=de&production_type=<type>&forecast_type=day-ahead`
  for `wind_onshore`, `wind_offshore` and `solar`.
- **Day-ahead prices** (Germany): `GET /price?bzn=<zone>` for the bidding zones `DE-AT-LU` (to September 2018) and
  `DE-LU` (from October 2018).

## Rights

Unless a response's `license` field says otherwise, the data are licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with attribution to
energy-charts.info. Day-ahead prices follow different terms in some bidding zones: the German
responses name Bundesnetzagentur | SMARD.de as the source under CC BY 4.0, and only those are
used here.

## Use

Consumers download the series on every run and keep only derived extracts locally, with a
manifest of requests and SHA-256 checksums. The bytes are not mirrored here: recent values
can be revised upstream, so the authoritative copy stays with the publisher.

Consumers:

- `Medium-Blog/model-swap-tails`: nine EU countries, 2023-10 to 2025-12, load and operator
  day-ahead forecasts.
- `Medium-Blog/post-cutoff-forecasting`: Portuguese load from 2022.
- `Medium-Blog/merit-order-effect`: German prices, generation and operator forecasts, 2015 to 2025, pinned by size
  and SHA-256 in `data_sources/merit-order-effect.json`.
- `Medium-Blog/battery-predict-then-optimise`: German DE-LU prices and the four operator day-ahead forecasts,
  2019 to September 2025, the same files as merit-order-effect.
- `Medium-Blog/peak-demand-temperature`: the `Load` series of France, Spain, Italy and Germany, 2016 to 2025, one
  `/public_power` response a year pinned by size and SHA-256 in `data_sources/peak-demand-temperature.json` (the
  German responses for 2016 to 2024 are those of merit-order-effect).
