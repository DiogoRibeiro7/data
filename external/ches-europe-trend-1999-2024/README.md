# Chapel Hill Expert Survey Europe trend file, 1999–2024 (CSV V2)

**Publisher:** CHES-Europe survey team.
**Source:** [authoritative release](https://www.chesdata.eu/ches-europe/).
**Citation identifier:** [10.1016/j.electstud.2025.102981](https://doi.org/10.1016/j.electstud.2025.102981).
**Reviewed:** 2026-12-01.

Official seven-wave release. The source page specifies a citation; dataset-specific permission to mirror the CSV was not established. The DOI identifies the accompanying paper.

**Storage:** external reference only. **Redistribution:** unresolved.

## Verified input files

The following file identities were observed in the successful reproducibility workflow, not inferred from filenames. The source bytes are not stored in this registry.

| Upstream file | Bytes | SHA-256 |
| --- | ---: | --- |
| [1999-2024_CHES_dataset_meansV2.csv](https://github.com/chesdata/chesdata.github.io/releases/download/ches-trend/1999-2024_CHES_dataset_meansV2.csv) | 634466 | `254384ab9f542bbaa62ec7e0dc36f2d0cc0471629c2c9587d0ecaed34914a033` |

**Consumers:**

- [llm-spending-centre](https://github.com/DiogoRibeiro7/Medium-Blog/blob/aacc507e33a525e338f3fd046b52f33db29c5888/llm-spending-centre/README.md), pinned at `aacc507e33a525e338f3fd046b52f33db29c5888`. [Acquisition and analysis](https://github.com/DiogoRibeiro7/Medium-Blog/blob/aacc507e33a525e338f3fd046b52f33db29c5888/llm-spending-centre/historical_reference.py). [Verified run](https://github.com/DiogoRibeiro7/Medium-Blog/actions/runs/46742608577).
- [psd-name-outlived-party](https://github.com/DiogoRibeiro7/Medium-Blog/blob/322b9c20a8bbf8879ff5c48573973d04bcc29884/psd-name-outlived-party/README.md), pinned at `322b9c20a8bbf8879ff5c48573973d04bcc29884`. Reuses the same file and digest, with no new acquisition. [Acquisition and verification](https://github.com/DiogoRibeiro7/Medium-Blog/blob/322b9c20a8bbf8879ff5c48573973d04bcc29884/psd-name-outlived-party/ches.py). Reads `year`, `country`, `party_id`, `party`, `family`, `vote`, `lrgen`, `lrecon`, `galtan` and `immigrate_policy`. Downloaded into an ignored cache and checked against the SHA-256 above. Only aggregate numbers and figures are committed.

## Outstanding rights review

The official download and required citation were confirmed, but explicit redistribution terms for the specific trend CSV were not established.

Confirm dataset-specific reuse and republication terms with the publisher before any canonical promotion.
