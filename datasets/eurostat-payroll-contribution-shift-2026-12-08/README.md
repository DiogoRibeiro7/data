# Eurostat: labour cost index by component, labour cost levels and minimum wages, EU-27

Canonical snapshot of three Eurostat API responses for measuring who bore the
moves of social contributions from employers to employees in Romania (1 January
2018) and Lithuania (1 January 2019).

## Why this dataset is canonical

`DiogoRibeiro7/medium-research-lab` (study `economics/eu-tax-incidence`, Part 1)
needs these series to reproduce its estimates exactly. No registry snapshot
holds the labour cost index or labour cost levels. Eurostat's dissemination API
serves only the current vintage of each dataset, so a query cannot be pinned
the way a Git commit can. The registry keeps the responses byte for byte, with
checksums, so downstream output does not change when Eurostat revises a table.

## Upstream identity

- Publisher: Eurostat (European Commission)
- Service: dissemination API, JSON-stat 2.0
  (`https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data`)
- Retrieved: **2026-12-08T20:56:21Z** to **2026-12-08T20:56:23Z** with
  `scripts/acquire_eurostat_payroll_contribution_shift.py`
- `raw/manifest.json` records the exact URL, size, SHA-256, upstream `updated`
  stamp and retrieval time of every file.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/lc_lci_r2_q.json` | 1,186,712 | `45ebb92345492917b5f07be84b5d477c3efdb9adfb69a263744dc0783f69d44e` |
| `raw/lc_lci_lev.json` | 339,540 | `34d4d9d30da484742c4ef406adea28b56560648c5719ff2c309b23a4912fe9ef` |
| `raw/earn_mw_cur.json` | 23,994 | `66dfac601505a80a24b10d7ecf2ff0ea86d658bcbb2e9973a4ee18aaa7764564` |
| `raw/manifest.json` | | `17e2119f7487df3bcc2e026fefb6c1f7db0b02970fc548963251acc9b53acd00` |

What each file holds:

- `lc_lci_r2_q.json`: labour cost index, quarterly, 2020 = 100, seasonally and
  calendar adjusted, for total labour cost (`D1_D4_MD5`), wages and salaries
  (`D11`) and other labour costs (`D12_D4_MD5`), business economy (`B-N`) and
  NACE sections B to N, 27 member states, 2010-Q1 onward (upstream updated
  2026-11-19).
- `lc_lci_lev.json`: labour cost levels per hour in euros and national currency,
  same components plus the share of non-wage costs (`D2-D4_MD5_RAT`, %), same
  activities and countries, all available years (upstream updated 2026-04-23).
- `earn_mw_cur.json`: monthly statutory minimum wages, half-yearly, national
  currency and euros, 2010-S1 onward (upstream updated 2026-07-31).

## Known limits

- Eurostat flags a break (`b`) in wages and salaries and in other labour costs,
  but not in total labour cost, for Romania in 2018-Q1 and for Lithuania in
  each quarter of 2019. These are the reforms under study, not errors.
- Malta's quarterly index starts in 2010-Q4. Belgium's latest quarter is
  earlier than the other member states'.
- Recent quarters are provisional (`p`) for some countries and will be revised
  upstream; this snapshot keeps the values as retrieved.
- Member states without a statutory minimum wage are absent from `earn_mw_cur`.

## Reading the files

They are JSON-stat 2.0 documents. Observations sit in a flat `value` object
keyed by the row-major position over the dimensions in `id`, with sizes in
`size`. Missing observations are absent. Status flags are in `status`, keyed
the same way.

## Licence and attribution

Eurostat data may be reused free of charge for commercial and non-commercial
purposes, with acknowledgement of the source, under the Commission's reuse
policy (Decision 2011/833/EU), subject to the exceptions in Eurostat's
copyright notice. Use the attribution:

> Source: Eurostat.

The canonical metadata records `redistribution: allowed`.
