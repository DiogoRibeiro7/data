# Danish Energy Agency, master data register of wind turbines

The Stamdataregister for vindkraftanlæg of Energistyrelsen, the Danish Energy Agency: every wind turbine connected to the Danish grid, with location, capacity, rotor, hub height and production. The historical file covers decommissioned turbines, with yearly metered production from 1977 to 2022.

- Source: the Danish Energy Agency's register files, `ens.dk/media/8746/download` (historical), `8748` (current) and `8747` (production by wind park).
- Snapshot of the files pinned on 5 December 2026, stored 8 December 2026: `datasets/ens-stamdataregister-vindkraftanlaeg-2026-12-08`.

## Rights

The terms of ens.dk allow material other than images to be copied free of charge, with Energistyrelsen named as the source and without altering its content. The files are stored unaltered. Cite Energistyrelsen.

## Data notes

- The agency replaces the current files about every two months and the historical file about once a year, so the pinned SHA-256 will stop matching the live links. Use the dated snapshot.
- The current register only has monthly production for the last four years, and only for turbines owned by companies.
- Column names are in Danish, and the historical file has two title rows above the header.

## Consumer contracts

- `Medium-Blog/wind-farm-ageing`: decommissioned Danish turbines with yearly production, 1977-2022, for a mixed-effects model of output against age.
