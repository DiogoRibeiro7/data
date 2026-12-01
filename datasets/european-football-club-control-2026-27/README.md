# Who controls Europe's first-division football clubs, 2026/27

One row per club for the 114 first-division clubs of the 2026/27 season in the Premier League, LaLiga, Serie A, Bundesliga, Ligue 1 and Liga Portugal: who controls the club, what kind of controller it is, the controller's nationality, the year control was taken, the route by which it was taken, multi-club links, and the source used for the row.

Author compilation: 78 rows verified against 2025-2026 sources retrieved on 1 December 2026; 36 rows rest on long-standing public record and were not re-verified on that date. Every row carries a source URL. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *Who controls Europe's first-division football clubs, 2026/27*, DiogoRibeiro7/data.

## File

| File | Rows | Columns | SHA-256 |
| --- | ---: | ---: | --- |
| `raw/clubs.csv` | 114 | 16 | `fa83ef46fc23cdf56d307a47a54919774d0f9bebd697904a26ba53448db74c5b` |

## Columns

| Column | Meaning |
| --- | --- |
| `league`, `country`, `club` | First division of 2026/27; ISO country code of the league |
| `controller` | The party that controls the club, with stakes where a source gives them |
| `controller_class` | `members` (association, 50+1 parent club, Portuguese founding club with a majority or a single-shareholder SDUQ), `dispersed` (no controlling shareholder), `private` (individual, family or company), `financial` (fund, private-equity or investment firm, or a vehicle pooling outside investors), `state` (sovereign or state-linked fund), `court` (judicial administration) |
| `controller_type` | Finer type: `members_association`, `members_50plus1`, `members_club_majority_sad`, `members_sduq`, `dispersed_shareholders`, `domestic_private`, `foreign_private`, `foreign_unidentified`, `corporate`, `fund_pe`, `investor_consortium`, `state_fund`, `court_administration` |
| `owner_country` | Nationality of the controlling person or seat of the fund manager (ISO 3166 alpha-3; England as `ENG`); several separated by `;` |
| `foreign` | `yes` if that nationality differs from the league's country |
| `control_since` | Calendar year the current controller took control; empty for members and dispersed shareholders, and empty when no source gives the year (one row: Academico de Viseu) |
| `route` | How control was taken: `purchase`, `leveraged_buyout`, `members_vote_sale`, `legacy`, `founding`, `forced_sale_sanctions`, `creditor_forced_sale`, `creditor_takeover`, `purchase_from_creditor`, `administration_sale`, `debt_to_equity`, `court_administration`, `refounded_after_bankruptcy`, `purchase_after_revitalisation_process`, or `unknown` when no source describes the transaction |
| `distress_route` | `yes` when the route passed through insolvency, a creditor or an administrator; `no` otherwise; `unknown` when `route` is `unknown` |
| `mco` | `yes` if the controller, or a minority holder named in `other_stakes`, has a stake in another professional club; `no` otherwise; `unknown` when the controller is not identified |
| `other_stakes` | Notable minority holders or rights sold to investors |
| `evidence` | `verified`: current state confirmed in a 2025-2026 source retrieved on 1 December 2026; `record`: long-standing ownership from public record, not re-verified |
| `source_url`, `note` | Source used for the row, and remarks |

## Interpretation

- **Control, not ownership.** The panel records who decides, which is not always who holds most shares: under 50+1 a German investor can hold most of the capital without control; at Manchester United the Glazer family controls the votes while INEOS runs football operations.
- **Classification choices.** Vehicles that pool money from unrelated outside investors (Fenway Sports Group, BlueCo, Black Knight, Velocity, 49ers Enterprises, investor consortia) count as `financial`. A billionaire's or family's own holding (V Sports, Friedkin, INEOS, Quantum Pacific) counts as `private`. Reasonable people can draw this line elsewhere; the counts by class move by a few clubs, the timing pattern does not.
- **Nationality is ambiguous for funds.** The seat of the fund manager is used; Exor (Juventus) is registered in the Netherlands but recorded as Italian control. With this convention, 45 of the 78 big-five clubs outside the Bundesliga have a foreign controller (53 of 96 if Liga Portugal is added), the same count as the first annual report of Italy's independent commission on football club finances (2026).
- **Distress routes are a lower bound.** Only documented cases are coded; many ordinary sales followed years of losses that the seller could no longer fund.
- **Snapshot.** Ownership changes during a season. Sevilla's sale was agreed and broken off in 2026; Malaga's judicial administration may end with a sale; Benfica's second-largest holding was being sold to a US fund.

## Personal data

The panel names natural persons only in their capacity as controlling or large shareholders of football companies (for example Claudio Lotito at Lazio or Evangelos Marinakis at Rio Ave), with the size of the holding and the nationality where a source gives them. Every such fact was already public: Portuguese sports companies must disclose qualifying holdings, and the federation publishes them; listed clubs disclose them to their market regulator; the rest come from club statements and press reports cited in `source_url`. The panel holds nothing else about these persons: no addresses, contact details, private life or financial position beyond the holding. A row can be reduced to the company or vehicle name on request.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `football-owner-of-last-resort` (contract `data_sources/european-football-club-control-2026-27.json`).
