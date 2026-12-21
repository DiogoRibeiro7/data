# Realtime Inequality: monthly US wealth distribution

## Source identity and scope

[Realtime Inequality](https://realtimeinequality.org/) publishes monthly
US distributional income and wealth estimates beginning in January 1976.
See the [methodology](https://realtimeinequality.org/methodology/),
[working paper](https://www.nber.org/papers/w30229) and
[replication package linked by the portal](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/README.md).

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

The [2022 package licence](https://github.com/thomasblanchet/real-time-inequality/blob/afb59b6310edd3a4086691db4039f48ac9c53b65/LICENSE.txt)
specifies CC BY 4.0 for databases and tables, and modified BSD for
software. The [replication README](https://github.com/thomasblanchet/real-time-inequality)
documents source-specific restrictions, including IRS and IPUMS inputs.
The [website export review](#website-export-review) distinguishes this
package from the verified November 2026 snapshot. Keep redistribution
unresolved. Do not mirror synthetic microfiles or restricted inputs.

## Website export review

### October 2026 replication code

On 21 December 2026 the [methodology page without www](https://realtimeinequality.org/methodology/)
linked to `leonmouillet/real-time-inequality`. We reviewed
[commit 977f219](https://github.com/leonmouillet/real-time-inequality/commit/977f2192adf28f5bd75c3e507b8705b664bbf54f)
from 29 October. This is a closer match to the [archived release](capture-2026-12-12/structural-receipt.json)
than the 2022 code reviewed below.

| Archived object | Evidence in the newer code |
| --- | --- |
| `online-database.json` | [Main groups](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-online-database.do#L42-L114) and [wealth-only bands](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-online-database.do#L301-L354) account for all 16 labels. The payload builder [writes records under data](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-website-payload.py#L107-L113). |
| `online-database-popul-deflator.json` | The [companion export](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-online-database.do#L446-L457) contains year, month, three population totals and the deflator. [Both CSVs become JSON](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-website-payload.py#L240-L249). |
| `metadata.json` | The [writer](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-website-payload.py#L270-L275) supplies the reference date, generation date and update ID. |

The [saved configuration](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/00-setup.do#L33-L47)
ends in June 2026. The preserved release ends in September and was
generated on 25 November. The [builder checks the last month](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-website-payload.py#L87-L103).
The checked-in settings therefore cannot reproduce this release as they
stand. The [package licence](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/LICENSE.txt#L1-L11)
identifies CC BY 4.0 for databases and tables. We have no release record
tying these three hashes to that commit, configuration and licence.
Keep the file-specific reuse decision open.

### Why population checks can differ from wealth checks

The [wealth tabulation](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-tabulate-wealth.do#L124-L135)
and [income tabulations](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-tabulate-income.do#L89-L99)
assign whole weighted records to cells by the midpoint of each record's
rank interval. A record spanning a cutoff can make the cell population
differ from a nominal percentile fraction. Different rankings can put
different records at the cutoff.

The [group calculation](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-online-database.do#L64-L92)
forms each concept's aggregate using its own population. Only later does
the [reshape](https://github.com/leonmouillet/real-time-inequality/blob/977f2192adf28f5bd75c3e507b8705b664bbf54f/programs/03-build-online-database.do#L310-L348)
average `pop` across the available concepts for the same group, unit and
month. For a complete shared group this averages four income counts
and one wealth count. The two children of the top 0.001% group are
wealth-only. Their counts sum to the parent's **wealth** count, while
its exported count can differ.

For example, suppose a synthetic parent has a wealth count of 100 and
four income counts of 105. The exported mean is 104. Wealth-only child
counts of 90 and 10 add to 100. The population residual is four even
when the children's wealth adds exactly to the parent's wealth. At the
top 0.01% split both children and the parent share the same five concepts,
so averaging preserves an additive partition when each concept adds up.

This mechanism predicts the location of the [recorded partition failures](capture-2026-12-12/wealth-population-diagnostics-receipt.json).
It cannot establish their exact magnitudes or frequencies without the
pre-reshape counts for the archived build. Retain the original diagnostics
and thresholds. Never use the shared count to reweight aggregate wealth
or infer verified wealth-group membership.

### Earlier package review

On 18 December 2026 we followed the [portal methodology](https://www.realtimeinequality.org/methodology/)
to the authors' [replication package](https://github.com/thomasblanchet/real-time-inequality/blob/afb59b6310edd3a4086691db4039f48ac9c53b65/README.md#L324).
Its [licence](https://github.com/thomasblanchet/real-time-inequality/blob/afb59b6310edd3a4086691db4039f48ac9c53b65/LICENSE.txt#L1-L11)
assigns CC BY 4.0 to databases and tables and modified BSD to software.
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) allows commercial
reuse of covered material subject to its conditions, including credit,
a licence link and an indication of changes.

The 2022 [export script](https://github.com/thomasblanchet/real-time-inequality/blob/afb59b6310edd3a4086691db4039f48ac9c53b65/programs/03-build-online-database.do#L82-L161)
names nine groups plus the total and writes two CSV files. The [November
2026 release](capture-2026-12-12/structural-receipt.json) has 16 groups
and the [contract](../../acquisitions/contracts/realtime-inequality-us-wealth.json)
pins three JSON files. The script has no corresponding metadata export.
The CSV and JSON files share two filename stems. The format change alone
cannot establish licence scope. The review found no release notice
extending the package terms to those three files.

The script also assigns fixed fractions of total population to the groups
it defines. Its grouping stops at the top 0.01%. It cannot explain the
2026 partition discrepancies at the top 0.001%. Keep the [population
diagnostics](capture-2026-12-12/wealth-population-diagnostics-receipt.json)
in force and use the [file review](../../private-backups/README.md#us-wealth-file-review)
when assessing proposed outputs.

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

## Verified structural review and accounting validation

[Structural run 48970193762](https://github.com/DiogoRibeiro7/data/actions/runs/48970193762)
verified the three exact source pins. Its receipt (SHA-256
`31ed91cc784e0d3b5ead5c6ae636e118bca4243aec7c013449191e30da44b502`)
reports 29,232 records, 609 months, 16 groups and three unit codes
(adult_equal_split, adult_households, working_age_equal_split), with
no missing or nonnumeric wealth, repeated keys or invalid periods.
All three units have 609 paired total/top 0.01% months.
The separate population and deflator file contains 609 records;
the release metadata reports reference date 2026-09-01 and generation
date 2026-11-25.

The [provider methodology](https://realtimeinequality.org/methodology/)
defines net household wealth (assets less debts, including funded
pensions; excluding vehicles and unfunded pensions), and distinguishes
adults 20+, working-age adults and tax-defined households. The 2022
export program computes grouped totals, but current field semantics
must be tested rather than inherited from the earlier vintage.

The [wealth-accounting workflow](../../.github/workflows/validate-realtime-inequality-wealth.yml)
checks the full grid, population fractions, nested population identities,
deflator consistency, and all seven nested wealth accounting identities
for every month and unit. It tests the aggregate-value and population-weighted
mean interpretations separately. The predeclared relative tolerance is
1e-6; absolute allowances account for rounding at source. Only an unambiguous
accounting result with no population or deflator diagnostics permits two
rounded annual chart benchmarks, comparing mean monthly shares, ratio of
annual sums, and December shares. It never silently selects the chart's
population or annual aggregation convention. The historical splice and
causal interpretation remain outside this check.

The receipt contains diagnostic counts and two rounded annual benchmark
summaries per unit, not raw source observations. A successful CI run is
not an economic verification unless the receipt's accounting flag is true.
For a private R2 restore, supply `--source-dir`; no credentials are used
by PR jobs. Public redistribution remains unresolved.

## Aggregate wealth accounting result and population diagnostics

The [accounting run 48982143118](https://github.com/DiogoRibeiro7/data/actions/runs/48982143118)
produced the [original receipt](capture-2026-12-12/wealth-accounting-receipt.json)
(SHA-256 `92c774e05d0adebcebf817236e740600e56ea18b917f858774ccb9d6c74c906f`).
For each of three population definitions, all 4,263 aggregate wealth
identities passed and none passed under the mean-wealth interpretation.
The combined validation gate remained false: 19,269 group-population
fraction checks and 538 population partition checks failed. The
total-population and deflator checks did not report discrepancies.
No annual benchmarks were emitted in that run.

The next accounting review retains the same tolerances and the strict
combined flag. It profiles discrepancies by unit, group and direction,
and by partition parent. It distinguishes a conditional arithmetic
comparison of the publisher-labelled group's aggregate wealth to the
same month's total from a fully validated percentile interpretation.
The conditional calculation uses no group-population weights. It is
blocked by any non-population-only diagnostic, ambiguous wealth
encoding or failed wealth identity. No nominal percentile counts are
substituted, no source values are corrected and no per-person wealth
measure is approved. A label match does not establish that the group
membership or weighting is correct. The original chart specifies an
annual average and refers to adults; compare the adult equal-split
mean of monthly shares first, retaining other conventions as
sensitivity checks, not as alternatives to select for best fit.

The three exact files have already been privately preserved
([backup run 48969873326](https://github.com/DiogoRibeiro7/data/actions/runs/48969873326)).
Use the existing private restoration contract, not live upstream
downloads, for reproducible downstream research. All licences,
publication restrictions and the unresolved historical splice remain
unchanged.

## Final acquisition review (12 December 2026)

The [structural receipt](capture-2026-12-12/structural-receipt.json)
and [population-diagnostic receipt](capture-2026-12-12/wealth-population-diagnostics-receipt.json)
preserve the exact output from runs [48970193762](https://github.com/DiogoRibeiro7/data/actions/runs/48970193762)
and [49001195273](https://github.com/DiogoRibeiro7/data/actions/runs/49001195273).
The latter confirms all 12,789 wealth accounting identities under aggregate
encoding and no successful identities under the mean-wealth interpretation.

The population discrepancies remain unresolved: 19,269 fraction mismatches
and 538 partition mismatches. All partition mismatches occur at the
Top 0.001% parent: 175 for adult equal-split, 163 for households and 200
for working-age equal-split. Counts alone do not measure error magnitude
or establish its cause. No tolerance or source observation was changed.

### Conditional chart reproduction

Arithmetic mean of monthly publisher-labelled top 0.01% wealth shares:

| Population definition | 1978 (%) | 2025 (%) |
| --- | ---: | ---: |
| Adult equal-split | 2.5 | 12.1 |
| Households | 2.6 | 12.7 |
| Working-age equal-split | 2.7 | 12.4 |

Adult equal-split matches both chart annotations at one decimal place,
consistent with its adult population description and annual-average
convention. The ratio of annual sums also rounds to 2.5 and 12.1;
December-only gives 2.5 and 12.5. Matching rounded benchmarks does not
uniquely identify the annual calculation or prove the percentile
membership, historical splice, or exact vintage of the entire chart.

The strict combined accounting flag and population flag remain false;
the aggregate-share arithmetic flag is true. Per-person measures and
verified percentile membership are not approved.

### Storage disposition

All three source families and five files are pinned and stored in private R2.
See the [restoration guide](../../private-backups/README.md#us-wealth-research-snapshots).
The storage scope of issue #427 is complete. Public redistribution rights
remain unresolved, and the original historical WID/Saez–Zucman splice is
unverified. Do not replace source pins, create a canonical public dataset,
publish through an API, or claim active consumers until independently
authorised and evidenced.
