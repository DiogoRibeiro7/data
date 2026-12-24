# Eurostat: production, national income, consumption and household income, Portugal, Ireland and the EU27, retrieved 24 December 2026

Five Eurostat API responses (JSON-stat 2.0) retrieved on 24 December 2026 with `scripts/acquire_eurostat_balanced_economy_measures.py`, byte for byte, each for Portugal, Ireland and the EU27 from 1995:

* `raw/nama_10_gdp_pt_ie_eu27.json`: GDP (`B1GQ`) and actual individual consumption (`P41`), current prices, million euro.
* `raw/nama_10_pe_pt_ie_eu27.json`: total population, national concept (`POP_NC`), thousands.
* `raw/prc_ppp_ind_1_pt_ie_eu27.json`: purchasing power parities (`PPP_EU27_2020`) and volume indices per head (`VI_PPS_EU27_2020_HAB`) for GDP and actual individual consumption (`A01`), COICOP 2018 basis.
* `raw/nasa_10_nf_tr_pt_ie_eu27.json`: annual sector accounts of the total economy (`S1`) and households (`S14_S15`): balance of primary incomes (`B5G`), disposable income (`B6G`), compensation of employees (`D1`), property income (`D4`) and distributed income of corporations (`D42`), paid and received.
* `raw/ilc_di03_pt_ie_eu27.json`: EU-SILC mean and median equivalised net income, total population, in PPS and euro.
* `raw/manifest.json`: URLs, sizes, SHA-256, upstream update timestamps and retrieval times.

## Why a new snapshot

No registered vintage holds `prc_ppp_ind_1` or `nasa_10_nf_tr`. `prc_ppp_ind` (COICOP 1999), in `eurostat-europe-quality-of-life-2026-12-01` and `eurostat-portugal-population-revision-2026-12-05`, ends in 2024 and was last updated in July 2025. The existing `nama_10_gdp` and `nama_10_pe` snapshots cover Portugal only, or other items, and an older release. The study compares Portugal, Ireland and the EU27 on one vintage, so all five tables are taken together.

## Things to know before using it

* `nama_10_pe` still carries the national-accounts population before INE's revision of 22 June 2026 (Portugal 10,804,160 as the 2025 average). The revised average (11,405,627) is in `demo_gind` in `eurostat-portugal-population-revision-2026-12-05`. INE has scheduled the rebenchmarking of the national accounts for March 2027. Never treat the two bases as one series.
* Eurostat describes the 2024 and 2025 purchasing power parities as preliminary.
* In `nasa_10_nf_tr` balancing items (`B5G`, `B6G`) appear under both `PAID` and `RECV` with the same value. Net flows with the rest of the world are `RECV` minus `PAID` for the total economy.
* `ilc_di03` is indexed by survey year: the 2025 survey records incomes of 2024.
* Ireland's GDP is dominated by multinational accounting. The Central Statistics Office's modified gross national income (GNI*) is not a Eurostat series; see `external/cso-ireland-annual-national-accounts`.

Re-use under the [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); cite Eurostat.

First consumer: medium-research-lab, study of the book *A Balanced Economy for Portugal* (planned).
