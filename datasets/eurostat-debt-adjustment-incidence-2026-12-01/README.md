# Eurostat: who bore the adjustment after 2008

Nine exact JSON-stat responses retrieved 2026-12-01 with `scripts/acquire_eurostat_debt_adjustment_incidence.py`. Every reporting country is kept, only dimensions were narrowed:

* `raw/ilc_di01.json`: equivalised disposable income by quantile, top cut-off points and shares (EU-SILC).
* `raw/ilc_di03.json`: mean and median equivalised net income, total population.
* `raw/ilc_di12.json`: Gini coefficient of equivalised disposable income.
* `raw/ilc_li22b.json`: at-risk-of-poverty rate anchored at 2008, by age.
* `raw/ilc_mddd11.json`: severe material deprivation rate, by age.
* `raw/lfsa_urgaed.json`: unemployment rates by educational attainment, ages 15-24, 25-64, 15-74 and 20-64 (EU-LFS).
* `raw/lfsa_ugad.json`: unemployed persons by duration of unemployment, ages 15-74.
* `raw/migr_emi1ctz.json`: emigration by citizenship, nationals and total.
* `raw/prc_hicp_aind.json`: all-items HICP, annual average index and rate of change.

EU-SILC income refers to the calendar year before the survey year. Amounts in `NAC` are in national currency at the time of the survey, so Cyprus values before 2008 are in Cyprus pounds: use `EUR` for euro members. The JSON `status` field flags breaks in series, among them the United Kingdom SILC in 2012 and 2017 and the LFS in 2014 and 2021 for most countries. The United Kingdom stops after 2018 (SILC) or 2019 (LFS).

Attribute Eurostat, identify modifications, and state that Eurostat is not responsible for derived analysis. [Reuse conditions](https://ec.europa.eu/eurostat/help/copyright-notice).

First consumer: `Medium-Blog/debt-limit-who-pays`.
