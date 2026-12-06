# Eurostat: household budgets by income fifth 1988–2020, prices and weights of food, rent and energy, and EU-SILC housing costs and deprivation by poverty status, retrieved 6 December 2026

Seventeen Eurostat API responses (JSON-stat 2.0) retrieved on 6 December 2026 with `scripts/acquire_eurostat_engel_basic_needs.py`, byte for byte. Together they let a reader draw Engel curves for food, housing, energy, transport and communications across the member states and the seven household budget survey waves, and set them against the EU-SILC measures of housing costs and deprivation of people below the poverty line.

Household budget survey (HBS):

* `raw/hbs_str_t223.json`: structure of consumption by income fifth and COICOP purpose, per mille of total consumption (imputed rent included in the total). Divisions CP01 to CP12 and the groups CP011, CP012, CP041 (actual rent), CP042 (imputed rent), CP043, CP044, CP045 (household energy), CP071, CP072 and CP073. EU27 and the 27 member states, waves 1988, 1994, 1999, 2005, 2010, 2015 and 2020.
* `raw/hbs_exp_t133.json`: mean consumption per adult equivalent in PPS, by income fifth and in total.

Prices:

* `raw/prc_hicp_aind.json`: HICP annual average indices (2015 = 100) for all items, food, actual rent and household energy, from 1996 (the EU27 aggregate from 2000).
* `raw/prc_hicp_inw.json`: HICP item weights for food (CP01), housing (CP04), actual rent (CP041) and energy (CP045), 2015 to 2025. Imputed rent (CP042) was requested and is absent: owner-occupied housing is outside the HICP.

EU-SILC, by poverty status where the table has it (`TOTAL`, `A_60` above and `B_60` below 60% of the national median):

* `raw/ilc_li02.json`: at-risk-of-poverty rate, threshold 60% of the median (`MED_EI`) and of the mean (`MEAN_EI`).
* `raw/ilc_li45.json`: at-risk-of-poverty rate after deducting housing costs.
* `raw/ilc_mded01.json`: housing costs as a share of disposable income.
* `raw/ilc_lvho07a.json`: housing cost overburden rate (costs above 40% of disposable income).
* `raw/ilc_lvho02.json`: tenure status.
* `raw/ilc_mdes01.json`, `raw/ilc_mdes03.json`, `raw/ilc_mdes04.json`, `raw/ilc_mdes06.json`, `raw/ilc_mdes07.json`: cannot keep the home warm, cannot afford a meal with meat, fish or a vegetarian equivalent every second day, cannot face an unexpected expense, arrears on rent or mortgage, arrears on utility bills (household items, all households).
* `raw/ilc_mddu06a.json`, `raw/ilc_mddu07a.json`, `raw/ilc_mdes10a.json`: cannot replace worn-out clothes, cannot afford an internet connection, cannot afford a monthly drink or meal with friends or family (persons aged 16 or over).
* `raw/manifest.json`: URL, size, SHA-256, upstream update stamp and retrieval time of every file.

## Things to know before using it

* **Budget shares include imputed rent.** `hbs_str_t223` divides by total consumption including the rent owner-occupiers are imputed to pay themselves (CP042). Remove CP042 from numerator and denominator for a cash basis. Portugal's 2020 wave publishes divisions only, so it has no CP042 and no cash basis.
* **Repriced waves.** For 2020, Cyprus, France and Malta are their 2015 surveys repriced by Eurostat, not new surveys. Italy has no breakdown by income fifth after 2005.
* **The 2020 wave** was collected in different years depending on the country (in Portugal, 2022/23).
* **PPS are current-year units.** Comparing `hbs_exp_t133` across waves needs a deflator, for example the EU27 private consumption deflator in AMECO (`datasets/ec-ameco-autumn-2026-2026-11-27`), which starts in 1995.
* **Poverty after housing costs** (`ilc_li45`) compares income net of housing costs with the standard threshold, computed on income before housing costs. It is not the British "after housing costs" measure, whose threshold is computed on income after housing costs, and its level is higher by construction.
* **Tenure breaks.** `ilc_lvho02` has national classification breaks (the Netherlands in 2025, France in several years).
* The upstream update stamps differ by table (October 2025 for the HBS tables, February 2026 for the HICP indices, August 2025 for the weights, October 2026 for EU-SILC). Each is recorded per file in `metadata.yaml`.

Re-use under the [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); cite Eurostat.

First consumer: `Medium-Blog/engel-curves-basic-needs`.
