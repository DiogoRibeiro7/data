# Eurostat structural business statistics on trade and food margins, retrieved 25 December 2026

Two Eurostat API responses (JSON-stat 2.0) retrieved on 25 December 2026 with `scripts/acquire_eurostat_retail_margins.py`, byte for byte, for Portugal, Spain, France, Italy, Germany, Poland and the EU27:

* `raw/sbs_ovw_act_trade_food.json`: enterprise statistics by NACE activity compiled from 2021 under the European business statistics regulation, 2021-2024, for retail trade (`G47`), retail in non-specialised stores (`G471`) and with food, beverages or tobacco predominating (`G4711`, supermarkets and hypermarkets), wholesale (`G46`) and wholesale of food, beverages and tobacco (`G463`), manufacture of food products (`C10`) and beverages (`C11`), and the total business economy (`B-S_X_O_S94`). Indicators: net turnover, purchases for resale, gross margin on goods for resale, value added, gross operating surplus, gross operating rate (surplus over turnover), share of surplus in value added, employee benefits expense, wages and salaries, persons employed, employees, employees in full-time equivalents, enterprises and gross investment in tangible assets.
* `raw/sbs_na_dt_r2_trade.json`: the 2008-2020 detailed table for trade (`sbs_na_dt_r2`), same trade activities and the corresponding variables (`V12110` turnover, `V12130` gross margin on goods for resale, `V12150` value added, `V12170` gross operating surplus, `V13120` purchases for resale, `V13310` personnel costs, `V92110` gross operating rate, `V92113` share of surplus in value added, and others listed in the metadata).
* `raw/manifest.json`: URLs, sizes, SHA-256, upstream update timestamps and retrieval times.

## Things to know before using it

* **The two tables break in 2021.** The regulation, the survey frames and some definitions changed; do not chain levels across 2020-2021 without checking the overlap.
* **Gross operating surplus is not profit.** It is value added minus personnel costs, before depreciation, interest, rents paid on property not recorded as purchases, and tax. It includes the income of unpaid owners of small shops, which matters in retail.
* **Gross margin on goods for resale** (`GM_GD_RS_MEUR`) is not published for the total business economy, and the EU27 aggregate has gaps: turnover and the gross operating rate of `G4711` in 2024, operating surplus and its rates of `G463` in 2024 and of `C11` in 2023-2024. Compute rates from levels where the published rate is missing, and leave the EU27 out where levels are missing too.
* Sector statistics cover all enterprises of an activity, from large chains to single shops. They do not show the return on capital of any one group, which needs company accounts.

Re-use under the [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); cite Eurostat.

First consumer: medium-research-lab, study of the book *A Balanced Economy for Portugal* (planned).
