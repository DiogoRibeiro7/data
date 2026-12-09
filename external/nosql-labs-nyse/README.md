# NYSE daily prices, split-adjusted prices, fundamentals and securities as JSON Lines

The NoSQL course repository [`DiogoRibeiro7/nosql-databases-labs`](https://github.com/DiogoRibeiro7/nosql-databases-labs) shipped this folder as
`data/nyse/` until December 2026, when it left `develop` because no lab, exercise or
setup script used it. The bytes stay in that repository's history at commit
[`406a8b1078c24a5891fb5e6ef8253a2b9f481697`](https://github.com/DiogoRibeiro7/nosql-databases-labs/tree/406a8b1078c24a5891fb5e6ef8253a2b9f481697/data/nyse).

## Files

9 files, 209.4 MB. 851,264 daily prices from 4 January 2010 to 30 December 2016 in `prices.jsonl` and `prices-split-adjusted.jsonl` (raw and split-adjusted prices disagree before each split by design), with `securities.jsonl`, `fundamentals.jsonl`, a `manifest.json` and two loaders (Python and Node.js). `prices-split-adjusted.jsonl` is 98 MB.

Every file is listed with its raw URL at that commit, size and SHA-256 in the
[data-platform-lab inventory](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/configs/nosql-teaching-datasets-sources.json), which follows the registry's contract form.

## Provenance and licence

Upstream: the Kaggle 'New York Stock Exchange' dataset, converted to JSON Lines by the course. The course converted the Kaggle files to JSON Lines without recording the Kaggle version or its licence, so the copy cannot be matched to a release or its terms. The `resolution` block is terminal: reopen only if a project needs the prices, and then compare them with the Kaggle release and its licence.

## Private copy

[`private-backups/nosql-labs-nyse.json`](../../private-backups/nosql-labs-nyse.json) asks
`r2-restricted-backup.yml` to keep a copy of the files under `data/nyse/` in the private
R2 bucket (`restricted/sha256/<hash>`, manifest `restricted/manifests/nosql-labs-nyse.json`). Nothing
is published. To restore the folder with the R2 variables set:

```sh
python scripts/backup_restricted_to_r2.py --restore nosql-labs-nyse --to restored
```

## Consumers

None. The [data-platform-lab proposal](https://github.com/DiogoRibeiro7/data-platform-lab/blob/71f3cf383430aa94824d47f5f22af95015485861/docs/nosql-teaching-datasets-proposal.md)
keeps the fifteen course datasets for later work.
