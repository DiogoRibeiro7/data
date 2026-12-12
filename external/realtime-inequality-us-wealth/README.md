# Realtime Inequality: monthly US wealth distribution

## Source identity and scope

[Realtime Inequality](https://realtimeinequality.org/) publishes monthly
US distributional income and wealth estimates beginning in January 1976.
See the [methodology](https://realtimeinequality.org/methodology/),
[working paper](https://www.nber.org/papers/w30229) and
[2022 replication package](https://github.com/thomasblanchet/real-time-inequality).

The portal offers group, population, wealth-definition and frequency
options. Preserve their original dimensions, including any total group,
top percentiles and other available rank groups. Do not sum overlapping
percentile groups. If an export contains group mean wealth and group
population, a share must be calculated using corresponding group and
total aggregates for the same date, unit and wealth concept; confirm
the definitions before computing the ratio.

Use historical monthly estimates, not the current-day projected series.
The site reported monthly estimates through September 2026 (update
25 November 2026) in the review on 11 December 2026. This does not pin
any export or establish its actual contents.

## Reuse decision

The [replication licence](https://github.com/thomasblanchet/real-time-inequality/blob/main/LICENSE.txt)
specifies CC BY 4.0 for databases and tables, and modified BSD for
software. The [replication README](https://github.com/thomasblanchet/real-time-inequality)
documents source-specific restrictions, including IRS and IPUMS inputs.
The exact current aggregate export and its licence scope still need
verification. Keep redistribution unresolved pending review. Do not
mirror the underlying synthetic microfiles or any restricted inputs.

## Acquisition and validation

- Identify the provider's actual aggregate download endpoint and parameters
  using the official download control. Save the original export with release
  label, byte size and SHA-256 only after the reuse/storage decision.
- Check time, group, unit, metric, unique keys, units and missingness.
- Distinguish release date, retrieval date and observation date.
- Reproduce 1978 and 2025 chart values from annual averages only after
  confirming the population and annual aggregation convention. Compare
  overlapping estimates with the separate Saez–Zucman/WID series.

See proposal [#427](https://github.com/DiogoRibeiro7/data/issues/427).
No active consumer or canonical snapshot is declared.

## Aggregate endpoint evidence (12 December 2026)

The pinned [2022 export program](https://github.com/thomasblanchet/real-time-inequality/blob/afb59b6310edd3a4086691db4039f48ac9c53b65/programs/03-build-online-database.do)
writes an aggregate online-database.csv with year, month, unit, group,
population, deflator and wealth among its fields; it also writes a separate
population/deflator export. The generated website directory is excluded
from that replication repository. This is a schema clue, not proof
that the current website uses the same files or format.

The current [portal](https://realtimeinequality.org/) advertises monthly
data through September 2026, updated 25 November 2026, and a separate
current-day wealth projection. The new
[capture workflow](../../.github/workflows/capture-realtime-inequality.yml)
loads the official public page and identifies data responses used by the
browser, without guessing a direct download URL. Its receipt records
observed release labels, public URL paths (queries omitted), checksums,
sizes and structural summaries. It runs without credentials, stores no
source observations, and does not request the microdata archive.

A receipt is not a storage approval: candidates still need to be identified
as aggregate historical estimates rather than projections, re-fetched
against their checksums, and checked for terms, population and wealth
definitions. If the schema changed or a query is necessary, review the
actual response and route before creating a pinned contract.

## Pinned aggregate release and private preservation (12 December 2026)

[Capture run 48956275908](https://github.com/DiogoRibeiro7/data/actions/runs/48956275908) succeeded.
The [original capture receipt](capture-2026-12-12/receipt.json)
identifies six JSON resources, including the public historical database,
population/deflator file, release metadata, separate labour data and
current-day wealth projection.

The selected [acquisition contract](../../acquisitions/contracts/realtime-inequality-us-wealth.json)
pins only three resources:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| raw/online-database.json | 12839211 | `6d07445f942b696135ac9d66c8a0c0b892a093fb8aefc9fc4b48b4ee34d2d60a` |
| raw/online-database-popul-deflator.json | 90002 | `988a4f25a8d46ae6dd90864324f86617773a4c3fe856de57fd6070913e722476` |
| raw/metadata.json | 108 | `e13ca01295a6359ba6822621e9bfd65b494470ea48dd4a234919d52d0c0ecf8c` |

The release label is monthly data through September 2026, updated
25 November 2026. The HTTP responses were captured on 12 December
2026. The receipt confirms exact payload identities and top-level
JSON keys; it does not yet verify the nested JSON schema, actual
first/last observation, wealth units or top-percentile coverage.
The false aggregate-schema flag is a limitation of the CSV-oriented
capture classifier, not proof that the JSON lacks wealth data.

The separate projection, labour database and methodology page payload
are excluded from the preservation request. The main database may
contain aggregate income series alongside wealth; preserve its original
bytes rather than modifying the upstream source. No microdata is requested.

Private R2 preservation is requested using the existing checksum-gated
backup workflow, pending confirmation of the upload. The public registry
contains only evidence and contracts; file-specific redistribution
permission remains unresolved. Do not expose these bytes through the
canonical mirror or public API. Next, inspect the nested JSON schema
and release metadata, validate group/date/unit keys and wealth
definitions, and independently reproduce the historical chart.

## Pinned JSON structural review

The [inspection workflow](../../.github/workflows/inspect-realtime-inequality-snapshot.yml)
uses the existing immutable acquisition contract, verifies all three
file lengths and SHA-256 hashes, rejects redirects and duplicate JSON
keys, and reports nested field names, types and array dimensions.
For recognized tabular encodings, the review reports candidate date/unit/group
keys, missing and nonnumeric wealth, and paired total/top 0.01% monthly
coverage against January 1976 through September 2026 (609 months).
Net wealth may be negative; this is not automatically an error.

Unknown layouts are explicitly labelled schema-mapping-required. A
successful run means identity and structural review completed, not
that the economic definitions or candidate grain have been validated.
Do not calculate wealth shares or combine vintage series until the
actual schema and total-versus-mean wealth definitions are confirmed.

The PR workflow uses only the pinned public upstream URLs, has no
secrets, and retains only a metadata receipt. If the live source has
changed, it fails rather than substituting a later vintage. For the
same inspection on a private R2 restore, run the script with
`--source-dir <restored-folder> --output <receipt-folder>`.
No raw observations, shares or source payloads are published.
