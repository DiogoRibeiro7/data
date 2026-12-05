# Raw R2 mirror integrity

The canonical registry is the authority for raw-object identity. The mirror
stores exact canonical bytes under `sha256/<digest>`. The ordinary run
checks existing sizes and hashes newly uploaded or repaired objects. This
is a size-based reuse policy, not proof that every stored object's checksum
has been checked during that run.

A failed verification now blocks both the pinned commit manifest and
`manifests/latest.json` from being published. Previously the script could
publish them before returning a failing exit status. Existing manifests
remain unchanged on a detected object verification failure. Valid object
uploads made before a later failure may remain in the bucket.

## Read-only audit

From the repository root, with the existing private bucket credentials
configured in the process environment:

```bash
python scripts/mirror_to_r2.py --audit-only
```

This checks each expected distinct object's size and full SHA-256, with
bounded-memory streaming. Missing, wrong-sized and corrupt objects fail the
audit. It never uploads, replaces or deletes an object and never updates
either manifest. It exits nonzero on incomplete coverage.

The **Mirror registry files to R2** workflow supports a manual
`audit_only=true` run on the default branch. The workflow never publishes
from other branches. The monthly full-verification schedule is unchanged.

## Recovery

Investigate the cause of failed verification before retrying. Run with
`--verify-all` to recheck every object before attempting publication. Do
not use a normal size-only replay as evidence that previously corrupt
same-size objects have recovered. The existing wrong-size repair behavior
is unchanged; same-size corruption requires operator investigation.

The audit covers the selected checkout's canonical inventory, not every
historical contract pin or the private restricted-source backup. Historical
versions and the curated Parquet archive have separate coverage checks.
