# Portugal GDP per capita and the 2026 population revision: anchor tables

Three small tables compiled by hand, every row with its source. They are the curated inputs of the public study [DiogoRibeiro7/portugal-gdp-bayesian-revision](https://github.com/DiogoRibeiro7/portugal-gdp-bayesian-revision) at commit `aa85afce3b60145b1c2aecd2ad3743bb3a9236a5`, stored here byte for byte so an article can pin them.

* `raw/declared_remuneration_per_job.csv`: INE's mean monthly gross total remuneration per job declared to Social Security and the CGA, 2015 and 2018 to 2025. This is an administrative series: every declared job is in it, whether or not the population estimate counted the worker.
* `raw/anchors.csv`: INE's revised resident population and foreign residents, the working-age share of foreign residents, real GDP growth in 2025, the figures of the corrected-index claim (81.3, 1.056, 77.0), and the growth of employees registered with Social Security between 2019 and 2023 (Banco de Portugal).
* `raw/rebenchmark_episodes.csv`: five episodes in which national accounts moved onto a revised population, with what each source says about the effect on GDP.

## Things to know before using it

* The 2015 and 2018 remuneration levels are not in the release text. They are derived from published growth rates (`relative_to_year`, `relative_change_pct`). Every other level is a first release; later releases revise earlier years by about 0.1 to 0.2 percent, and the published growth rates carry those revisions.
* Several values were read in press coverage that quotes the INE release, not in the release itself. The `source` column says which.
* `migrant_relative_productivity` (0.80) is a stated assumption, not a measurement.
* None of the rebenchmarking episodes publishes the effect of the population revision on GDP separately. The table records that, it does not supply an estimate.

Cite INE, the Banco de Portugal and the other sources named per row.

First consumer: `Medium-Blog/portugal-gdp-population-revision-precision`.
