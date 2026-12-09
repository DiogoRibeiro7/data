# Synthetic medical records generator and data for the NoSQL course (patients, visits, lab results)

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/medical_database/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/medical_database).

## Files

12 files, 8.2 MB. Synthetic, fictional patients, visits and laboratory results (`patients.json`, `visits.json`, `lab_results.json`) with the Python generator `generate_medical_database.py`, an analytics script, the MongoDB schema, Docker and setup scripts and the exercises, so the data can be rebuilt instead of restored.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

The generator's README names Diogo Ribeiro as author and states MIT, the licence of the whole course repository ([LICENSE](https://github.com/DiogoRibeiro7/nosql-databases-labs/blob/406a8b1078c24a5891fb5e6ef8253a2b9f481697/LICENSE)). The bytes could therefore be stored here, but no project reads them, so they stay an external record with the same private copy as the other fourteen. Promote them with `acquisitions/` when a consumer needs them.

## Private copy

[`private-backups/nosql-labs-medical-database.json`](../../private-backups/nosql-labs-medical-database.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/medical_database/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-medical-database.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-medical-database --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
