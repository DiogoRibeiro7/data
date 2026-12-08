# Eurostat: monthly HICP and HICP at constant tax rates, 95 COICOP classes, EU-27

Canonical snapshot of seven Eurostat API responses for measuring how much of
each product tax change in the EU reached consumer prices.

## Why this dataset is canonical

`DiogoRibeiro7/medium-research-lab` (study `economics/eu-tax-incidence`, Part 2)
needs these series to reproduce its estimates exactly. No registry snapshot
holds monthly HICP sub-indices or the HICP at constant tax rates. Eurostat
archived the ECOICOP version 1 series in 2026 when it moved the HICP to
ECOICOP version 2, so these are final series, and the registry keeps the bytes
with checksums so downstream output cannot drift.

## Upstream identity

- Publisher: Eurostat (European Commission)
- Service: dissemination API, JSON-stat 2.0
  (`https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data`)
- Retrieved: **2026-12-08** with `scripts/acquire_eurostat_hicp_constant_tax.py`
- `raw/manifest.json` records the exact URL, size, SHA-256, upstream `updated`
  stamp and retrieval time of every file.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/prc_hicp_midx_1.json` | 2,985,106 | `9c78a53cfc80361cd73cc299cb0e0074cad126ff21b4e71a0432c49b790fa5e6` |
| `raw/prc_hicp_cind_1.json` | 2,337,058 | `8bf656e45525e2bcd2a76f60776324428e1c4b501c497f863a161dc06efd7e38` |
| `raw/prc_hicp_midx_2.json` | 3,058,643 | `0363f82ec1511635bd4fa32bb7f164f91b1d2495488cefb4624e35b8f6380264` |
| `raw/prc_hicp_cind_2.json` | 2,437,461 | `3bce4698e4c2b4292b9db4773455616c8cbe51931e4645099afea441546576f3` |
| `raw/prc_hicp_midx_3.json` | 3,056,571 | `ab957e6050dbc9ce94c07068a3d95e6bb7a47f58e45d60fd69a5556edabe23ac` |
| `raw/prc_hicp_cind_3.json` | 2,378,036 | `e4975483a2c54d890645408171a005b5a9c8d6e52fa163759028cd78601ebfa8` |
| `raw/prc_hicp_inw.json` | 729,104 | `8f80f148fbe4adc8dfd23229edcccbc15950e9193b3efb11cfc07bfaab12cfa0` |
| `raw/manifest.json` | | `97a5fcdf7e79c476d45f4c3a24c75ad9f70ff61089a01d6ee6f5bcdeb17475d6` |

- `prc_hicp_midx_N.json`: HICP monthly index, 2015 = 100, 95 four-digit
  ECOICOP version 1 classes, 2002-01 to 2025-12. Eurostat refuses one request
  for all member states (HTTP 413), so each dataset is split into three groups
  of nine member states: 1 = BE, BG, CZ, DK, DE, EE, IE, EL, ES; 2 = FR, HR, IT,
  CY, LV, LT, LU, HU, MT; 3 = NL, AT, PL, PT, RO, SI, SK, FI, SE.
- `prc_hicp_cind_N.json`: HICP at constant tax rates, monthly index, same
  classes and groups, from the first month each country publishes it.
- `prc_hicp_inw.json`: HICP item weights of the same classes, per mille.

## Known limits

- The HICP at constant tax rates holds product tax rates at the previous
  December's level and assumes full and immediate pass-through of any change.
  The difference between the monthly log changes of the two indices is the
  mechanical tax effect of that month, not an observed price response.
- Indices are published to two decimals.
- Some countries start the constant-tax series later than December 2002, and
  some classes are missing for small countries.
- From 2026 Eurostat publishes the HICP under ECOICOP version 2 with different
  codes; this snapshot does not cover 2026.

## Reading the files

They are JSON-stat 2.0 documents. Observations sit in a flat `value` object
keyed by the row-major position over the dimensions in `id`, with sizes in
`size`. Missing observations are absent. Status flags are in `status`.

## Licence and attribution

Eurostat data may be reused free of charge for commercial and non-commercial
purposes, with acknowledgement of the source, under the Commission's reuse
policy (Decision 2011/833/EU), subject to the exceptions in Eurostat's
copyright notice. Use the attribution:

> Source: Eurostat.

The canonical metadata records `redistribution: allowed`.
