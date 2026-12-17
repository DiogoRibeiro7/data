# UN World Population Prospects 2010 to 2019 Revisions as packaged in the R packages wpp2010 to wpp2019

Source: United Nations Population Division; packaged by Hana Sevcikova and others (CRAN), <https://cran.r-project.org/package=wpp2019>.

Licence: [Data CC BY 3.0 IGO (UN); packages wpp2010 to wpp2017 GPL (>= 2), wpp2019 CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/).

Used to score UN population projections of 2010 to 2019 and their prediction intervals against later estimates. The exact tables are requested in `acquisitions/` and stored by the acquisition workflow.

Population by sex and five-year age group every five years, estimates from 1950 and the medium variant to 2100, for the 2010, 2012, 2015, 2017 and 2019 Revisions, and the 80 and 95 per cent prediction limits of total population from 2012. The UN archive zips of these revisions are between 106 and 271 MB, so the small text tables of the R packages, maintained by the authors of the UN's probabilistic method, are used instead. Files are pinned to commits of the read-only CRAN mirror on GitHub. Totals are sums over age groups, in thousands.
