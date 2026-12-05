# Consumer registry

This directory records downstream dependencies on canonical datasets.

Each YAML file represents one consumer/dataset relationship:

```text
consumers/
  <consumer-id>/
    <dataset-id>.yaml
```

A consumer record is metadata only. It does not copy downstream code or data.

## Identity rules

- `consumer_id` must match the parent directory name.
- `dataset_id` must match the YAML filename stem.
- `consumer_repository` identifies the downstream GitHub repository.
- `registry_layer` is `canonical`.
- `registry_repository` is `DiogoRibeiro7/data`.
- `registry_commit` is an exact 40-character commit SHA.
- `path` must identify a file declared by the canonical dataset metadata.
- `sha256` must match that canonical file's checksum.
- every record must include either a downstream `consumer_commit` or an
  `evidence_url`.

The repository validator performs these checks offline against committed
canonical metadata.

## Medium-Blog records are derived from its contracts

Medium-Blog pins this registry through `data_sources/*.json` contracts. The **Sync Medium-Blog
consumer records** workflow (daily, or by hand) reads them on Medium-Blog `main` and writes
`consumers/medium-blog/<dataset-id>.yaml` with `scripts/sync_medium_blog_consumers.py`:

- `consumer_commit` is the last Medium-Blog commit that changed the dataset's contract, and
  `evidence_url` points to the contract at that commit. Changes to an article's code leave the
  record alone, so the registry never pins a companion commit by hand.
- A record whose pins agree with a contract and whose commit is already on Medium-Blog `main`
  is left untouched, hand-written notes included.
- A contract with some pins that no longer match the canonical metadata is used for the
  files that still match, and reported under warnings. A contract with no matching pin, or
  one that cannot be parsed, is reported under skipped and writes nothing.
- Hand-written notes are kept when a record is rewritten, except the obsolete sentence that
  pinned an unmerged Medium-Blog branch.

For a new dataset, add its record in the dataset pull request with `evidence_url` pointing to
the contract on the article's branch and no `consumer_commit`. The adoption invariant is
satisfied at once, and the sync pins the commit after the article's pull request merges.
The order is registry first, then Medium-Blog, then the manuscript.

## Status

Use:

- `active` for a current dependency;
- `deprecated` for a historical relationship retained for traceability. Deprecated records must remain structurally valid, but they are not required to match a currently live canonical dataset/path/checksum.

## Registered relationships

The initial Phase 5 backfill registers two active canonical consumers:

- `DiogoRibeiro7/Medium-Blog` → `online-retail-ii`;
- `DiogoRibeiro7/displacement-risk-lab-dynamodb` → `ucdp-ged-25-1`.

Generated views are committed under:

- `consumers/CATALOG.md` — human-readable relationship table;
- `consumers/catalog.json` — machine-readable relationship catalog;
- `consumers/dependency-graph.json` — both consumer → dataset and dataset → consumer views.

Regenerate them with:

```bash
python scripts/generate_consumer_catalog.py --write
```

CI checks that all three generated artifacts remain current.


## Health checks

Active consumer relationships are checked by the scheduled/manual
`Consumer contract health` workflow.

The networked checker verifies downstream repository/commit/evidence
reachability and the immutable registry target without weakening offline
repository validation.

See [consumer contract health](../docs/CONSUMER_HEALTH.md).
