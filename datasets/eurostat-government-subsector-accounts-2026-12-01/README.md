# Eurostat: government accounts by subsector, EU27, 1995–2025

Revenue, expenditure, net lending and the flows between subsectors for general government (S13) and its four subsectors, central government (S1311), state government (S1312), local government (S1313) and social security funds (S1314), EU27. Four exact JSON-stat responses retrieved 2026-12-01 with `scripts/acquire_eurostat_government_subsector_accounts.py`:

* `raw/annual_mio_eur.json`: [gov_10a_main](https://doi.org/10.2908/GOV_10A_MAIN), million euro, 1995–2025, 25 items: the balance (B9), total revenue and expenditure (TR, TE), social contributions (D61REC, D611REC, D613REC), social benefits (D62PAY, old-age D62PAY_GF1002, D632PAY), current transfers within general government (D73REC, D73PAY), other current transfers and the part paid to social security funds (D7REC, D7PAY, D7PAY_S1314), capital transfers and property income paid to social security funds (D9PAY_S1314, D4PAY_S1314), property income and interest (D4REC, D41REC, D41PAY), capital transfers (D9REC, D9PAY), taxes (D2REC, D5REC), compensation of employees and intermediate consumption (D1PAY, P2).
* `raw/annual_pc_gdp.json`: the same sectors in percent of GDP for B9, TR, TE, D61REC, D62PAY and D73REC.
* `raw/quarterly_b9_mio_eur.json`: [gov_10q_ggnfa](https://doi.org/10.2908/GOV_10Q_GGNFA), net lending by sector, million euro, not seasonally adjusted, 1999-Q1 to the latest published quarter (2026-Q2). Most countries publish subsector balances only from 2008-Q1 or later.
* `raw/economy_d1_gdp.json`: [nama_10_gdp](https://doi.org/10.2908/NAMA_10_GDP), GDP and compensation of employees of the whole economy, million euro at current prices.

Items are recorded for each subsector before consolidation, so the subsectors' revenue and expenditure do not add up to general government: transfers between subsectors (D73, D9, D4 within S13) are revenue of one and expenditure of another. The balances (B9) do add up. Malta publishes no social security funds subsector, and state government exists only in federal or regionalised member states (AT, BE, DE, ES).

Attribute Eurostat, identify modifications, and state that Eurostat is not responsible for derived analysis. [Reuse conditions](https://ec.europa.eu/eurostat/help/copyright-notice).

First consumer: `Medium-Blog/social-security-surplus`.
