# ERA5 at single grid cells, through the Open-Meteo historical weather API

[Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) serves the ERA5 reanalysis of the Copernicus
Climate Change Service (Hersbach et al. 2020) through a token-free API. A request names a point, a period, the model
(`models=era5`) and hourly variables, and returns the nearest ERA5 grid cell (0.25 degrees) as CSV.

Variables used:

- `wind_speed_100m`, m/s, instantaneous at the full hour;
- `shortwave_radiation`, global horizontal irradiance, W/m2, mean of the preceding hour;
- `temperature_2m`, degrees C, instantaneous at the full hour.

ERA5 is a reanalysis: it is made after the fact from observations, so it is the weather that happened, not a
forecast that was available beforehand.

## Rights

Open-Meteo data are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit: Weather data by
Open-Meteo.com, and Hersbach et al. (2020), ERA5 hourly data on single levels, Copernicus Climate Change Service.

## Consumer contracts

- `Medium-Blog/merit-order-effect`: eighteen cells (eight in Germany, one each in Denmark and the Netherlands, eight
  in Texas), 2015 to 2025, used as weather instruments for wind and solar output.
- `Medium-Blog/battery-predict-then-optimise`: the eight Texas cells, 2019 to 2025, used as a perfect weather
  forecast, an upper bound on what weather information could add to a price forecast.
- `Medium-Blog/wind-solar-elcc`: three Texas cells (Dallas-Fort Worth, Houston, San Antonio), 2015 to 2025 from the
  merit-order-effect files and `temperature_2m` alone for 1980 to 2014, to turn the weather years 1980 to 2019 into
  hourly ERCOT demand for a reliability model.
- `Medium-Blog/peak-demand-temperature`: thirty cells at the largest cities of four European countries and five US
  grids, 2016 to 2025, `temperature_2m`, weighted by population to give each system's daily temperature.

Each file is pinned by URL, size and SHA-256 in the consumer's contract.

## Why the bytes are not mirrored

The answers for closed periods are identical on repeated requests, so the pins hold unless ERA5 is reprocessed
upstream. The free API allows a limited number of requests per hour and per day, so consumers cache the files.
