# World Bank WDI: deflators, consumer prices and GDP per person employed, all economies, retrieved 7 December 2026

Five WDI (source 2) API responses for every economy and aggregate, 1990 to 2025, retrieved on 7 December 2026 with `scripts/acquire_pay_gap_inputs.py`, byte for byte. Each is one complete API page of 9,576 records (266 economies and aggregates × 36 years), with missing values kept as `null`.

* `raw/NY.GDP.DEFL.ZS.json`: GDP deflator (base year varies by country).
* `raw/NE.CON.PRVT.CN.json` and `raw/NE.CON.PRVT.KN.json`: household and NPISH final consumption expenditure in current and in constant local currency. Their ratio is the implicit deflator of household consumption.
* `raw/FP.CPI.TOTL.json`: consumer price index, 2010 = 100.
* `raw/SL.GDP.PCAP.EM.KD.json`: GDP per person employed, constant 2021 PPP dollars (employment from ILO modelled estimates).
* `raw/manifest.json`: URL, size, SHA-256, retrieval time and validation counts of every file.

All five carry the WDI release stamp `lastupdated` 2026-11-11, recorded as `source_updated`.

## Why it is here

A productivity-pay gap compares output per worker, deflated by output prices, with pay deflated by consumer prices. The wedge between the GDP deflator, the consumption deflator and the CPI is part of the gap. The AMECO snapshot (`ec-ameco-autumn-2026-2026-11-27`) has these deflators for about fifty advanced and European economies. These responses give the same terms for every other economy, China among them, to pair with the labour share of the Penn World Table.

## Things to know before using it

* **Base years differ.** The GDP deflator's base year and the constant-price base of consumption vary by country. Use ratios and changes within a country, never levels across countries.
* **Rebasings and splices** in national accounts can make the implicit consumption deflator jump. Check the ratio of consumption at current to constant prices for breaks before computing long changes.
* The CPI and the national-accounts deflators come from different sources (the CPI largely from the IMF's International Financial Statistics), so their difference mixes coverage, weights and formula.

Re-use under [CC BY 4.0](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) with attribution to the World Bank and the original providers.

First consumer: `Medium-Blog/pay-gap-decomposition`.
