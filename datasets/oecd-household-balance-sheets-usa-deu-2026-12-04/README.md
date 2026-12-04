# OECD financial dashboard, United States and Germany: household balance sheets and asset composition

One OECD SDMX-CSV response retrieved 2026-12-04 with `scripts/acquire_oecd_household_balance_sheets_usa_deu.py`: the OECD financial dashboard (`DSD_FIN_DASH@DF_FIN_DASH`) for the United States and Germany, annual, 1995 to 2025, every measure and unit the OECD publishes for the two areas (55 pairs, 3,308 rows).

* `raw/financial_dashboard_usa_deu.csv`: the response, byte for byte. Household measures include the shares of currency and deposits (`LES1M_F2AS`), debt securities (`LES1M_F3AS`), equity (`LES1M_F51AS`), investment fund shares (`LES1M_F52AS`), pension entitlements (`LES1M_F6MAS`) and life insurance and annuities (`LES1M_F62AS`) in household financial assets, financial assets relative to gross and net disposable income (`LES1M_FAS`), net worth (`LES1M_B90`), net financial worth (`LES1M_BF90`) and debt (`LES1M_FD4`). Sector debt, net lending and leverage ratios for corporations and government are included because the query takes every measure.
* `raw/manifest.json`: the acquisition manifest (URL, size, SHA-256, rows, periods, retrieval time).

## Why a second dashboard snapshot

`oecd-household-distribution-sector-debt-2026-12-01` holds the dashboard for 18 areas but only the debt and net lending measures. The first consumer of this snapshot needs the composition of household financial assets, which that query did not request. The OECD API serves only the current vintage, so the earlier snapshot cannot be extended after the fact; this is a separate, exact response.

## Things to know before using it

* Shares (`PT_FAS_S1M`) are percentages of household financial assets; ratios with unit `PT_B6G_S1M` or `PT_B6N_S1M` are percentages of gross or net household disposable income.
* Equity (`F51`) includes unlisted shares and other equity at the valuation each country uses. The German equity share rises from 10.3% to 15.6% between 2015 and 2016 with no comparable move in share prices; treat the step as a level shift in measurement until the Bundesbank documents it, and compare changes within one side of it.
* Pension entitlements are not split by what the funds hold; much of the United States' figure is invested in equities, so the equity and fund-share series understate American households' exposure to share prices.
* Germany's 2025 values cover more measures than the United States' 2025 values.

Attribute the OECD. [Terms and conditions](https://www.oecd.org/en/about/terms-conditions.html).

First consumer: `Medium-Blog/us-germany-gdp-gap`.
