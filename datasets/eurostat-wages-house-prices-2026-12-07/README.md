# Eurostat: net earnings at low and average wages, minimum wages and house prices, retrieved 7 December 2026

Three Eurostat API responses (JSON-stat 2.0) retrieved on 7 December 2026 with `scripts/acquire_eurostat_wages_house_prices.py`, byte for byte. They let a reader set wages against the prices of food, rent, energy and housing for the EU27 and the 27 member states.

* `raw/earn_nt_net.json`: annual net earnings of a single person without children earning 50%, 67% and 100% of the average wage, in euro, PPS and national currency, 2000 to 2025.
* `raw/earn_mw_cur.json`: statutory monthly minimum wages, half-yearly (S1 is January, S2 is July), in euro, PPS and national currency, 1999-S1 to 2026-S2.
* `raw/prc_hpi_a.json`: house price index for all dwellings, annual average, 2015 = 100, from 2005 (Austria, Italy and Poland from 2010).
* `raw/manifest.json`: URL, size, SHA-256, upstream update stamp and retrieval time of every file.

## Things to know before using it

* **Break in 2024.** Net earnings were estimated with the OECD tax-benefit model up to 2023 and by the JRC (EUROMOD) from 2024. Eurostat flags every 2024 value with `b`, and the change from 2023 to 2024 is large in many countries (for example −14% in the Netherlands, +31% in Portugal). Do not compute growth across 2023 and 2024.
* **National currency is euro-fixed** for euro-area members: values before adoption are converted at the irrevocable rate, so the series have no jump at adoption. The `EUR` series uses historical exchange rates instead.
* **Minimum wages are gross and monthly.** There is no statutory minimum wage in Denmark, Italy, Austria, Finland or Sweden. Germany starts in 2015, Croatia in 2008, Cyprus in 2023, and Ireland's first half of 2000 is missing.
* **House prices** cover purchases of all dwellings, new and existing, so they describe the cost of buying, not of renting. The HICP rent index used beside them is in `datasets/eurostat-engel-basic-needs-2026-12-06`.

Re-use under the [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); cite Eurostat.

First consumer: `Medium-Blog/engel-curves-basic-needs`.
