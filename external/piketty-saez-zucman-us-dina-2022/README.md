# US Distributional National Accounts: February 2022 tables

Thomas Piketty, Emmanuel Saez and Gabriel Zucman.
[Source and release archive](https://gabriel-zucman.eu/usdina/).
Reference publication: *Distributional National Accounts: Methods and
Estimates for the United States*, QJE 133(2), 2018,
553–609 ([DOI](https://doi.org/10.1093/qje/qjx043)).
The captured file is the later February 2022 aggregate Tables II
workbook, not the original 2018 data release or the 2016 wealth paper.

## Captured file

- URL: [Tables II (distributional series)](https://gabriel-zucman.eu/files/PSZ2022AppendixTablesII%28Distrib%29.xlsx).
- Retrieved: 2026-12-11 in [workflow run 48873284636](https://github.com/DiogoRibeiro7/data/actions/runs/48873284636).
- Size: 5,166,777 bytes.
- SHA-256: `6f71ce01a9990ebeaf6c7f173be3d803ff3266591ef64a82f41663e9e16e679e`.
- [Capture receipt](../saez-zucman-us-wealth-2016/capture-2026-12-11/receipt.json):
  worksheet inventory includes the Wealth and TE tables.

The inventory confirms workbook identity, not time coverage,
population definitions or individual observations. Retain the
source's wealth concept, population unit, ranking and vintage.

## Storage and reuse

Public redistribution permission remains unresolved. A private R2
backup is proposed solely for the owner's research reproducibility,
with no canonical public copy. No microdata is included in the request.
The 2022 release, historical 2016 estimates and live Realtime
Inequality releases are separate sources. See [issue #427](https://github.com/DiogoRibeiro7/data/issues/427).

## Private preservation confirmed

[Backup run 48950223571](https://github.com/DiogoRibeiro7/data/actions/runs/48950223571)
completed successfully on 12 December 2026 and stored this pinned workbook.
See the [private wealth snapshot restoration guide](../../private-backups/README.md#us-wealth-research-snapshots).
The [December 2026 review](../../private-backups/README.md#us-wealth-file-review)
confirmed 107 annual observations for 1913–2019 in the wealth-ranked
equal-split adult series. The 2020 row has no stored share.

The [authors' release page](https://gabriel-zucman.eu/usdina/) identifies
the February 2022 Tables II file. The Realtime Inequality replication
package mentions aggregate DINA inputs, but its [macro import](https://github.com/thomasblanchet/real-time-inequality/blob/afb59b6310edd3a4086691db4039f48ac9c53b65/programs/01-import-dina-macro.do#L19)
reads `DINA(Aggreg).xlsx`. That reference does not establish licence
coverage for the separate `PSZ2022AppendixTablesII(Distrib).xlsx` file.
