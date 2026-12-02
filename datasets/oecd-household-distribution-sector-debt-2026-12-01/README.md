# OECD: debt by sector, household accounts by income quintile, wealth distribution

Three OECD SDMX-CSV responses retrieved 2026-12-01 with `scripts/acquire_oecd_household_distribution_sector_debt.py`, for the 17 OECD members that use the euro (AUT BEL DEU ESP EST FIN FRA GRC IRL ITA LTU LUX LVA NLD PRT SVK SVN) and the United States:

* `raw/financial_dashboard.csv`: annual debt of households (% of gross disposable income), of non-financial corporations and of general government (% of GDP), and net financial transactions of each sector, 1995 to 2025. Debt follows the dashboard's own definitions (loans and debt securities, plus other liabilities for government), not the Maastricht definition.
* `raw/income_by_quintile.csv`: household accounts split by quintile of equivalised disposable income, in national currency. Coverage is uneven: Belgium, France, Ireland, Italy, the Netherlands, Portugal, Slovenia and the United States publish some years; saving by quintile is missing for the United States, Italy and Portugal.
* `raw/wealth_distribution.csv`: the Wealth Distribution Database for every country it covers (survey-based, one observation per survey wave).

Attribute the OECD. [Terms and conditions](https://www.oecd.org/en/about/terms-conditions.html).

First consumer: `Medium-Blog/wealth-debt-demand`.
