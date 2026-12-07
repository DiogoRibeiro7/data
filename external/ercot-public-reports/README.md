# ERCOT public reports

The Electric Reliability Council of Texas publishes market and system reports on ercot.com. Three of them are used:

- **Historical DAM Load Zone and Hub Prices** ([NP4-180-ER](https://www.ercot.com/mp/data-products/data-product-details?id=NP4-180-ER)):
  one zipped workbook a year, one sheet a month, the hourly day-ahead settlement point prices of the hubs
  (`HB_HUBAVG`, `HB_NORTH`, `HB_SOUTH`, `HB_WEST`, `HB_HOUSTON`) and the load zones, by delivery date and hour
  ending in Central prevailing time. On the day the clocks go back the repeated hour is flagged.
- **Native Load** archives: hourly ERCOT load by weather zone, one file a year.
- **Fuel Mix Report**: generation by fuel in 15-minute intervals, one workbook a year; the archive of earlier years
  is replaced each year with one more year in it.

## Rights

ERCOT's [Terms of Use](https://www.ercot.com/help/terms) allow raw data in the public portions of the website to be
used, reproduced and redistributed in compilations, charts and analyses. Consumers credit ERCOT.

## Consumer contracts

- `Medium-Blog/merit-order-effect`: day-ahead prices, native load and fuel mix, 2015 to 2025.
- `Medium-Blog/battery-predict-then-optimise`: day-ahead hub prices 2019 to 2025, the same seven yearly files, pinned
  in `metadata.yaml`.
- `Medium-Blog/wind-solar-elcc`: native load 2015 to 2025, the same files as merit-order-effect, to fit hourly demand
  on temperature and the calendar.

## Why the bytes are not mirrored

ERCOT is the authoritative source and the yearly price files of closed years do not change. The fuel-mix archive is
replaced in place, which is why its inner workbooks are pinned rather than the archive.
