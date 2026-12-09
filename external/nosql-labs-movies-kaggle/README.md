# Movie ratings sample (ratings_smalls.json, copy formerly in the NoSQL course labs)

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/movies_kaggle/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/movies_kaggle).

## Files

2 files, 10.3 MB. One JSON array, `ratings_smalls.json`, with every value stored as a string (`userId`, `movieId`, `rating`, `timestamp`), and an empty README.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: a Kaggle copy of movie ratings whose fields and first rows look like GroupLens's MovieLens 'small' ratings (not confirmed). The course copy recorded only 'Kaggle' as its source, and MovieLens-derived ratings carry GroupLens's own terms, which were never checked for this copy. The `resolution` block is terminal: reopen only if a project needs the ratings, and then compare them with the GroupLens release and its terms.

## Private copy

[`private-backups/nosql-labs-movies-kaggle.json`](../../private-backups/nosql-labs-movies-kaggle.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/movies_kaggle/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-movies-kaggle.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-movies-kaggle --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
