# MySQL World sample database with the course's CSV and JSON conversions

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/world-db/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/world-db).

## Files

8 files, 1.3 MB. `world.sql`, the course's `world_sql_to_csv_json.py`, and its CSV and JSON outputs for `city`, `country` and `countrylanguage`.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: the MySQL World sample database published by Oracle, with the course's conversion script and outputs. The course copy of world.sql recorded neither the download nor the terms of Oracle's example databases. The `resolution` block is terminal: reopen only if a project needs the tables, and then check Oracle's terms for the example databases.

## Private copy

[`private-backups/nosql-labs-world-db.json`](../../private-backups/nosql-labs-world-db.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/world-db/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-world-db.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-world-db --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
