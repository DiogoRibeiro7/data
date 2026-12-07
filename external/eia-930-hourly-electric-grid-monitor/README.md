# Form EIA-930 hourly electric grid monitor (U.S. EIA)

Every US balancing authority reports to the Energy Information Administration, hour by hour, its demand, its day-ahead demand forecast, its net generation and its interchange with neighbours, on Form EIA-930. EIA publishes the data in the Hourly Electric Grid Monitor and as bulk files.

- Source: [eia.gov/electricity/gridmonitor](https://www.eia.gov/electricity/gridmonitor/), six-month files `EIA930_BALANCE_<year>_<Jan_Jun|Jul_Dec>.csv` under `/electricity/gridmonitor/sixMonthFiles/`, from July 2015.

## Rights

U.S. federal government work, public domain.

## Data notes

- One row per balancing authority and hour. Times are given at the end of the hour, in local time and in UTC.
- Reported demand has gaps and spikes. EIA's adjusted demand fills and corrects them, and is the series consumers use where it exists.
- EIA rebuilds every file when it publishes new data, and balancing authorities can revise past hours, so the pins of a consumer hold only until the next revision.

## Consumer contracts

- `Medium-Blog/peak-demand-temperature`: hourly demand of ERCOT, PJM, CAISO, NYISO and ISO-NE, 2016-2025, the twenty six-month files reduced to those five authorities on every run.
