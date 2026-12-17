# US Current Population Survey, January 2024 to September 2026: linked labour force flows (aggregate counts)

Counts of persons moving between employment (E), unemployment (U) and not in the labour force (N) from one month to the next and over three months, for multi-state models of the labour market. Source: the Census Bureau's basic monthly CPS public-use files (<https://www.census.gov/data/datasets/time-series/demo/cps/cps-basic.html>), US public domain.

The 32 monthly files (3.8 GB) are pinned in
[`external/census-cps-basic-monthly/capture-2026-12-16`](../../external/census-cps-basic-monthly/capture-2026-12-16/inventory.json)
and are not stored here. [`scripts/aggregate_cps_labour_flows.py`](../../scripts/aggregate_cps_labour_flows.py)
builds the files, and [`build-cps-labour-flows.yml`](../../.github/workflows/build-cps-labour-flows.yml)
rebuilds them from the pinned files and fails unless every byte matches.

No row per person is stored. Each row of the public-use files describes one person, and the counts below are the sufficient statistics of discrete-time Markov and second-order multi-state models.

## Definitions

- Universe: adult civilians (`PRPERTYP` 2) aged 16 and over in interviewed households, with a labour force recode `PEMLR` of 1 to 7. E is `PEMLR` 1-2, U 3-4 and N 5-7.
- Link: the record with the same `HRHHID`, `HRHHID2` and `PULINENO` and the expected month in sample one month later (months in sample 1-3 and 5-7) or three months later (1 to 4 and 5 to 8). A link is consistent when sex matches and age moves by -1 to +2 years, or both ages are top-coded (80 or 85). Only consistent links are counted.
- Weights: `PWCMPWGT` (composite) in the origin month and, for one-month links, `PWLGWGT` (longitudinal) in the destination month, summed with four decimals.
- Bands: age 16-19, 20-24, 25-54, 55-64, 65-74, 75+ in the origin month. Unemployment duration (`PRUNEDUR`, weeks) 00-04, 05-14, 15-26, 27-52, 53+ for persons unemployed in the origin month.
- October 2025 was not collected because of the federal government shutdown, so links into or out of it are missing. Three-month links from August 2025 to November 2025 exist.

## Contents

- 3,970,781 records read, 2,508,652 eligible person-months (73,712 to 82,017 a month). No identifier occurred twice in a month.
- One-month links: 1,763,889 eligible, 1,602,943 found (90.9%), 1,594,923 consistent (99.5% of those found).
- Three-month links: 539,465 eligible, 459,323 found (85.1%), 452,334 consistent (98.5%).
- 387,087 persons linked consistently through a complete four-month block.

## Files

- `derived/monthly_flows.csv`: month, mis, sex, age_band, from_state, u_duration, to_state, persons, weight_composite, weight_longitudinal
- `derived/quarterly_flows.csv`: month, mis, sex, age_band, from_state, to_state, persons, weight_composite
- `derived/four_month_paths.csv`: month, mis, sex, age_band, path, persons, weight_composite
- `derived/stocks.csv`: month, mis, sex, age_band, state, persons, weight_composite
- `derived/linkage.csv`: month, lag, mis, eligible, found, consistent
- `derived/cps_flows_profile.json`: parameters, per-file diagnostics, row counts and totals

## Limitations

- Raw linked flows overstate movement, chiefly between U and N, because a person misclassified in one month appears to move. The flows published by the Bureau of Labor Statistics are adjusted to agree with the change in stocks, and these counts are not.
- Persons who move house, are not interviewed in one of the months or whose identifiers or line number change are not linked, so the linked sample is not a random subset of the eligible persons.
