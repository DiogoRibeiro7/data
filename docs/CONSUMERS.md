# Consuming canonical datasets

A project should consume a canonical dataset only after that dataset has been promoted under `datasets/<slug>/`.

This document defines both the downstream reproducibility contract and the central registry record used to describe canonical consumers.

## Reproducibility contract

Every consumer must pin all four values:

1. repository, normally `DiogoRibeiro7/data`;
2. exact 40-character Git commit SHA;
3. canonical file path;
4. SHA-256 checksum from the dataset metadata.

Do not fetch data from an unpinned `main`, `master`, branch, or floating raw URL.
The file path must be an exact, normalized, relative POSIX repository path:
empty paths, `.` or `..` segments, repeated separators, trailing slashes and
Windows-style backslashes are not accepted by the fetch API. Spaces in file
names are supported and URL-encoded when fetching.

## Central consumer registry

Canonical consumer relationships are recorded centrally under:

```text
consumers/<consumer-id>/<dataset-id>.yaml
```

Each record pins the exact registry commit, canonical path, and SHA-256, and identifies the
downstream repository plus evidence of the migration. The central record is validated offline
against canonical metadata.

The first canonical relationships recorded were:

- `DiogoRibeiro7/Medium-Blog` → `online-retail-ii`;
- `DiogoRibeiro7/city-wage-cost-global` → `ons-gross-median-weekly-pay`;
- `DiogoRibeiro7/displacement-risk-lab-dynamodb` → `ucdp-ged-25-1`;
- `DiogoRibeiro7/displacement-risk-lab-dynamodb` → `unhcr-refugee-population-2024`.

The two `displacement-risk-lab-dynamodb` relationships were deprecated on 2026-12-28:
that repository is no longer public. They are kept as history. The generated catalog
below lists every relationship with its current status.

Browse the generated [canonical consumer catalog](generated/consumer-catalog.md) or use
the registry CLI's `consumers`, `consumer`, `used-by`, and `uses` commands.

## Medium Research Lab

For new research programmes in `medium-research-lab`, use the same canonical
consumer schema under the separate `consumers/medium-research-lab/` identity.
When research uses curated tables through the data platform, register verified
canonical source lineage, not curated table checksums. Existing Medium-Blog
programmes and records remain independent and continue to use their current
synchronisation workflow.

See the [lab registration procedure](https://github.com/DiogoRibeiro7/data/blob/main/consumers/README.md#medium-research-lab-records)
for the verified evidence, publication and review requirements. Register no
planned or synthetic lab relationship as active adoption.

## Lifecycle migration state

Consumer records may include an optional `migration` block. It is unnecessary
while an active consumer points to an active canonical dataset, but becomes
mandatory when an active consumer still points to a `deprecated` or
`superseded` canonical dataset.

Supported migration states:

- `required` — migration is required but not yet scheduled;
- `planned` — migration is planned and names `target_dataset_id`;
- `retained` — the consumer intentionally remains on the historical dataset
  and must include a non-empty `rationale`;
- `migrated` — the old consumer relationship is deprecated because the
  downstream project moved to `target_dataset_id`.

For a superseded dataset, any migration target must resolve to the active
preferred replacement at the end of the canonical replacement chain.

An active consumer of an active dataset must not declare migration state.
A deprecated consumer relationship may declare `migration.status: migrated`;
other migration states belong to relationships that are still active.

This makes lifecycle transitions auditable without deleting historical
consumer contracts.

## Reference manifest

`templates/consumer-dataset.yaml` now mirrors the formal consumer-record schema. It can be used
as a starting point when adding a central consumer relationship.

## Reference fetch helper

The reference implementation is `scripts/fetch_dataset.py`.

Example:

```bash
python scripts/fetch_dataset.py \
  --commit 0123456789abcdef0123456789abcdef01234567 \
  --path datasets/example-dataset/raw/example.csv \
  --sha256 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef \
  --output data/external/example.csv
```

The helper refuses branch names and short SHAs, verifies SHA-256 before accepting a download, writes atomically, reuses an already verified local copy without network access, and refuses to overwrite a mismatched file unless `--force` is explicit.
An existing symbolic-link destination is not reused as a verified local copy,
even when its target has the expected checksum. Use `--force` to download and
atomically replace the link itself; the linked target remains untouched.

## Offline and CI policy

- Keep small deterministic test fixtures local.
- Fetch full canonical data only for integration or reproduction workflows that need it.
- Allow a previously verified local copy to satisfy offline runs.
- Never silently fall back to a different dataset version.
- Treat checksum mismatch as fatal.

CI should test the fetch helper with a local HTTP fixture rather than repeatedly downloading the real dataset.

## Removing old copies

Only remove a project's old full dataset copy after:

1. the canonical dataset is promoted;
2. the consumer pins a commit and SHA-256;
3. all code and notebook paths are updated;
4. the consumer passes its tests and reproducibility checks;
5. intentionally local small fixtures are retained.

A project may deliberately retain a full immutable snapshot when offline scientific reproducibility or packaging requires it. Document why it exists and verify its identity instead of deleting it mechanically.

## Current adoption

Four of the five canonical datasets have a registered active consumer.
`ine-portugal-new-lease-rents` has a documented adoption exemption while the
planned platform adapter is implemented; its source proposal is not counted
as an active consumer.
Consumer adoption is measured from formal `consumers/` records, not from
free-form external-source annotations.

The deterministic reverse dependency graph is committed at
`consumers/dependency-graph.json`, and active contracts are monitored by the
scheduled/manual consumer health workflow.
