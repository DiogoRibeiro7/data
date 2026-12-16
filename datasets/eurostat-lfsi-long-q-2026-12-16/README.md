# Eurostat labour market transitions, quarterly data (lfsi_long_q): flows between employment, unemployment and outside the labour force from the EU Labour Force Survey (snapshot of 2026-12-16)

Source: Eurostat (European Commission), from the EU Labour Force Survey, https://ec.europa.eu/eurostat/databrowser/view/lfsi_long_q/default/table. Licence: [Eurostat free re-use policy (Commission Decision 2011/833/EU)](https://ec.europa.eu/eurostat/help/copyright-notice).

## Why the bytes are stored here

Consumers used to download these files from the live host, which can change or remove them. These are the exact files listed in the consumer contract, downloaded on 2026-12-16 and checked against it (every file matched its pin). The live-host history stays in [`external/eurostat-labour-market-transitions`](../../external/eurostat-labour-market-transitions/).

## Files

1 files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.

## Consumers

`medium-research-lab/survival-analysis-for-data-scientists`, through the contract named in `metadata.yaml`. See `consumers/`.

## Data notes

- One JSON-stat 2.0 response: dimensions `freq`, `unit` (`THS_PER`, `PC_EMP`, `PC_UNE`, `PC_INAC`), `s_adj` (`NSA`, `SA`), `wstatus` (the nine transitions from `EMP_EMP` to `INAC_INAC`), `sex` (`T`, `M`, `F`), `geo` (37 codes) and `time` (2003-Q2 to 2026-Q3, the final quarter of each pair). 226,746 values are present.
- Status flags mark breaks in series (`b`), differing definitions (`d`), low reliability (`u`), combinations of these, and missing values (`m`).
- The EU27_2020 aggregate, seasonally adjusted, runs from 2021-Q2, after the 2021 change in the survey's legal framework. Most member states run from 2010-Q2.
- The flows refer to persons aged 15 to 74 and are calibrated by Eurostat to the quarterly stocks.
