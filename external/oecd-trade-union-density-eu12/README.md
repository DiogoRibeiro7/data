# OECD SDMX response: trade union density (DF_TUD), twelve EU countries, 1960-2025, retrieved 2026-11-30

External reference, no bytes stored. Publisher: Organisation for Economic Co-operation and Development (OECD); union density comes from the OECD/AIAS ICTWSS database. Source: the OECD SDMX REST interface, https://sdmx.oecd.org/public/rest/data.

One SDMX-CSV response with **trade union density**, per cent of employees (`OECD.ELS.SAE,DSD_TUD_CBC@DF_TUD,1.0`, key `<countries>.TUD.PT_SAL`), for Austria, Belgium, Germany, Denmark, Spain, Finland, France, Greece, Italy, the Netherlands, Portugal and Sweden, 1960-2025.

Two complete downloads on 30 November 2026 were byte-identical. The OECD serves only the current vintage, so the hash identifies this retrieval; after a revision the consumer stops unless run with `--accept-revision`. Rows are not sorted by year within a country.

Coverage kept as published: Spain starts in 1978; France runs 1971-2019 with gaps after 1995; Greece has one observation every three years from 1977 to 2016 plus 2020; Portugal has 20 scattered years from 1973 to 2020; the other countries end in 2023 or 2024. The consumer fills interior gaps of up to three years by linear interpolation and leaves longer gaps missing.

## File the consumer verifies

| File | Bytes | SHA-256 | Query |
| --- | ---: | --- | --- |
| `external/tud_europe12.csv` | 45,765 | `ccb844ba32755b29b829c547e0349a7edfec892c92631cacf13acabab639ba00` | https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_TUD_CBC@DF_TUD,1.0/AUT+BEL+DEU+DNK+ESP+FIN+FRA+GRC+ITA+NLD+PRT+SWE.TUD.PT_SAL?startPeriod=1960&endPeriod=2025&format=csvfile |

Consumer: `DiogoRibeiro7/Medium-Blog`, folder `europe-pay-ratchet`, contract `data_sources/oecd-trade-union-density-eu12.json`.

## Reuse

OECD data are reusable with attribution under the OECD terms; rights to the national series inside ICTWSS were not reviewed, so redistribution of the bytes stays unresolved and nothing is mirrored.
