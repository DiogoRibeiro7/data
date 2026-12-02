# Techno heritage in Detroit and Berlin

Five small tables compiled by hand on 2 December 2026 for an essay on how Berlin came to hold the heritage of techno, a music made in Detroit. Every row carries the URL of the source used. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *Techno heritage in Detroit and Berlin: tourism, club economics, the Love Parade, Movement and public recognition*, DiogoRibeiro7/data.

## Files

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/berlin_tourism_1996_2025.csv` | 12 | 5 | Berlin guests, overnight stays and share of guests from abroad, 1996, 2006 and 2016-2025 |
| `raw/berlin_club_culture_studies.csv` | 17 | 7 | Headline figures of Club Culture Berlin 2019 and Clubkultur Berlin 2026, one figure per row |
| `raw/love_parade_attendance.csv` | 22 | 6 | Love Parade attendance as listed, city and motto, 1989-2010 |
| `raw/movement_detroit_figures.csv` | 6 | 7 | Movement festival attendance, line-up size and the organisers' economic estimate |
| `raw/recognition_timeline.csv` | 17 | 11 | Public acts that recognised or funded techno in Germany/Berlin and in Detroit, 2005-2026 |

SHA-256 checksums are in `metadata.yaml`.

## Interpretation

- **Berlin tourism** is the series the Senate tabulates on its "Tourismus in Zahlen" page (source: Amt für Statistik Berlin-Brandenburg). The page gives 1996 and 2006, then every year from 2016; the gaps are the page's, not missing rows. The 2018 share of guests from abroad (45.9%) is printed as such and is out of line with 2017 and 2019; it is kept as published.
- **Club Culture Berlin 2019** reports figures for 2017, the year of its turnover data and of the 12.97 million Berlin guests it divides by. Press coverage at the time dated the three million club tourists to 2018. The study gives 3.0 million club tourists, 2.4 days and EUR 205 a day; their product, EUR 1.476 billion, matches the EUR 1.48 billion total it prints. Organiser turnover (EUR 168 million) is gross and mostly drinks.
- **Clubkultur Berlin 2026** is a survey of 102 complete questionnaires. The shares are of respondents, not of all clubs.
- **Love Parade** figures are mostly organisers' numbers for a free event without gates. Use them as orders of magnitude. The 2006 Berlin figure is disputed in the source itself; 2010 is the organisers' figure against a police estimate of about 400,000.
- **Movement** attendance comes from press reports, one with no named source. The USD 20 million a year is the organisers' estimate, repeated by the press, with no published method. Weekend attendance counts a person once for each day attended.
- **Recognition timeline** is a documented list, not a census. `binding_or_monetary` is the author's coding: `yes` when a court ruling changed a tax rate or a public body committed money, `no` for proclamations, honours, studies, exhibitions, non-binding resolutions and the heritage listing (which opens doors to funding but transfers nothing itself). The 2020 Berlin emergency grants were open to private cultural businesses in general, clubs included. A Detroit act with money attached that is missing here would change the comparison, and corrections are welcome.

## Related data

Detroit's census population 1950-2020 is not repeated here. It is in `datasets/house-techno-origins-and-earnings-2026-12-01/raw/city_population.csv` (registry commit `7efa16952c5072bca830baab1becd8bfaaba3221`, after the source-URL corrections of PR #329), which the companion reuses at that pinned commit.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `detroit-berlin-techno-heritage` (contract `data_sources/detroit-berlin-techno-heritage-2026-12-02.json`).
