# U.S. House elections of 3 November 2026: statewide vote and seats

One row per state for the 37 states with three or more House seats: the Democratic and Republican statewide House vote and the seats each party won. Two snapshots taken during the count:

| File | Rows | Columns | SHA-256 | Use |
| --- | ---: | ---: | --- | --- |
| `raw/statewide_2026-12-15.csv` | 37 | 10 | `bf0c2e8ba7700fcdf0b31a2513d5941c5682508ad65a51dc71bb11b623dbe01c` | final count; use this |
| `raw/national_2026-12-15.csv` | 1 | 6 | `b2d6aff4486f89b25a10188d0f76f498ea8732853d12d506da37e0e88be08173` | national vote, all 50 states (99.5% declared on 5 December) |
| `raw/statewide_2026-11-17_unofficial.csv` | 37 | 8 | `44a775892be1fdb5437cb5ffacf4f31d60f59602c11bb80a1230437621742e91` | unofficial count, kept for provenance |

Hand transcription of the infobox of each state's Wikipedia page "2026 United States House of Representatives elections in *State*", and of the nationwide table of the page "2026 United States House of Representatives elections" (sourced there to The Green Papers). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *U.S. House elections of 3 November 2026: statewide two-party vote and seats, 37 states*, DiogoRibeiro7/data.

## Columns

| Column | Meaning |
| --- | --- |
| `state_po` | USPS state code |
| `dem_votes`, `rep_votes` | Statewide House votes for Democratic and Republican candidates; fusion lines are summed by party |
| `dem_seats`, `rep_seats`, `other_seats` | Seats won |
| `pending_seats` | Seats not yet decided (two Louisiana runoffs in the 17 November file; none on 15 December) |
| `certification` | 15 December file only: what was checked about the state's count, with date and source, or `not checked` |
| `source`, `note` | 15 December file only: page transcribed and remarks |

## What was checked

- **Texas**: the totals equal the sum of the Secretary of State's county-by-county canvass, as published in the `openelections-data-tx` repository (`2026/20261103__tx__general__county.csv`, commit `b04b739`), once the TX-12 Democrat, whose rows carry no party label there, is counted as a Democrat.
- **Certification dates** found in official or press sources: California 11 December (Secretary of State), Utah 23 November (State Board of Canvassers), Georgia 20 November (Secretary of State), South Carolina 11 November after recounts, Tennessee (all contests except governor, reported 11 December), Florida (statutory date 17 November), Oklahoma (state and federal results set for 10 November).
- **Not checked**: the other 29 states. Their figures are what the Wikipedia pages showed on 15 December, after most states had certified; where a page's infobox and its statewide table disagree (North Carolina, Missouri) the infobox was used and the difference is noted.

## Known differences from 17 November

The 15 December file changes no seat count. It corrects three errors of the unofficial snapshot: South Carolina's Democratic total had been copied from Missouri's row (49.4% instead of 48.7% of the two-party vote), Maryland's totals exceeded the ballots cast on the state's Question 3, and Washington, New Mexico and Oregon had no vote totals. Late counting moved California (83% counted on 17 November), New York, Utah, New Jersey and Massachusetts by 0.2 to 1.5 points of the two-party vote.

## Interpretation

- **Louisiana** elected its House members in an open primary on 3 November with December runoffs. The votes are the 3 November round summed by party; the seats include the two Republican runoff wins of 12 December.
- **California and Washington** use top-two primaries, so a district with two candidates of one party adds votes to one party only. Statewide shares there mix contested and one-party districts.
- **Uncontested seats** add no votes to the losing party. The statewide two-party share is the vote as cast, not an estimate of support.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `house-votes-seats-gerrymandering` (contract `data_sources/us-house-2026-statewide-results.json`).
