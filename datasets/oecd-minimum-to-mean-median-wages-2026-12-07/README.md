# OECD: minimum wage relative to mean and median earnings of full-time employees, retrieved 7 December 2026

One OECD SDMX-CSV response (labelled variant) of the earnings dataflow `OECD.ELS.SAE:DSD_EARNINGS@MIN2AVE(1.0)`, retrieved on 7 December 2026 with `scripts/acquire_pay_gap_inputs.py`, byte for byte.

* `raw/min2ave.csv`: the statutory minimum wage as a percentage of the **mean** (`AGGREGATION_OPERATION=MEAN`) and of the **median** (`MEDIAN`) gross earnings of full-time employees (`MEASURE=MR_WG_FT`, `UNIT_MEASURE=PT_WG_A_SAL_FT`), annual, 2,627 observations for 33 countries, 1960 to 2025.
* `raw/manifest.json`: URL, size, SHA-256, retrieval time, HTTP headers and validation counts.

## Why it is here

The two percentages share the same numerator, so their ratio `MEAN / MEDIAN` is the **median-to-mean earnings ratio of full-time employees**. That ratio is the dispersion term of a productivity-pay gap decomposition: how far the typical (median) full-time earner falls behind the average one. The OECD publishes no direct median-to-mean series, and this is the only one of its earnings dataflows that carries both a mean and a median level relation for every reporting year.

## Things to know before using it

* **Only countries with a statutory minimum wage** appear (33 in this response). Countries without one (the Nordic countries, Italy, Austria, Switzerland) have no row, and Germany starts in 2015.
* **Mean and median start in different years** for some countries. For the United States the median relation starts in 1960 and the mean in 1973, so the ratio starts in 1973.
* **Israel 2000 is published as 0** for both aggregations. A zero percentage is not a ratio: read it as missing.
* **Earnings are of full-time employees**, from national earnings sources (for the United States the Current Population Survey). The ratio inherits their breaks, for example the 1994 redesign of the Current Population Survey.
* **Line endings are CRLF**, as served. A dataset-specific `.gitattributes` rule keeps them, so the stored bytes match the SHA-256.
* The HTTP `Last-Modified` header reads 2023-11-14, which is not a release date (the response holds 2025 values), so no `source_updated` stamp is recorded.

Re-use under the [OECD terms and conditions](https://www.oecd.org/en/about/terms-conditions.html) with attribution; cite the OECD.

First consumer: `Medium-Blog/pay-gap-decomposition`.
