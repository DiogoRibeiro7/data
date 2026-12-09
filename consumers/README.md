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

## Medium Research Lab records

[medium-research-lab](https://github.com/DiogoRibeiro7/medium-research-lab)
is the companion for entirely new Medium research programmes. Existing
Medium-Blog programmes continue in their original repository, including
new article parts, analyses and releases. Keep both consumer identities
independent even when they depend on the same canonical dataset.

Register a verified lab relationship under
`consumers/medium-research-lab/<dataset-id>.yaml` using the existing
[consumer template](../templates/consumer-dataset.yaml), with
`consumer_id: medium-research-lab` and
`consumer_repository: DiogoRibeiro7/medium-research-lab`.

The lab normally consumes verified curated tables via data-platform-access,
not registry files directly. The registry records canonical source lineage,
not a replacement catalogue of curated tables:

1. Inspect the completed lab run, its pinned article-data contract, and
   the verified catalogue's original registry source lineage. Verify the
   actual registry commit, source dataset slug, canonical file path and
   SHA-256 against the immutable source and current canonical metadata.
   Do not derive a canonical source ID from a curated table's name or
   substitute a Parquet or catalogue hash for a source-file checksum.
2. Identify the implemented lab consumer at its exact merged commit and
   link to publicly accessible, immutable evidence that establishes the
   source dependency, including the curated table pins and original
   source lineage when the relationship is indirect. For a dataset with
   multiple source files, the v1 relationship records one verified
   representative canonical file; the evidence must retain all source
   pins. State indirect consumption through the platform in the notes.
3. Add a reviewed record only for a real implemented dependency. Leave
   planned relationships, synthetic fixtures, private cache paths and
   unpublished evidence out of the public consumer catalogue. The lab
   is public since its [release review](https://github.com/DiogoRibeiro7/medium-research-lab/blob/main/docs/architecture/public-release.md),
   so evidence at a merged lab commit is publicly accessible. If a new canonical source needs
   promotion first, follow the existing adoption policy and its reviewed
   exemption mechanism where applicable; do not fabricate active adoption.
4. Use the existing offline validator and generated consumer catalogues.
   Do not commit generated views manually. Preserve any existing lab
   relationship and its historical pin unless a reviewed change is needed.

This is an additive registration procedure using the existing v1 schema.
The Medium-Blog synchroniser remains scoped to `consumers/medium-blog/`,
and continues creating and updating records for ongoing Medium-Blog work.
Do not rename, move, deactivate or overwrite those records when adding lab
relationships. A lab-specific synchroniser can be considered when real
public consumers and a stable lineage handoff exist; no new scheduled
network access or cross-repository credentials are needed now.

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
