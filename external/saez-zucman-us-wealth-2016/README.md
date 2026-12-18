# US wealth inequality since 1913: Saez–Zucman

## Source identity

Emmanuel Saez and Gabriel Zucman (2016), *Wealth Inequality in the United
States since 1913: Evidence from Capitalized Income Tax Data*, Quarterly
Journal of Economics 131(2), 519–578.
[DOI](https://doi.org/10.1093/qje/qjw004).

The [authors' dataset page](https://gabriel-zucman.eu/uswealth/) identifies
the main tables and figures workbook and the replication archive:

- [Original aggregate workbook](https://gabriel-zucman.eu/files/SaezZucman2015MainData.xlsx).
- [Replication archive](https://gabriel-zucman.eu/files/uswealth/SaezZucman2016.zip).
- [Later DINA distributional tables, February 2022 vintage](https://gabriel-zucman.eu/files/PSZ2022AppendixTablesII%28Distrib%29.xlsx),
  linked from [the DINA source page](https://gabriel-zucman.eu/usdina/).

The historical paper covers 1913–2012. Its estimates reconstruct wealth
from income tax data and aggregate balance sheets. Retain the original
population, wealth definition, units, percentile boundaries and
estimation variant; do not assume equivalence to equal-split adults
or household units in later releases.

## Reuse and preservation

Reviewed 11 December 2026. The aggregate files are offered for download,
but their file-specific public redistribution terms have not been
verified. Keep the record external. The read-only evidence workflow
captures the original main workbook and the distinct DINA candidate's
file identity, without publishing any source bytes. Neither workbook
has been downloaded or pinned by this PR. No microdata is requested.

## Intended use

Proposal [#427](https://github.com/DiogoRibeiro7/data/issues/427):
comparative Gilded Age and wealth-rentier research. Preserve all available
aggregate groups. The 1913–1975 segment in Rattner's chart references
Saez–Zucman/WID; do not assume that it is the original 2016 vintage.
Compare later estimates and the original paper series before claiming
replication. Do not create an active consumer relationship until a
verified dependency exists.

## Verified capture and private preservation (11 December 2026)

[Evidence run 48873284636](https://github.com/DiogoRibeiro7/data/actions/runs/48873284636) succeeded.
See the [capture receipt](capture-2026-12-11/receipt.json) for the
observed HTTP metadata, retrieval timestamps, sizes, SHA-256 and
worksheet inventories of both aggregate workbooks.

The original main workbook is 334,847 bytes, SHA-256
`2657e90dcd7f246ba78d84e14ef150d7efc38965e02e3d474a29ac615b1faca5`, with 27 worksheets.
The separately identified [2022 DINA release](../piketty-saez-zucman-us-dina-2022/README.md)
is not a revision of the same file. The two sources must remain distinct.

The pin is a byte-identity check, not an observation-level validation
or a public redistribution licence. The proposed private R2 backup uses
the existing checksum-gated restricted preservation workflow. Neither
workbook will enter public Git, the canonical mirror or the public API.
No active research consumer is claimed at this stage.

## Private preservation confirmed

[Backup run 48950223571](https://github.com/DiogoRibeiro7/data/actions/runs/48950223571)
completed successfully on 12 December 2026 and stored this pinned workbook.
See the [private wealth snapshot restoration guide](../../private-backups/README.md#us-wealth-research-snapshots).
The [December 2026 review](../../private-backups/README.md#us-wealth-file-review)
confirmed 100 observed annual shares for 1913–2012 in the family tax unit
series. The authors list the main workbook separately from the paper and
replication archive. The reviewed download page gives no express terms for
redistributing `SaezZucman2015MainData.xlsx`. Keep the workbook private.
