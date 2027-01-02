# External source health and drift checks

The registry contains external-source records for datasets whose authoritative bytes remain upstream.

Those records can become stale even when the repository itself does not change. Examples include:

- a source URL disappearing;
- a licence or terms page moving;
- a pinned commit no longer resolving;
- a DOI failing to resolve;
- a generated external catalog drifting away from metadata IDs.

The repository therefore provides a lightweight health checker:

```bash
python scripts/check_external_sources.py \
  --json-report external-health/report.json \
  --markdown-report external-health/report.md
```

## Outcome classes

The checker separates live network observations from reviewed committed disappearance state.

### Healthy

A declared endpoint resolves normally and structural registry metadata is consistent.

### Transient warning

A condition may be temporary and does **not** by itself justify changing provenance or licensing metadata.

Examples:

- DNS/network failure;
- timeout;
- HTTP 429;
- HTTP 5xx;
- another unexpected HTTP response that is not a confirmed permanent disappearance.

Transient warnings are reported but do not fail the scheduled workflow.

### Actionable drift

A condition indicates that the stored registry claim needs human review.

Examples:

- HTTP 404 or 410 for a declared source/licence/DOI endpoint;
- a pinned commit no longer resolves;
- a metadata ID is missing from the external catalog;
- a catalog ID has no matching metadata directory;
- a metadata ID does not match its directory;
- a pinned commit is declared but the record names no repository that holds it.

The checker **never edits metadata**. A drift finding is a signal to investigate and open a normal reviewed change.

### Pinned commits

`source_commit` is looked up in the repository that holds it:

- when the record contains a GitHub or Hugging Face URL with the exact commit
  (a raw file URL, a `tree` or `blob` link in its evidence, or a revision
  link), in the repository that the first such URL names. This is how a
  mirror is checked: the bytes come from a copy, such as an R package or the
  files in a GitHub project, while `source_url` names the publisher or the
  upstream repository, which may not contain the commit;
- otherwise, when `source_url` is a GitHub repository, on GitHub
  (`/commit/<sha>`);
- otherwise, when `source_url` is a Hugging Face dataset, through the Hugging
  Face API (`/api/datasets/<owner>/<name>/revision/<sha>`).

A commit that neither a URL nor `source_url` ties to a repository is drift.

### Reviewed transient outage

When a source returns 404 or 410 and review finds no evidence of a move or a
withdrawal, the record may declare `availability.state: transient-outage` with
`last_reviewed` and a note. For 90 days after that review a 404 or 410 on the
source URL is a warning, not drift; the report names the date by which to review
it again. After 90 days it is drift again, so a lasting outage ends in a recorded
`moved`, `permanently-unavailable` or `legal-withdrawal` state, or in a new
review. A missing, invalid or future `last_reviewed` date leaves the 404 as
drift.

### A page that answers 404 but exists

Some sites are web applications that answer a direct request for one of their
pages with HTTP 404 and the same application shell that the home page serves
with 200. The shell alone proves nothing, because such a site returns it for
any path, including pages that do not exist. Treat the page as present only
when both hold: the application's code still defines the route, and the files
the page lists still answer 200. Then point `source_url` at a URL that answers
200, such as the home page or one of those files, and keep the page's address
and what was checked in the usage note, as `un-wpp-2024` does. Otherwise the
404 is drift.

### Moved source

When reviewed metadata declares `availability.state: moved`, the historical source URL is preserved but is no longer probed as if it were live. The checker reports the record as moved and checks the committed `replacement_url` instead.

### Terminal tombstone

`permanently-unavailable` and `legal-withdrawal` are committed terminal states. They are reported as tombstones rather than drift and live endpoint probing is skipped. These states are never inferred automatically from a single HTTP response.

## GitHub Actions

The `External source health` workflow supports:

- manual runs through `workflow_dispatch`;
- a conservative monthly schedule on the first day of each month.

Every run:

1. checks all external records;
2. writes `report.json` and `report.md`;
3. appends the Markdown report to the Actions summary;
4. uploads both files as a workflow artifact;
5. fails only when actionable drift is present.

Transient network warnings remain visible but non-failing.

## What is checked

For each external record, when applicable:

- `source_url`;
- licence / terms URL;
- DOI resolution through `doi.org`;
- pinned `source_commit`, on GitHub or Hugging Face;
- metadata/catalog ID and path consistency.

The regular repository validator remains responsible for schema validity and generated catalog freshness.

## Licence and provenance guardrails

This health check is intentionally conservative.

It does not:

- infer a licence from a provider default;
- replace dataset-specific terms;
- auto-update a publisher, source, licence, or redistribution field;
- treat a transient outage as evidence that metadata is wrong.

Any provenance or licensing correction must still be made through a reviewed pull request with authoritative evidence.


## Committed disappearance state

External metadata may include an optional `availability` block. See
[External-source disappearance and preservation](EXTERNAL_DISAPPEARANCE.md).

The state model distinguishes:

- live availability;
- transient outage;
- reviewed source moves;
- permanent disappearance;
- legal/provider withdrawal.

Terminal and moved states require reviewed evidence under the metadata schema.
