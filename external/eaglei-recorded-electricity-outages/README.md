# EAGLE-I recorded electricity outages, US counties, every 15 minutes (ORNL)

Oak Ridge National Laboratory's EAGLE-I program collects the number of customers without power from US utilities' public outage maps every 15 minutes, by county. The historical record is published on figshare and described in Brelsford et al. (2024), *Scientific Data* 11, 271.

- Source: [doi:10.6084/m9.figshare.24237376](https://doi.org/10.6084/m9.figshare.24237376), version 4 (25 February 2026), files `eaglei_outages_2014.csv` to `eaglei_outages_2025.csv` (11.7 GB) and `MCC.csv` (modelled customers per county, 2022).
- Timestamps are UTC, the start of each collection run.

## Rights

The figshare record states no licence. The data descriptor is CC BY 4.0. Consumers download from figshare and cite the descriptor; this registry does not redistribute the files.

## Data notes

- Counties with no customers out are not recorded: a missing record means no outage or no data.
- Outages shorter than 15 minutes are not reliably captured, and coverage grows from 2,152 counties in 2014 to about 3,050 from 2021.
- The count column is `customers_out`, except `sum` in 2023; the 2024 file adds `total_customers`. `MCC.csv` ends with a Grand Total row.
- The records hold short spikes: a state total that jumps by millions for under two hours and returns (California on 8 January 2025, Florida during Irma in September 2017). Consumers using peaks should smooth them.

## Consumer contracts

- `Medium-Blog/outage-extreme-days`: daily state SAIDI and national outage events, for extreme value theory and the IEEE 1366 major-event-day rule.
