# Structural-break benchmark: simulated AR(1) series with a known break

1,300 simulated time series of 301 observations, 100 in each of 13 scenarios, each with a known break (or none) at a known date. The point of the dataset is the ground truth: a forecasting method, a break test or a change-point detector can be scored against the process that generated the data, which no real series allows.

Synthetic, author-generated, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *Structural-break benchmark: simulated AR(1) series with a known break*, DiogoRibeiro7/data.

## Process

    y_t = mu_t + u_t,   u_t = phi_t u_{t-1} + sigma_t e_t,   e_t iid N(0, 1)

Before any break mu = 0, phi = 0.6 and sigma = 1. Each series starts after 200 discarded burn-in steps under the pre-break regime. At index `break_index` (the first observation of the new regime) one parameter changes:

| Scenario | Change | Break index |
| --- | --- | --- |
| `none` | none | none |
| `mean0.5_120`, `mean0.5_220`, `mean0.5_270` | level mu from 0 to 0.5 | 120, 220, 270 |
| `mean1_120`, `mean1_220`, `mean1_270` | level mu from 0 to 1 | 120, 220, 270 |
| `mean2_120`, `mean2_220`, `mean2_270` | level mu from 0 to 2 | 120, 220, 270 |
| `var_220`, `var_270` | sigma from 1 to 2 | 220, 270 |
| `phi_220` | phi from 0.6 to 0.9 | 220 |

Level shifts are in units of the pre-break innovation standard deviation; the unconditional standard deviation before the break is 1.25.

## Files

| File | Rows | Columns | SHA-256 |
| --- | ---: | ---: | --- |
| `raw/structural_break_benchmark_series.csv` | 1,300 | 303 | `2710d053a7a5ccfb84f50e62a8964ad3587b2ddbad66fe9512a990200bfc02a2` |
| `raw/structural_break_benchmark_scenarios.csv` | 13 | 14 | `43e9fbbc0a52ad2eb75c649b507fbcb4b3c81eacf848a7e165955cb8ccf0108e` |

**Series file.** `scenario`, `replication` (0-99), then `y_000` to `y_300`. Values are rounded to 8 decimals.

**Scenario file.** `scenario`, `label`, `break_kind` (`none`, `mean`, `variance`, `persistence`), `break_index`, `level_shift`, `sigma_after`, `phi_before`, `phi_after`, `innovations`, `n_obs`, `burn_in`, `replications`, `seed_entropy`, `seed_spawn_key`.

## Provenance and regeneration

The files were written on 1 December 2026 by `research-in-data-science/generate_data.py` in [DiogoRibeiro7/Medium-Blog](https://github.com/DiogoRibeiro7/Medium-Blog/tree/182f1458ef9ed2acddb5591ee1dd4c3af6d40f6e/research-in-data-science) at commit `182f1458ef9ed2acddb5591ee1dd4c3af6d40f6e`, with Python 3.13 and numpy 2.5.3. Scenario *i* (in the order of the table above, from 0) is drawn with `numpy.random.SeedSequence(entropy=20261201, spawn_key=(0, i))` and the PCG64 generator; innovations are drawn in one block filled row by row, so replication *r* here is replication *r* of the 2,000 used in the companion study. `python generate_data.py --check` in the companion regenerates both files and compares their SHA-256 with this record; its workflow runs that check.

## Interpretation

- **A simulation, not a measurement.** The series say nothing about any real economy or business. They are useful because the truth is known, and only as far as a single-break AR(1) resembles the series a method will meet.
- **What the benchmark can test.** Point and interval forecasts against the oracle forecast mu_{t+1} + phi_{t+1}(y_t - mu_t), which the scenario file is enough to compute; break tests (size from `none`, power and timing from the others); change-point location error.
- **What it cannot test.** Multiple breaks, seasonality, trends, gradual change, heavy tails (the companion study's robustness run with Student-t innovations is not part of this file) and multi-step horizons.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `research-in-data-science` (contract `data_sources/structural-break-ar1-benchmark-2026.json`).
