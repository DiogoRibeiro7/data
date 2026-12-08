# Pioneers and followers in 21 product categories, 1948-2026

One table compiled by hand on 8 December 2026, `raw/entrants.csv`: one row per entry of a firm into a product category, 81 rows in all, each with the URLs it rests on. It was built to test a common story about markets: someone has the idea first, and a company with far more money takes it over, using the idea and the first firm's mistakes. Each category has its pioneer (the first firm to sell the product) and the followers that mattered, the ones that led later and the large firms that tried and failed.

Classic categories (first seller before 1990): instant photography, plain-paper copiers, diet cola, light beer, CT scanners, jet airliners, PC spreadsheets. Tech categories: web browsers, web search, social networks, web mapping, MP3 players, smartphones, e-readers, tablets, smart speakers, cloud infrastructure, subscription video, music streaming, team chat, online auctions.

## Codes

* `leader_year`, `lost_lead_year`: the leader is the firm with the largest share on the metric in `leader_metric`. A pioneer leads from its entry until a source reports another firm ahead.
* `exit_year`: the firm stopped selling in the category (production ended, service closed, business sold). `observed_until` is the last year a source confirms the row's status; rows still running are censored there.
* `money`: 1 if the entrant's parent had more revenue than the incumbent leader's parent in the entry year. `money_basis` says how it was set: `fortune500` (both firms on the Fortune 500 list that covers the entry year), `fortune500_one_listed` (only one of two US firms on it), `cited` (a source gives the facts, such as the entrant being a new firm), `judged` (an order-of-magnitude judgement without a cited figure) or `none` (unknown, or no incumbent). `f500_entrant` and `f500_incumbent` let a consumer recompute the Fortune 500 codes; the external record `fortune500-lists-cmusam` pins those files.
* `assets`: 1 if, at entry, the parent already owned something that reached the category's buyers: a sales or service channel to them, a default or bundled position on a platform they used, or a catalogue the product needed. Brand and cash alone do not count.
* `contested`: 1 when a year or code is uncertain; `contested_note` says what an alternative coding would be.

## Things to know before using it

* The sample is not random. Categories were chosen because their histories are well documented, and well-documented categories lean towards dramatic changes of leader. It sets out to test the story, not to estimate how often pioneers lose in general; for that, Golder and Tellis (1993) is the reference.
* Several leader years are coded from words such as "the early 1990s" or "late 1990s"; the `contested_note` gives the range.
* Where no firm led (the pioneer had already left), `incumbent_firm` is blank and so is `money`.
* Fortune 500 lists before 1995 cover industrial companies only. A US firm missing from a list is taken as smaller than the 500th firm only where it was in scope of that list.

Cite the sources given per row.

First consumer: `Medium-Blog/pioneer-follower-survival`.
