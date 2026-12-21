# Private backups of restricted sources

Each file here asks the workflow [`r2-restricted-backup.yml`](../.github/workflows/r2-restricted-backup.yml)
to keep a private copy of one source whose licence does not allow storing its bytes in this public
repository. The files listed in the consumer contract are downloaded, checked against their pinned
SHA-256 and stored only in the private R2 bucket, under `restricted/sha256/<hash>`, with a manifest at
`restricted/manifests/<external record>.json`. Nothing is committed here and nothing is published. Uploads stop at an 8 GB cap on the
bucket, so it stays inside Cloudflare's free tier, and a file past the cap is reported and not
downloaded.

The copies exist so the owner can still reproduce an article if an upstream file changes or
disappears. To restore one source on your own machine, with the four R2 variables in the environment:

```sh
python scripts/backup_restricted_to_r2.py --restore roses-wolf-regional-gdp-v7 --to restored
```

Current backups:

- `freddie-mac-pmms-fred`: FRED's MORTGAGE30US download (Freddie Mac PMMS), read by Medium-Blog/rent-or-buy-us.
- `roses-wolf-regional-gdp-v7`: the Rosés-Wolf v7 workbook and shapefile, read by Medium-Blog/europe-industrial-regions.
- `miller-2008-suffrage-mortality-finance`: two Stata files of Miller (2008), read by Medium-Blog/suffrage-public-health.
- `low-carbon-london-smart-meters`: the Low Carbon London readings archive (801.7 MB, too large for this repository) and price schedule, read by Medium-Blog/dynamic-pricing-london.
- `lbnl-tracking-the-sun`: the Tracking the Sun public data file of 28 July 2026 (252.3 MB, too large for this repository), read by Medium-Blog/rooftop-solar-diffusion.
- `nosql-labs-*` (15 records): the datasets that left DiogoRibeiro7/nosql-databases-labs in December 2026 because no lab used them (146 files, 373.7 MB), read from data-platform-lab's `configs/nosql-teaching-datasets-sources.json` with one `paths` prefix per course folder. Fourteen have no recorded licence, and `nosql-labs-medical-database` is MIT but has no consumer yet.
- `ec-ameco-vintages-2011-2021`: the 17 AMECO vintages from spring 2011 to autumn 2021 (97.8 MB, too large for this repository), read by Medium-Blog/portugal-realtime-output-gap and Medium-Blog/spending-line-multipliers.
- `nyserda-large-scale-renewables`: NYSERDA's export of the large-scale renewable contracts (data through 30 September 2026), read by Medium-Blog/wind-auctions-winners-curse, until the OPEN-NY Terms of Use are checked.

## US wealth research snapshots

The three source-specific acquisition contracts from [issue #427](https://github.com/DiogoRibeiro7/data/issues/427)
are preserved as private research backups, not canonical public datasets.

| External record | Files | Bytes | Successful backup |
| --- | ---: | ---: | --- |
| [Saez–Zucman 2016](../external/saez-zucman-us-wealth-2016/README.md) | 1 | 334,847 | [48950223571](https://github.com/DiogoRibeiro7/data/actions/runs/48950223571) |
| [DINA February 2022](../external/piketty-saez-zucman-us-dina-2022/README.md) | 1 | 5,166,777 | [48950223571](https://github.com/DiogoRibeiro7/data/actions/runs/48950223571) |
| [Realtime Inequality November 2026](../external/realtime-inequality-us-wealth/README.md) | 3 | 12,929,321 | [48969873326](https://github.com/DiogoRibeiro7/data/actions/runs/48969873326) |
| Total | 5 | 18,430,945 | |

Restore each source to a separate private folder outside the repository,
using the existing R2 environment variables and restore command:

```sh
python scripts/backup_restricted_to_r2.py --restore saez-zucman-us-wealth-2016 --to ../private-research-data/saez-zucman-us-wealth-2016
python scripts/backup_restricted_to_r2.py --restore piketty-saez-zucman-us-dina-2022 --to ../private-research-data/piketty-saez-zucman-us-dina-2022
python scripts/backup_restricted_to_r2.py --restore realtime-inequality-us-wealth --to ../private-research-data/realtime-inequality-us-wealth
```

The existing restore implementation verifies each restored object's SHA-256
against the private manifest. Realtime Inequality can additionally be checked
against the committed acquisition contract without contacting its upstream
website:

```sh
python scripts/inspect_realtime_inequality_snapshot.py --source-dir ../private-research-data/realtime-inequality-us-wealth --output ../private-research-data/wealth-structure
python scripts/validate_realtime_inequality_wealth.py --source-dir ../private-research-data/realtime-inequality-us-wealth --output ../private-research-data/wealth-accounting
```

The November 2026 release has verified aggregate wealth arithmetic and
complete monthly coverage. It retains unresolved group-population checks.
Use the validation receipt and conditional interpretation documented in
the external source README. The historical workbooks are byte-pinned,
not validated as a single harmonised series. Do not silently splice them.

### US wealth file review

On 17 December 2026 the [annual comparison](https://github.com/DiogoRibeiro7/medium-research-lab/blob/fa9038e02d4ed91cdbdf24f3e06430d01e328475/studies/economics/comparative-gilded-age/parts/us-wealth-concentration/historical-benchmark-review.md#annual-comparison-results)
verified all five files against the [pinned contracts](https://github.com/DiogoRibeiro7/data/tree/0c031cc2187ab8fabf7a99f80481d8bef3949d63/acquisitions/contracts)
and reproduced the private report byte for byte. This records a research
use of the backups. It creates no canonical consumer contract.

The [21 December code review](../external/realtime-inequality-us-wealth/README.md#october-2026-replication-code)
identified a writer for all three JSON filenames. Its saved end month
predates the archived release. Redistribution remains unresolved for
each file below.

| Archived file | Role in the comparison | Evidence still needed for redistribution |
| --- | --- | --- |
| [SaezZucman2015MainData.xlsx](../external/saez-zucman-us-wealth-2016/README.md) | Historical shares for family tax units | Terms that explicitly include the main workbook. |
| [PSZ2022AppendixTablesII(Distrib).xlsx](../external/piketty-saez-zucman-us-dina-2022/README.md) | Wealth-ranked shares for equal-split adults | Terms covering the February 2022 distributional workbook. |
| [online-database.json](../external/realtime-inequality-us-wealth/README.md#website-export-review) | Monthly group and national wealth totals | Terms that cover the November 2026 JSON export with 16 groups. |
| [online-database-popul-deflator.json](../external/realtime-inequality-us-wealth/README.md#website-export-review) | Verified with the release. No population multiplier or deflation applied. | Coverage of this companion file in the release terms. |
| [metadata.json](../external/realtime-inequality-us-wealth/README.md#website-export-review) | Release identification only | A notice covering this metadata file or the full release. |

Keep the files and derived private tables out of Git, the canonical mirror
and the public API. This review authorises no redistribution or new
downstream consumer contract. For a proposed figure or numerical summary,
the [study's publication policy](https://github.com/DiogoRibeiro7/medium-research-lab/blob/fa9038e02d4ed91cdbdf24f3e06430d01e328475/studies/economics/comparative-gilded-age/parts/us-wealth-concentration/README.md#exit-criteria-and-publication-boundary)
calls for separate review of the inputs and intended use, followed by
owner approval. Assess citations to published findings, original charts
and copies of the source files separately.

## Backup request format

```json
{
  "external_record": "<id in external/>",
  "contract_url": "https://raw.githubusercontent.com/<owner>/<repo>/<commit>/data_sources/<name>.json",
  "reason": "<why the bytes cannot be stored in the public registry>",
  "paths": ["<optional: only the contract files under these prefixes>"]
}
```
