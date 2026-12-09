# OECD statutory corporate tax rates and employer contribution rates

Two dataflows of the OECD Centre for Tax Policy and Administration, read through the OECD SDMX API.

- **Corporate Tax Statistics**, `OECD.CTP.TPS,DSD_TAX_CIT@DF_CIT,2.0`: statutory corporate income tax rates by jurisdiction, annual, from 2000. Measure `CIT_C` is the combined rate of central and sub-central government. Targeted small-business rates are a separate `TARGETING` code (`TA`).
- **Taxing Wages, comparative indicators**, `OECD.CTP.TPS,DSD_TAX_WAGES_COMP@DF_TW_COMP,2.1`: measure `AV_R_EMPER_SSC`, the average rate of employer social security contributions as a percentage of gross wage earnings (`PT_WG_EARN_G`), by household type and earnings level, annual, from 2000, for OECD members.

Snapshot of 9 December 2026: `datasets/oecd-corporate-tax-employer-ssc-2026-12-09`.

## Rights

OECD terms and conditions: reuse with attribution. Cite OECD, Corporate Tax Statistics, and OECD, Taxing Wages, with the retrieval date.

## Data notes

- Corporate Tax Statistics starts in 2000. Cyprus is not returned by the combined-rate query for the EU-27, so the snapshot covers 26 EU countries.
- Taxing Wages covers the 22 EU countries that are OECD members. Bulgaria, Croatia, Cyprus, Malta and Romania are not covered.
- The rate of employer contributions includes payroll levies that the OECD classifies as contributions (in Hungary, the 1.5 % vocational training contribution on top of the social contribution tax).
- The tax-wedge decomposition dataflow (`DF_TW_DECOMP`) holds only the latest year, so history comes from the comparative indicators.

## Consumer contracts

- `medium-research-lab/eu-tax-incidence`, Part 6 (corporate income tax, Hungary 2017): events of at least 2 points in the combined statutory rate, and changes in the employer contribution rate as the bundling check.
