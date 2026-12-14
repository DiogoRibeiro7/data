# Stack Exchange data dump

Every Stack Exchange site's public content as XML (posts, votes, comments, badges, users, post
history, links and tags), one 7z archive per site. The content is licensed CC BY-SA, version
2.5, 3.0 or 4.0 depending on when each item was contributed (<https://stackoverflow.com/help/licensing>).
Attribute the site and its contributors.

Since July 2024 Stack Exchange distributes the official dumps from logged-in accounts under
additional terms. This record uses the community re-upload of the 2025-12-31 release on the
Internet Archive, <https://archive.org/details/stackexchange_20251231>, which carries the content
under its CC BY-SA licences. The community reported watermark entries in the 2025-06-30 release
and none identified in the 2025-12-31 release when it was uploaded.

## Pinned files

[`capture-2026-12-14/stats.stackexchange.com.json`](capture-2026-12-14/stats.stackexchange.com.json)
pins the Cross Validated archive (`stats.stackexchange.com.7z`, 632,337,093 bytes) by the size, MD5
and SHA-1 in the Internet Archive's metadata and by the SHA-256 recorded on the first build. The
archive is not stored here.

## Derived dataset

User-level records are personal data and are not kept in this registry.
[`stackexchange-cross-validated-answerers-2026-12-14`](../../datasets/stackexchange-cross-validated-answerers-2026-12-14/)
holds only aggregate counts: daily risk sets of Cross Validated answerers by acceptance status,
landmark tables, cohort summaries and monthly activity, built by
[`scripts/aggregate_stackexchange_answerers.py`](../../scripts/aggregate_stackexchange_answerers.py)
and checked byte for byte by
[`build-stackexchange-answerers.yml`](../../.github/workflows/build-stackexchange-answerers.yml).

## Citation

Cross Validated contributors, Stack Exchange data dump 2025-12-31 (community re-upload),
https://archive.org/details/stackexchange_20251231, CC BY-SA.
