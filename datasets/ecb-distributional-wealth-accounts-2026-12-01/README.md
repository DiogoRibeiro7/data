# ECB Distributional Wealth Accounts, 2009-Q1 to 2026-Q2

Household (S14) net wealth and its main assets and liabilities by wealth group, from the ECB's Distributional Wealth Accounts, which align the Household Finance and Consumption Survey with the household sector's balance sheet in the national and financial accounts. One exact SDMX-CSV response (observations only, `detail=dataonly`), retrieved 2026-12-01 with `scripts/acquire_ecb_distributional_wealth_accounts.py`.

* Areas: euro area at fixed composition, EA20 (`I9`, to 2025-Q4) and EA21 (`I10`, with Bulgaria, to 2026-Q2), and 21 reporting countries. Several countries start after 2009 (for example Ireland 2013, Netherlands 2021).
* Groups: bottom 50% (`B50`) and deciles 6 to 10 (`D6` to `D10`) in euro (million); shares of net wealth (`PT`) for the bottom 50%, top 10% (`T10`) and top 5% (`T5`); Gini (`GI`).
* Instruments: net wealth (`NWA`), deposits (`F2M`), debt securities (`F3`), equity and fund shares (`F5`, of which fund shares `F52`), pension and life insurance entitlements (`F62`), housing (`NUN`), business wealth (`NUB`), total assets and total liabilities (`F_NNA`), loans for house purchase (`F4B`) and other loans (`F4X`). Liabilities are stored as negative numbers.

The DWA are experimental statistics: the distribution within the household sector is modelled from survey waves and interpolated between them, so quarter-to-quarter moves within a group are less reliable than the levels and the long-run changes.

Reuse with attribution to the European Central Bank. [Statistics reuse policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html).

First consumer: `Medium-Blog/wealth-debt-demand`.
