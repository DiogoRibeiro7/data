# Eurostat: joint distribution of income, consumption and wealth, 2010, 2015, 2020

Two exact JSON-stat responses retrieved 2026-12-01 with `scripts/acquire_eurostat_income_consumption_wealth.py`:

* `raw/icw_sr_10.json`: aggregate propensity to consume (household consumption as % of disposable income) by income quintile.
* `raw/icw_res_01.json`: shares of households, disposable income, consumption expenditure and net wealth by income, consumption and wealth quantiles.

These are statistics under development, built by statistically matching three surveys, so they describe the joint distribution in each reference year rather than following the same households. A propensity above 100% in the lowest income quintile reflects dissaving, transitory low incomes and survey measurement, not only spending beyond means. The euro area aggregate (`EA`) is published for 2015 and 2020.

Attribute Eurostat, identify modifications, and state that Eurostat is not responsible for derived analysis. [Reuse conditions](https://ec.europa.eu/eurostat/help/copyright-notice).

First consumer: `Medium-Blog/wealth-debt-demand`.
