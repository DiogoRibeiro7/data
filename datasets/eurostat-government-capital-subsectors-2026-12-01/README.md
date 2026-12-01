# Eurostat: general government depreciation, capital transfers and subsector balances, EU27, 1995–2025

Consumption of fixed capital (P51C) and capital transfers paid and received (D9PAY, D9REC) for general government (S13), and net lending/borrowing (B9) for central government, state government, local government and social security funds (S1311–S1314), in percent of GDP. Fixed EU27 membership, 1995–2025. It completes `eurostat-government-spending-gdp-2026-11-28` (same gov_10a_main release, 21 October 2026): gross fixed capital formation minus P51C gives net investment, and the subsector balances separate social security funds from the rest of government.

## Provenance and interpretation

Source: [gov_10a_main](https://doi.org/10.2908/GOV_10A_MAIN), Eurostat, accessed 2026-12-01 with `scripts/acquire_eurostat_government_capital_subsectors.py`. Original data and quality flags preserved unchanged. State government (S1312) exists only in federal countries; elsewhere the cells are flagged missing (`m`). Subsector balances are not consolidated across subsectors and do not sum exactly to the S13 balance. Attribute Eurostat, identify modifications, and state that Eurostat is not responsible for derived analysis. [Reuse conditions](https://ec.europa.eu/eurostat/help/copyright-notice).

First consumer: `Medium-Blog/golden-rule-fixed-baseline`.
