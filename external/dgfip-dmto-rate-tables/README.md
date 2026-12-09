# DGFiP rate tables for property transfer duties (DMTO)

Tables of the departmental registration duty and land publicity tax on sales of buildings, by département, published by the Direction générale des Finances publiques for notaries: the voted rate, base allowances, rate reductions and optional exemptions.

- Source: [impots.gouv.fr, Droits d'enregistrement](https://www.impots.gouv.fr/droits-denregistrement), dated PDF tables.
- Snapshot of 8 December 2026: `datasets/dgfip-dmto-rate-tables-2026-12-08` (tables applicable from 1 February 2026 and 1 May 2026, from impots.gouv.fr).
- The 2025 tables (applicable from 1 April, 1 May and 1 June 2025) are stored from the Internet Archive capture nearest to each date, because the address of the April table answered 404 on 8 December 2026 (the May and June addresses were not tried on the live host): `datasets/dgfip-dmto-rate-table-2025-04-01-archived`, `-2025-05-01-archived` and `-2025-06-01-archived`. The capture addresses are in each `metadata.yaml`.

## Rights

Licence Ouverte / Open Licence 2.0, as stated in the impots.gouv.fr legal notice. Cite DGFiP, with the table date.

## Data notes

- Article 116 of loi n° 2025-127 du 14 février 2025 (loi de finances pour 2025) allowed départements to raise the rate from 4.50% to at most 5% for deeds from 1 April 2025 to 31 March 2028. First-time buyers keep the rate in force on 31 January 2025.
- From April 2025 each table has two rate columns: the rate under article 116 (first-time buyers excluded) and the rate under article 1594 D of the CGI. The 2025 tables also give the date from which each rate applies. The 2026 tables give rates only.
- The effective date of a rise is the date of the first table that shows it. Deliberations notified by 15 April 2025 took effect on the first day of the second month after notification. Later ones followed the calendar of article 116, III, as amended by article 121 of loi n° 2026-103 du 19 février 2026.
- The state's assessment levy (2.37% of the departmental rate) and the communal additional tax come on top of the departmental rate.
- Mayotte keeps 3.80%.

## Consumer contracts

- `medium-research-lab/eu-tax-incidence`, Part 5 (French property transfer duties, 2025): the effective month of each département's rise, used to assign treatment cohorts for a staggered difference-in-differences on DVF deeds.
