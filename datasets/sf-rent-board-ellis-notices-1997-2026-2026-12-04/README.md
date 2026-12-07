# San Francisco Ellis Act eviction notices, 1997-98 to 2025-26

Ellis Act eviction notices filed with the San Francisco Rent Board, one row per Rent Board year (March to February). The Ellis Act lets an owner evict every tenant of a building to take its units off the rental market, so the count follows how much it is worth to empty a rent-controlled building.

## File

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/sf_eviction_notices_1997_2026.csv` | 29 | 10 | Rent Board year, Ellis notices, owner move-in, no-fault and total notices where available, source kind, source URL, note |

SHA-256 checksums are in `metadata.yaml`.

## Sources

- 1997-98 to 2012-13: Exhibit 4 of the [Budget and Legislative Analyst memo of 30 October 2013](https://sfbos.org/sites/default/files/FileCenter/Documents/47040-BLA%20Displacement%20103013.pdf), source San Francisco Rent Board. The row and column totals of the exhibit were checked against the transcription.
- 2013-14 and 2014-15: news reports citing the Rent Board annual reports (Mission Local, 20 April 2015, and KCBS, 24 March 2014). 2013-14 is marked `derived`.
- 2015-16 onwards: the [Rent Board annual eviction reports](https://www.sf.gov/information/rent-board-annual-eviction-reports). 2017-18 and 2018-19 could not be read and are left blank.

## Interpretation

- A notice is filed per unit, and one notice can displace several tenants. Buyouts, which became common in the 2010s, are not eviction notices and are not counted.
- The BLA totals exclude notices without a stated just cause and are slightly below the totals in the Rent Board special report *Twenty Years of Rent Board Annual Reports on Eviction Notices 1997-2017*.
- A Rent Board year is labelled by its start and end year. The 1999-2000 year, for instance, runs from March 1999 to February 2000.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `san-francisco-dance-floor` (contract `data_sources/sf-rent-board-ellis-notices-1997-2026-2026-12-04.json`).
