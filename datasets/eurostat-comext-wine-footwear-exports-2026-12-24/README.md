# Eurostat Comext: exports of bottled wine and leather footwear, Portugal, Italy, Spain and France, retrieved 24 December 2026

One Eurostat Comext API response (JSON-stat 2.0) retrieved on 24 December 2026 with `scripts/acquire_eurostat_comext_wine_footwear.py`, byte for byte:

* `raw/ds045409_wine_footwear_exports.json`: dataset `DS-045409` (EU trade since 1988 by HS2-4-6 and CN8), annual exports of Portugal, Italy, Spain and France to all countries (`WORLD`) and to non-EU countries (`EXT_EU27_2020`), for HS `220421` (wine of fresh grapes in containers of 2 litres or less, excluding sparkling wine, including fortified wines such as port) and HS `6403` (footwear with uppers of leather), value in euro (`VALUE_IN_EUROS`) and net mass in 100 kg (`QUANTITY_IN_100KG`), from 2000.
* `raw/manifest.json`: URL, size, SHA-256, upstream update timestamp and retrieval time.

Value divided by net mass gives a unit value in euro per kg, the usual measure of the price an export fetches. For wine one kg is close to one litre.

## Things to know before using it

* **Quantities break before 2010.** Unit values computed from this response are implausible for Portugal in 2000-2007 (wine above 6 euro per kg, leather footwear above 200 euro per kg) and for Italy and France in 2006-2009, then fall to plausible levels in 2010. The break comes from how net masses were recorded or estimated, not from prices. Use 2010 onward for unit values. Values in euro are not affected in the same way, but check them before comparing levels across the break.
* France's leather footwear unit value falls from about 104 euro per kg in 2024 to about 64 in 2025, and Spain's rises from about 35 to about 47. Treat 2025 as provisional until the next release confirms it.
* Supplementary units (litres, pairs) exist only at CN8 level, so this HS6/HS4 response has none.
* A unit value mixes price and product mix: a country that exports more premium wine or luxury shoes has a higher unit value even at the same price for the same product.

Re-use under the [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice); cite Eurostat.

First consumer: medium-research-lab, study of the book *A Balanced Economy for Portugal* (planned).
