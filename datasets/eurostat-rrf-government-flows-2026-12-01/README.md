# Eurostat: the Recovery and Resilience Facility in government accounts

Two exact JSON-stat responses retrieved 2026-12-01 with `scripts/acquire_eurostat_rrf_government_flows.py`:

* `raw/gov_rrf_fa.json`: RRF financial flows. Funds received (`F2R_F4R`, of which advance payments), and the financial positions they leave (deposits, loans, other accounts), grants and loans, transactions and stocks.
* `raw/gov_rrf_use.json`: RRF uses. Government expenditure financed by the RRF, total, capital and current, grants and loans.

Units: million euro, % of GDP, and % of the country's allocation (`PC_ALLOC`). Uses can exceed funds received when a government spends before the Commission pays, so the gap between the two is not by itself a measure of unspent money.

Attribute Eurostat, identify modifications, and state that Eurostat is not responsible for derived analysis. [Reuse conditions](https://ec.europa.eu/eurostat/help/copyright-notice).

First consumer: `Medium-Blog/eu-funds-absorption`.
