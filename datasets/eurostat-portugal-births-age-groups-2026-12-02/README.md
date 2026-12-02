# Eurostat: live births and population by age group, Portugal, 1960-2025

Two Eurostat API responses kept byte for byte, so that the downstream output does not change when Eurostat revises a series. Eurostat free re-use policy. Cite as: Eurostat, datasets `demo_pjangroup` and `demo_gind`, Portugal, retrieved 2 December 2026.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/demo_pjangroup_pt.json` | 14316 | `91736b997663a543ba305ddb40f2ff34a7109c426ecb973aa0e219641353ebc3` |
| `raw/demo_gind_pt.json` | 4811 | `c8ad7422d26f9446b4721dff0de8a37d6347a02390b2c1830b0d065272e36796` |

- `demo_pjangroup_pt.json`: population on 1 January, persons, both sexes, Portugal, total and five-year age groups from 15-19 to 60-64, 1960-2025.
- `demo_gind_pt.json`: live births, Portugal, 1960 onward.

## Interpretation

- Every population series carries Eurostat's flag `b`, a break in the time series, in 2022. Portugal's total rises from about 10.4 million in 2021 to 11.4 million in 2025 across that break, so changes across 2022 mix measurement and population change. Compare levels before 2022 with levels before 2022.
- Live births are by year of birth. Following a birth cohort into an age group five or ten years wide is approximate, because deaths and migration change the cohort between birth and the population count.
- Age groups are on 1 January. A cohort aged 20-24 on 1 January 1995 was born, roughly, between 1970 and 1974.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `portugal-rave-decade` (contract `data_sources/eurostat-portugal-births-age-groups-2026-12-02.json`).
