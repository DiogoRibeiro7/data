# Current Population Survey, basic monthly public-use files

The CPS is the monthly household survey behind the US unemployment rate, run by the Census Bureau for the Bureau of Labor Statistics. The basic monthly public-use files hold one record per person in the roughly 60,000 sampled households.

- Source: [CPS basic monthly](https://www.census.gov/data/datasets/time-series/demo/cps/cps-basic.html), files under [`programs-surveys/cps/datasets/<year>/basic/`](https://www2.census.gov/programs-surveys/cps/datasets/), named `<mon><yy>pub.csv`, with the record layout in the same folder.
- Capture: [`capture-2026-12-16/inventory.json`](capture-2026-12-16/inventory.json), the 32 files from January 2024 to September 2026. October 2025 was not collected because of the federal government shutdown.
- Derived dataset: `datasets/cps-linked-labour-flows-2026-12-16`, built by `scripts/aggregate_cps_labour_flows.py` in `.github/workflows/build-cps-labour-flows.yml`.

## Rights

Public domain, as a work of the US federal government. Cite as: US Census Bureau, Current Population Survey, basic monthly public-use files.

## Data notes

- A household is in sample for four consecutive months, out for eight and in for four more (month in sample, `HRMIS`, 1 to 8). Persons are linked across months by `HRHHID`, `HRHHID2` and `PULINENO`. Since January 2023 new households receive identifiers from a different algorithm, and Census states that the two identifiers together still identify a household while it is in sample.
- `PEMLR` is the labour force recode for adult civilians (`PRPERTYP` 2): 1-2 employed, 3-4 unemployed, 5-7 not in the labour force. `PRUNEDUR` is the duration of unemployment in weeks, top-coded at 119.
- The weights carry four implied decimals. `PWCMPWGT` is the composite weight behind the published labour force figures and `PWLGWGT` the longitudinal weight for persons matched with the previous month.
- Ages from 80 are top-coded to 80 (80 to 84) and 85 (85 and over).
- Each row describes one person, so the registry stores no rows from these files. Census re-posted most 2024 and 2025 files in September 2025: the pins record the files as served on the capture date.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 7 of the survival series, multi-state models of moves between employment, unemployment and outside the labour force, through the aggregate dataset `cps-linked-labour-flows-2026-12-16`.
