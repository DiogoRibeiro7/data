# New York dance clubs, 1977-2018

Three small tables compiled by hand on 3 December 2026 for an essay on New York dance club culture from the late 1980s to 2001. Every row carries the URL of the source used. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *New York dance clubs, 1977-2018: venues and parties, policing and real estate events, and reported figures*, DiogoRibeiro7/data.

## Files

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/venues.csv` | 16 | 14 | Venues and parties with opening and closing years and the coded cause of each closing |
| `raw/events.csv` | 22 | 8 | Dated events on licensing, policing, galleries, rezoning and conversions, 1926-2023 |
| `raw/reported_figures.csv` | 17 | 8 | Reported figures with the basis of each |

SHA-256 checksums are in `metadata.yaml`.

## Interpretation

- **Venues** are the clubs and parties named in the essay, not a census of New York nightlife. `kind` separates megaclubs (large spectacle venues), DJ clubs (rooms built around a resident DJ) and parties (events that move between venues). Twilo is coded as a megaclub because it ran with alcohol for crowds of thousands, although it was led by its DJs.
- **Causes** are coded from the cited source: `policing_licensing` (raids, licences, inspections), `real_estate` (lease refused, sale, demolition or conversion), `business_other` (rent arrears, business decisions, or no reason given in the sources consulted) and `running`. When a source gives two reasons, the second goes in `cause_secondary`. The coding is a reading of the sources, not a legal finding.
- **Dates** follow the sources. Where they conflict (the Sound Factory in 1988 or 1989, the Paradise Garage in 1977 or 1978), the note says which was used. Parties have a `last_documented` year instead of a closing year when they continue.
- **Reported figures** are claims with their basis. The nightclub economy figures for 2003 are an industry association's, and crowd sizes are orders of magnitude.

## Related data

Annual murders in New York City, 1939-2017, are in `datasets/nypd-murders-1939-2017-2026-12-03`, added in the same branch. Rent of primary residence for New York-Newark-Jersey City and the U.S. CPI are in `datasets/bls-cpi-rent-us-metros`.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `new-york-dance-clubs` (contract `data_sources/new-york-dance-clubs-1977-2018-2026-12-03.json`).
