# OECD International Migration Database: employment by place of birth, Portugal, retrieved 5 December 2026

One OECD SDMX-CSV response with labels (`DSD_MIG@DF_MIG_EMP_EDU`, Portugal, every dimension, from 2005), retrieved with `scripts/acquire_portugal_population_revision_inputs.py`.

* `raw/oecd_mig_emp_edu_prt.csv`: the response, byte for byte.
* `raw/manifest.json`: URL, size, SHA-256, row count and retrieval time.

## Things to know before using it

* Rates are percentages of the population aged 15 to 64 in each group. For the totals, keep `SEX = _T` and `Education level = Total`.
* The rates come from the Labour Force Survey and share its population benchmark, so they describe migrants the survey counts, not the residents the June 2026 revision added.

Attribute the OECD. [Terms and conditions](https://www.oecd.org/en/about/terms-conditions.html).

First consumer: `Medium-Blog/portugal-gdp-population-revision-precision`.
