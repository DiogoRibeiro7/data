# Who drew each U.S. House map, 1972-2026

One row per congressional plan in every state with five or more House seats, 1972-2026, plus Utah's 2026 plan: 165 plans in 33 states. For each plan, the elections it was used for and who controlled the drawing. Author coding, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: Ribeiro, D. (2026), *Who drew each U.S. House map, 1972-2026*, DiogoRibeiro7/data.

## File

| File | Rows | Columns | SHA-256 |
| --- | ---: | ---: | --- |
| `raw/map_drawers.csv` | 165 | 6 | `56f52a8488ecb7050c4f586f9cf8bdc71f1c921df835b2d770f987fd63496931` |

## Columns

| Column | Meaning |
| --- | --- |
| `state_po` | USPS state code |
| `first_year`, `last_year` | First and last general election the plan was used for |
| `drawer` | `R` or `D`: one party could enact the plan without the other (trifecta, or a legislature able to override a veto or not subject to one); `Court`: drawn or imposed by a court; `Commission`: independent or bipartisan commission; `Split`: divided government |
| `confidence` | `high` (90 plans), `med` (41), `low` (34, mostly 1970s and 1980s) |
| `note` | Evidence for the code: who held the governorship and legislature, the court case or the commission |

## Interpretation

- **Who could enact, not who wrote.** A plan passed by a divided government is `Split` even when one party wrote most of it; a plan drawn by a court after a deadlock is `Court` even when it started from one party's draft.
- **Mid-decade plans** (Texas 2004 and 2026, the 2025-2026 redraws, court-ordered redraws) are separate rows.
- **Low-confidence codes** are concentrated before 1992. Results that rest on them should be reported with and without them.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `house-votes-seats-gerrymandering` (contract `data_sources/us-house-map-drawers-1972-2026.json`).
