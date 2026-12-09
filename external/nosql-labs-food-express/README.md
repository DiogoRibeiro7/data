# FoodExpress synthetic restaurant and order documents (copy formerly in the NoSQL course labs)

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/food_express/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/food_express).

## Files

2 files, 45 kB. Two Extended JSON arrays: `foodexpress_db.restaurants.json` (French restaurants with embedded menus) and `foodexpress_db.orders.json`. A 2025/26 group project imported the same two files.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: not recorded (synthetic French restaurants and orders). The course repository never recorded who generated these documents or how. The course data README calls them synthetic, but their author and terms are unknown. The `resolution` block is terminal: reopen only if the author is identified or a project needs these documents as public bytes.

## Private copy

[`private-backups/nosql-labs-food-express.json`](../../private-backups/nosql-labs-food-express.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/food_express/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-food-express.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-food-express --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
