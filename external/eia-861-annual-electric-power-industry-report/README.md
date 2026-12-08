# Form EIA-861, annual electric power industry report (U.S. EIA)

The U.S. Energy Information Administration collects annual data from every US electric utility on Form EIA-861. The detailed data files include a reliability table: for each utility, SAIDI, SAIFI and CAIDI with and without major event days, under the IEEE 1366 standard or another standard, and the number of customers. A net-metering table gives, per utility and state, the capacity and number of net-metered photovoltaic customers by sector.

- Source: [eia.gov/electricity/data/eia861](https://www.eia.gov/electricity/data/eia861/), zips `f8612013.zip` to `f8612025.zip`. Years up to 2023 are under `/archive/zip/`.

## Rights

U.S. federal government work, public domain.

## Data notes

- The current-year URL of an archived year returns an HTML page, not the zip: check the zip signature.
- In `Reliability_2019.xlsx` an extra Short Form column precedes the IEEE block. From 2021 the headers take three rows.
- Recent years may be revised in place.
- In `Net_Metering_YYYY` (`.xls` for 2013 and 2014) the photovoltaic customer count is headed Installations from 2021, and storage and virtual net metering have their own columns from 2016.

## Consumer contracts

- `Medium-Blog/outage-extreme-days`: utility SAIDI with and without major event days under IEEE 1366, 2013-2025.
- `Medium-Blog/rooftop-solar-diffusion`: residential photovoltaic net-metering customers by state, 2013-2025, to measure the coverage of Tracking the Sun.
