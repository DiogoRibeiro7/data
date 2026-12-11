# Masselot and Gasparrini (2023): temperature-mortality curves for 854 European cities

Pierre Masselot and Antonio Gasparrini published, with "Excess mortality attributed to heat and cold: a health impact assessment study in 854 cities in Europe" (*The Lancet Planetary Health* 7(4), 2023), the exposure-response functions of temperature-related mortality for 854 Urban Audit cities in 30 countries and five adult age groups, as B-spline coefficients, together with city metadata, the published results and the daily ERA5-Land city temperatures, on [Zenodo](https://doi.org/10.5281/zenodo.10288665) under CC BY 4.0. The same curves are used by Masselot et al. (2025, *Nature Medicine*), Barnes et al. (2026, *Nature Health*) and Lomborg (2026, *Risk Analysis*).

## Consumer contract

`Medium-Blog/heat-cold-accounting-boundaries` downloads four files of version 2.0.0 and checks them against the size and SHA-256 in `metadata.yaml` (the MD5 values match those Zenodo lists):

- `raw/coefs.csv`: five quadratic B-spline coefficients for each city (`URAU_CODE`) and age group (20-44, 45-64, 65-74, 75-84, 85+), 4,270 rows. The basis has internal knots at the 10th, 75th and 90th percentiles of the city's 1990-2019 daily series and boundary knots at its range.
- `raw/metadata.csv`: 854 cities with country, region, population, age structure, life expectancy by five-year age and death rates.
- `raw/results.zip`: the authors' health impact assessment by city and age group (`cityage.csv`, with the minimum mortality temperature and annual deaths), by city, country and region.
- `raw/additional_data.zip`: `era5series.csv`, daily ERA5-Land mean temperature for every city, 1 January 1990 to 31 December 2019 (9,357,278 rows), plus city-year metadata and the first-stage results.

Known points for consumers: the minimum mortality temperature is searched on a percentile grid with the basis built on that grid's range, not on the series' range, so a minimum recomputed on the full-range basis differs slightly. The consumer uses the published values and reproduces them with the grid search.

## Why the bytes are not mirrored

The files are openly licensed and stable on Zenodo, and `additional_data.zip` is 48 MB; consumers download and verify at each run. A copy in R2 can be added later if more consumers need it.
