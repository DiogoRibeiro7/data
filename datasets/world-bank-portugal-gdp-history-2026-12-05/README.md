# World Bank WDI: Portugal GDP, deflator and labour history, retrieved 5 December 2026

Eight World Development Indicators API responses for Portugal (`per_page=20000`, all years), retrieved with `scripts/acquire_portugal_population_revision_inputs.py`, byte for byte: `SP.POP.TOTL`, `NY.GDP.MKTP.CN`, `NY.GDP.MKTP.CD`, `NY.GDP.MKTP.KD.ZG`, `NY.GDP.DEFL.KD.ZG`, `SL.UEM.TOTL.ZS`, `SL.TLF.TOTL.IN`, `SP.POP.1564.TO.ZS`, plus `raw/manifest.json`.

## Things to know before using it

* The population series follows the national-accounts basis, not INE's revised demographic estimate. It is not "the population" after June 2026.
* Nominal series break at euro entry: nominal GDP growth averaged 16.7% a year in 1961-1984 and 3.8% in 1999-2024, the GDP deflator 11.6% and 2.6% (simple means of the annual rates in this snapshot). Models fitted across the break inherit it.

CC BY 4.0, attribution to the World Bank required. [Terms of use for datasets](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets).

First consumer: `Medium-Blog/portugal-gdp-population-revision-precision`.
