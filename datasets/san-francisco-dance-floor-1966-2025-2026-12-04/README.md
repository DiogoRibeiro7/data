# San Francisco dance floors, 1966-2025

Four small tables compiled by hand for an essay on San Francisco dance culture from Hi-NRG and the gay disco clubs of the late 1970s, through the AIDS years and the raves of the 1990s, to the two technology booms and the closures that followed. Every row carries the URL of the source used.

## Files

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/venues.csv` | 12 | 14 | venues and parties, opening and closing years, coded cause of closing |
| `raw/events.csv` | 39 | 8 | dated events, 1966-2024 |
| `raw/burning_man_population.csv` | 40 | 5 | yearly population of Burning Man, 1986-2025 |
| `raw/reported_figures.csv` | 13 | 8 | capacities, attendances, rents and other reported figures with their basis |

SHA-256 checksums are in `metadata.yaml`.

## Coding

- `kind` in `venues.csv` is `bar_club`, `after_hours`, `dj_club`, `concert_hall`, `party` or `outdoor_party`.
- `cause_primary` and `cause_secondary` are `neighbours_noise`, `policing_licensing`, `real_estate`, `pandemic`, `unknown` or `running`, coded from the cited source. `unknown` means the sources consulted do not say why the venue or party ended.
- `closed` is blank when no year is given (the Trocadero Transfer closed "in the late 1990s").

## Interpretation

- The venues are the ones named in the essay, not a census of San Francisco clubs. Counts of closing causes describe this list only.
- The Burning Man population is copied from the event table of the Wikipedia article. Figures before the late 1990s are estimates and differ between sources, as noted per row.
- The reported figures are as reported, not audited. The basis column says where each comes from.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `san-francisco-dance-floor` (contract `data_sources/san-francisco-dance-floor-1966-2025-2026-12-04.json`).
