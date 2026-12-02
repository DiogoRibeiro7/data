# Eurostat: government expenditure by spending line, EU27

Three exact JSON-stat responses retrieved 2026-12-02 with `scripts/acquire_eurostat_government_spending_lines.py`:

* `raw/gov_10q_ggnfa.json`: [gov_10q_ggnfa](https://doi.org/10.2908/GOV_10Q_GGNFA), quarterly non-financial accounts of general government (S13), million euro, **not seasonally adjusted**, 1995-Q1 to 2026-Q2. Eighteen transactions: total expenditure and revenue (TE, TR), compensation of employees (D1PAY), social benefits other than in kind (D62PAY), social transfers in kind bought from market producers (D632PAY), intermediate consumption (P2), subsidies (D3PAY), gross fixed capital formation (P51G), interest and other property income (D41PAY, D4PAY), current taxes, other current transfers, the pension-entitlement adjustment, capital transfers, other taxes on production, non-produced assets, inventories (D5PAY, D7PAY, D8, D9PAY, D29PAY, NP, P52_P53) and market output (P11_P12_P131). Eurostat publishes these items seasonally adjusted for four member states only, so the raw series are kept.
* `raw/namq_10_gdp.json`: [namq_10_gdp](https://doi.org/10.2908/NAMQ_10_GDP), GDP, household and NPISH consumption, household consumption, government consumption, gross fixed capital formation, exports and imports, seasonally and calendar adjusted, in 2020 chain-linked volumes and current prices (million euro), 1995-Q1 to 2026-Q3.
* `raw/gov_10a_exp.json`: [gov_10a_exp](https://doi.org/10.2908/GOV_10A_EXP), annual expenditure on social protection (COFOG 10) and its seven groups (sickness and disability, old age, survivors, family and children, unemployment, housing, social exclusion), for social benefits in cash (D62), transfers in kind (D632), compensation of employees (D1), intermediate consumption (P2) and total expenditure (TE), million euro, 1995-2025 (2024 for most countries). It splits social benefits in cash into pensions and the rest for all 27 member states; the old-age item of gov_10a_main in `eurostat-government-subsector-accounts-2026-12-01` is missing for seven of them.

Why a new acquisition: the registry held only quarterly net lending by subsector and annual expenditure totals. The quarterly expenditure transactions, quarterly GDP in volumes, and the COFOG split for every member state were not in it.

Greece is coded EL. Quarterly government data start in 1995 for some countries, 1999 for most, 2001 for Austria and 2002 for Germany, Estonia and Ireland.

Attribute Eurostat, identify modifications, and state that Eurostat is not responsible for derived analysis. [Reuse conditions](https://ec.europa.eu/eurostat/help/copyright-notice).

First consumer: `Medium-Blog/spending-line-multipliers`.
