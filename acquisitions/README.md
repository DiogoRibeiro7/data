# Acquisition requests

One JSON file per snapshot to acquire, read by `.github/workflows/acquire-snapshot.yml` on branches named `acquire/<anything>`. The workflow downloads every file the consumer contract lists, checks it against the contract and commits the files as `datasets/<dataset_id>/` on the same branch. Format and rules are in `scripts/acquire_contract_snapshot.py`. A request whose dataset already exists is skipped.
