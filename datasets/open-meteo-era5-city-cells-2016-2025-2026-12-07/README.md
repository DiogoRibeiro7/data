# ERA5 hourly reanalysis at single grid cells, served by the Open-Meteo historical weather API (snapshot of 2026-12-07)

Source: Open-Meteo (data: Copernicus Climate Change Service, ECMWF ERA5), https://open-meteo.com/en/docs/historical-weather-api. Licence: [CC BY 4.0 (Open-Meteo data); ERA5 is Copernicus Climate Change Service information and is credited as such](https://creativecommons.org/licenses/by/4.0/).

## Why the bytes are stored here

Consumers used to download these files from the live host, which can change or remove them. These are the exact files listed in the consumer contract, downloaded on 2026-12-07 and checked against it (every file matched its pin). The live-host history stays in [`external/open-meteo-era5-archive`](../../external/open-meteo-era5-archive/).

## Files

300 files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.

## Consumers

`medium-blog/merit-order-effect`, `medium-blog/battery-predict-then-optimise`, `medium-blog/wind-solar-elcc`, `medium-blog/peak-demand-temperature`, through the contract named in `metadata.yaml`. See `consumers/`.
