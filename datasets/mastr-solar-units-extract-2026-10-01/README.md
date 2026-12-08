# Marktstammdatenregister: every solar unit in the export of 1 October 2026, column-reduced extract

Every solar unit (`EinheitenSolar`) in the Bundesnetzagentur's quarterly Stichtag export of 1 October 2026: 6,535,547 units, of which 6,371,995 in operation, 68,565 planned, 7,837 temporarily and 87,150 permanently closed. One gzipped CSV per federal state (`derived/solar_units_land_<nn>.csv.gz`, the first two digits of the municipality key, `xx` for the 58 units without one), fourteen columns.

## What is kept and what is not

Kept, with the code values exactly as published:

- `ags`: the eight-digit municipality key (Gemeindeschlüssel);
- `commissioned`, `planned`, `registered`, `closed`: months (YYYY-MM) of commissioning, planned commissioning, registration in the register and permanent closure;
- `status` (operating status), `kind` (ground-mounted, on a building, other, or plug-in "balcony" unit), `use` (household, trade, industry, agriculture, public building, other; blank for most plug-in units), `feed_in` (full feed-in, or partial with self-consumption);
- `kw_net`, `kw_gross`, `kw_inverter`: net and gross capacity and the inverter's active power, in kW, as published;
- `storage_on_site`: 1 when a storage unit is registered at the same place;
- `not_migrated`: 1 when the unit was absent from the units migrated in 2019 from the registers that preceded the Marktstammdatenregister.

Not kept: the raw export (3.2 GB), unit, location and operator numbers, names, street, house number, postcode, place name, coordinates and every other field. Dates are cut to the month. The labels of the codes are in `raw/Katalogwerte.xml` and `raw/Katalogkategorien.xml` (byte copies of the export's catalogue, UTF-16) and, for the four coded columns, with the number of units of each code, in `derived/manifest.json`.

## Provenance

The export is `Gesamtdatenexport_20261001_26.1.zip` at `https://download.marktstammdatenregister.de/Stichtag/`, 3,218,297,640 bytes, SHA-256 `3084c3849082b3fda1e21e0067e8b678542dc6f35980bf1edb63996d2578ebbf`, HTTP Last-Modified 1 October 2026. It took 42 minutes to download on a GitHub runner on 8 December 2026 (69 minutes the first time), which is why only the extract is stored. `derived/manifest.json` records the 66 `EinheitenSolar` members read, with their sizes and CRC-32, every unit's energy source (all 6,535,547 are solar radiation) and system status (all activated), and each extract's rows and SHA-256. The extract is rebuilt with

```bash
python scripts/extract_mastr_solar_units.py --zip Gesamtdatenexport_20261001_26.1.zip --output derived --raw raw
```

which gives the same bytes from the same zip (members in numeric order, units in file order, fixed gzip header).

Data notes: commissioning dates before 1990 are in the register as given (26 units in 1900); 68,565 planned units have no commissioning date; most plug-in units (1,594,946 of 1,605,657) have no use of the building.

Licence: [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0). Source: Bundesnetzagentur, Marktstammdatenregister. This extract changes the data (fields dropped, dates cut to the month).

First consumer: `Medium-Blog/rooftop-solar-diffusion`.
