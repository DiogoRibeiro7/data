# Northwind, Chinook, IMDB and Airbnb conversions with the Northwind schema-design notes

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/sample_databases/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/sample_databases).

## Files

43 files, 3.1 MB. JSON conversions of Chinook (11 tables), IMDB (movies and ratings) and an Airbnb listings sample, Northwind as CSV and JSON (13 tables) with `northwind_to_mongodb.py`, four MongoDB schema scripts, and the LaTeX source and PDF of the course's Northwind MongoDB schema-design notes. The course repository's `download_sample_databases.py` rebuilds the data from the public sources.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: the public Northwind, Chinook, IMDB and Airbnb samples, converted by the course. The conversions mix four upstream samples whose licences were not recorded. Only the design notes are the course's own work. The `resolution` block is terminal: reopen only if a project needs a conversion. The course's download_sample_databases.py rebuilds them from the public sources.

## Private copy

[`private-backups/nosql-labs-sample-databases.json`](../../private-backups/nosql-labs-sample-databases.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/sample_databases/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-sample-databases.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-sample-databases --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
