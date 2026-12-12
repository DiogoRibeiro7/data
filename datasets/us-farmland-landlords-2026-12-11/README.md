# US: who owns rented-out farmland, national totals of the 2014 and 2024 landlord surveys, retrieved 11 December 2026

National rows of the USDA NASS Tenure, Ownership, and Transition of Agricultural Land survey (TOTAL) broken down by landlord: acres, value, debt, rent, how the land was acquired, planned transfers, and ownership type. Extracted unchanged from the Quick Stats bulk file. Published totals only.

## Upstream identity

- Publisher: USDA National Agricultural Statistics Service
- Retrieved: **2026-12-11** with `python scripts/acquire_farmland_aggregates.py us-landlords --output <folder>`

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `derived/nass_total_landlords_national.tsv` | 1,396,501 | `358310ad8469f83e49a86324089feaf459c5a4f212d6a54f7609f6aa2628f87f` |
| `raw/manifest.json` | 502 | `66bb6e5d6d6ecb4e7ddf852b11841ca47d9eeae5318fe62c8c2866f72c17375d` |

## Known limits

- Ownership type and principal landlord data are not comparable between 2014 and 2024 (NASS survey FAQ).
- Ownership types cover non-operating landlords only. Land owned by an operating farm business is outside them.
- `LEGAL ENTITY-NON FAMILY & OTHER` is one published category. It is not a count of investors or funds.
- Estimates carry a coefficient of variation in `CV_%`; some exceed 30%. Suppressed values stay as (D).
- The bulk file is not stored; the manifest records its size and SHA-256. USDA replaces the dated file regularly.

## Licence and attribution

US Government work, public domain (17 U.S.C. 105): <https://www.law.cornell.edu/uscode/text/17/105>. Cite USDA NASS as the source.
