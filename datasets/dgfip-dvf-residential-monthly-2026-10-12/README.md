# DGFiP DVF, delivery of 12 October 2026: residential sales by département and month (aggregate)

Single-dwelling residential sales from the Demandes de valeurs foncières (DVF), by département, month of the deed, nature of sale and type of dwelling, January 2023 to June 2026. One CSV (`derived/dvf_residential_monthly.csv`, 10,930 rows, 2,724,207 sales) and a profile of the input files (`derived/dvf_profile.json`).

## Why only an aggregate is stored

DVF lists every sale recorded from notarial deeds, one row per disposition, parcel and premises. DGFiP states that the files contain personal data and that reuse must not allow re-identification of the persons concerned or indexing by external search engines. The raw files are therefore not stored in this registry: the external reference [`dgfip-demandes-de-valeurs-foncieres`](../../external/dgfip-demandes-de-valeurs-foncieres/) pins them by URL, size, SHA-1 and SHA-256. This dataset holds only an aggregate, in which no row describes a single sale: price statistics are left blank in every cell with fewer than 11 priced sales (2,149 of the 10,930 cells), so no individual price or area can be read from it.

## Columns

- `departement`: code as in DVF, two characters for metropolitan départements (`01`, `2A`), three for overseas départements (`971` to `974`). Alsace, Moselle and Mayotte are not in DVF. DVF codes the Rhône and the Métropole de Lyon together as `69`.
- `month`: month of the deed (`YYYY-MM`), 2023-01 to 2026-06.
- `nature`: `sale` (DVF nature `Vente`) or `vefa` (`Vente en l'état futur d'achèvement`, sale before completion).
- `type`: `house` or `flat`.
- `sales`: dispositions with exactly one dwelling of that type, possibly with outbuildings or land, no commercial or industrial premises, a positive price and a positive built area.
- `priced_sales`: those with a price per square metre between 100 and 50,000 euros.
- `price_sum_eur`, `median_price_eur`: sum and median of the prices (euros, two decimals).
- `median_price_m2`, `p25_price_m2`, `p75_price_m2`: median and quartiles of the price per square metre of built area (type 7 quantiles, four decimals).
- `mean_log_price_m2`, `sd_log_price_m2`: mean and sample standard deviation of its natural logarithm (eight decimals).
- `median_surface_m2`: median built area (two decimals).

The last eight columns are blank when `priced_sales` is below 11.

## How it was built

A sale is rebuilt by grouping the DVF rows that share département, commune, deed date, nature, price and disposition number (the price is the price of the whole disposition, repeated on each of its rows). It is kept when it holds exactly one dwelling. The rule, the bounds and the threshold are in [`scripts/aggregate_dvf_residential.py`](../../scripts/aggregate_dvf_residential.py), which uses only the Python standard library:

```bash
python scripts/aggregate_dvf_residential.py --print-urls
python scripts/aggregate_dvf_residential.py --dvf-root <folder with the four zips> --output-dir derived
```

It checks the four zips against their pinned SHA-1 and SHA-256 and gives the same bytes from the same files. The stored files were produced by this code on a GitHub-hosted runner, where it first ran as the Part 5 preparation step of the `eu-tax-incidence` study in the research companion; only the aggregate left the runner. The workflow [`verify-dvf-residential-aggregate.yml`](../../.github/workflows/verify-dvf-residential-aggregate.yml) downloads the four zips again, rebuilds both files and fails unless they are byte-identical to the stored ones. The raw files never leave the runner.

`derived/dvf_profile.json` records, for each input file, its header, rows (3,819,188, 3,505,340, 3,793,113 and 1,697,942), natures, types of premises, first and last month, dispositions kept, dispositions with several dwellings or with commercial premises, and exclusions, together with national sales of existing homes by month.

## Data notes

- Each half-yearly DVF delivery revises the whole history, so counts for the same month differ between deliveries. This aggregate belongs to the delivery of 12 October 2026 only; a later delivery is a new dataset.
- The most recent months are incomplete in any delivery, because deeds reach DVF with a lag.
- A disposition with several dwellings (a block of flats, a house and a flat) is not counted, nor is one with commercial premises. The other DVF natures (Adjudication, Echange, Expropriation, Vente terrain à bâtir) are not counted.

## Licence and citation

Licence Ouverte / Open Licence 2.0, with the conditions of article R112 A-3 of the Livre des procédures fiscales (décret n° 2018-1350 du 28 décembre 2018). Cite DGFiP, Demandes de valeurs foncières, delivery of 12 October 2026. This aggregate changes the data (sales rebuilt from rows, filtered and aggregated).

First consumer: `medium-research-lab/eu-tax-incidence`, Part 5 (French property transfer duties, 2025).
