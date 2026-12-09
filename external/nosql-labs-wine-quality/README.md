# Wine Quality (Cortez et al., 2009): red and white wine physicochemical tests with quality scores

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/wine_quality/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/wine_quality).

## Files

4 files, 1.7 MB. `winequality-red.json` and `winequality-white.json` (JSON conversions of the two tables), `winequality.names` with the authors' citation request, and an empty README. Cite P. Cortez, A. Cerdeira, F. Almeida, T. Matos and J. Reis, Modeling wine preferences by data mining from physicochemical properties, Decision Support Systems 47(4):547-553, 2009.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: the UCI Machine Learning Repository's Wine Quality data set (Cortez et al., 2009), per its winequality.names. The copy carries the authors' winequality.names, which asks for a citation, but its bytes were never compared with the files and licence the UCI repository publishes now. The `resolution` block is terminal: reopen only if a project needs the data, and then compare with the UCI files and, if they match and the licence allows, promote a canonical snapshot.

## Private copy

[`private-backups/nosql-labs-wine-quality.json`](../../private-backups/nosql-labs-wine-quality.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/wine_quality/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-wine-quality.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-wine-quality --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
