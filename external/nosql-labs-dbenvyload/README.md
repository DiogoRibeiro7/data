# DBEnvyLoad load-testing collections (customers, orders, products) as a mongodump

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/DBEnvyLoad/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/DBEnvyLoad).

## Files

6 files, 49.7 MB. `mongodump` output: three `.bson` collections, each with a `.metadata.json` that holds its indexes.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: not recorded. The folder was added to the course repository in December 2025 without any note of where the collections came from, so neither the upstream nor its terms are known. The `resolution` block is terminal: reopen only if the origin is found or a project needs these collections as public bytes.

## Private copy

[`private-backups/nosql-labs-dbenvyload.json`](../../private-backups/nosql-labs-dbenvyload.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/DBEnvyLoad/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-dbenvyload.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-dbenvyload --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
