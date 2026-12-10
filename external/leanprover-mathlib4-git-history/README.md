# Mathlib (Lean 4) git history and source at v4.36.0

[leanprover-community/mathlib4](https://github.com/leanprover-community/mathlib4) is the mathematical library of the Lean 4 proof assistant. Its git history is used here as data about a software project: one first-parent commit per merged pull request, with author, date and `Co-authored-by` trailers, and the Lean source tree at quarterly snapshots.

## Pinned identity

| Field | Value |
| --- | --- |
| Repository | `leanprover-community/mathlib4` |
| Tag | `v4.36.0` |
| Commit | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (16 November 2026) |
| Lean toolchain at that commit | `leanprover/lean4:v4.36.0` |
| First-parent commits up to the pin | 36,244, from 9 May 2021 |

Consumers clone with `git clone --filter=blob:none` and read history only up to the pinned commit, so later upstream commits change nothing.

## Licence

Apache License 2.0. Nothing is mirrored in this registry: the repository is public, versioned and large, and the pinned commit fixes the bytes. Cite the Mathlib community.

Author names and email addresses in the history are personal data. Consumers publish aggregate counts only.

## Consumers

- `medium-blog/lean-mathlib-software`: `DiogoRibeiro7/Medium-Blog`, folder `lean-mathlib-software`, read by `analysis/history.py` (growth of written theorem statements, authors and bot commits per year, deprecation markers, import closure of the worked example). The Lean project in the same folder also depends on Mathlib at this commit through `lake-manifest.json`.
