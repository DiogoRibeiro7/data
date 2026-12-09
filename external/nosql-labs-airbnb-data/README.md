# Synthetic Lisbon and Porto short-let listings in the Inside Airbnb column layout

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/airbnb_data/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/airbnb_data).

## Files

2 files, 89 kB. Two JSON arrays, `sample_lisbon_listings.json` and `sample_porto_listings.json`, with Inside Airbnb column names (`neighbourhood`, `room_type`, `price` as a string such as `€50`, `availability_365`). They are not Inside Airbnb data.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: none: the listings are synthetic and only borrow Inside Airbnb's column names. The listings are generated (names such as 'Beautiful Lisbon Flat 1', hosts 'Lisbon_Host_0', evenly spaced coordinates) but the generator, its author and its terms were not recorded. The `resolution` block is terminal: reopen only if the generator is found or a project needs these listings as public bytes.

## Private copy

[`private-backups/nosql-labs-airbnb-data.json`](../../private-backups/nosql-labs-airbnb-data.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/airbnb_data/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-airbnb-data.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-airbnb-data --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
