# FoodMart retail sample database as a mongodump (copy formerly in the NoSQL course labs)

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/foodmart/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/foodmart).

## Files

45 files, 66.0 MB. `mongodump` output: 22 collections (fact and dimension tables of a star schema such as `sales_fact`, `inventory_fact`, `product`, `store` and `time_by_day`), each `.bson` with its `.metadata.json`, plus a `system.indexes.bson` left by an old `mongodump`.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: the FoodMart sample database shipped with OLAP tools (Microsoft Analysis Services, Pentaho Mondrian), and the conversion to MongoDB was not recorded. The course copy recorded neither which FoodMart distribution it was converted from nor the terms of that distribution. The `resolution` block is terminal: reopen only if a project needs the star schema, and then identify the distribution and its terms.

## Private copy

[`private-backups/nosql-labs-foodmart.json`](../../private-backups/nosql-labs-foodmart.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/foodmart/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-foodmart.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-foodmart --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
