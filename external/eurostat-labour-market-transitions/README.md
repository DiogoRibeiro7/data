# Eurostat labour market transitions, quarterly data (lfsi_long_q)

Quarter-on-quarter flows between the three labour market statuses of the EU Labour Force Survey: employed, unemployed and outside the labour force. Eurostat matches the persons interviewed in two consecutive quarters and publishes the nine transitions in thousands of persons and as a share of the initial status.

- Source: [Eurostat, lfsi_long_q](https://ec.europa.eu/eurostat/databrowser/view/lfsi_long_q/default/table), [metadata](https://ec.europa.eu/eurostat/cache/metadata/en/lfsi_long_esms.htm), [Statistics Explained article](https://ec.europa.eu/eurostat/statistics-explained/index.php/Labour_market_flow_statistics_in_the_EU).
- Snapshot: `datasets/eurostat-lfsi-long-q-2026-12-16`, the whole dataset as one JSON-stat 2.0 response (dataset updated 10 December 2026, 2003-Q2 to 2026-Q3).

## Rights

Eurostat free re-use policy (Commission Decision 2011/833/EU), with attribution: source Eurostat, dataset lfsi_long_q.

## Data notes

- Dimensions: `unit` (`THS_PER` thousands of persons, `PC_EMP`, `PC_UNE` and `PC_INAC` as a share of the initial status), `s_adj` (`SA`, `NSA`), `wstatus` (the nine transitions, from `EMP_EMP` to `INAC_INAC`), `sex` (`T`, `M`, `F`), `geo` and `time` (the final quarter of the pair).
- The population is aged 15 to 74. There is no age breakdown in this table.
- The flows are estimated from the longitudinal part of the survey and calibrated to the quarterly stocks, so they are not raw counts of matched persons. Country coverage starts at different quarters, and some countries have gaps.
- Eurostat revises the table with each quarterly release, so analyses pin a dated snapshot.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 7 of the survival series, multi-state models, where the EU quarterly flows are set against quarterly transitions from linked US Current Population Survey records.
