# Eurostat: Portugal national accounts on two population bases, retrieved 5 December 2026

Eight Eurostat API responses (JSON-stat 2.0) retrieved on 5 December 2026 with `scripts/acquire_portugal_population_revision_inputs.py`, byte for byte:

* `raw/nama_10_pe_pt.json`: total population, national concept (`POP_NC`), thousands. The population inside every published per-capita national-accounts figure.
* `raw/demo_gind_pt.json`: population on 1 January (`JAN`) and annual average (`AVG`).
* `raw/nama_10_gdp_pt.json`: GDP (`B1GQ`) and wages and salaries (`D11`), current prices, million euro.
* `raw/nama_10_a10_e_pt.json`: total employment (`EMP_DC`) and employees (`SAL_DC`), domestic concept, thousand persons.
* `raw/nama_10_pc_pt_eu27.json`: GDP per head in euro and in PPS (EU27_2020), Portugal and the EU27.
* `raw/tec00114_pt.json`: GDP per capita in PPS, index EU27_2020 = 100.
* `raw/prc_ppp_ind_pt.json`: price level index of GDP, EU27_2020 = 100.
* `raw/lfsi_emp_a_pt_es_ie_eu27.json`: LFS employment rate aged 15 to 64, Portugal, Spain, Ireland and the EU27.
* `raw/manifest.json`: URLs, sizes, SHA-256, upstream update timestamps and retrieval times.

## Things to know before using it

* The vintage sits between two events. INE published the revised resident population for 2021 to 2025 on 22 June 2026 and plans to rebenchmark the national accounts on it in March 2027. In this snapshot `demo_gind` carries the revised population (11,405,627 as the 2025 average) while `nama_10_pe` still carries the old basis (10,804,160). Never treat the two as one series.
* `nama_10_gdp`, `nama_10_pe`, `nama_10_a10_e` and `nama_10_pc` record the upstream update of 2 December 2026, which includes INE's September 2026 revision (2025 GDP 308,538.2 million euro). `tec00114` was last updated on 9 July 2026 and therefore lags `nama_10_pc` for 2025. Recompute the index from `nama_10_pc` when the two must agree.
* National-accounts employment is grossed up on the old population, like the LFS rates. Neither can show how many uncounted residents work.

Re-use under the [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); cite Eurostat.

First consumer: `Medium-Blog/portugal-gdp-population-revision-precision`.
