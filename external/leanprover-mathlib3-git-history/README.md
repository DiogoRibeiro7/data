# mathlib (Lean 3) git history and source, final commit

[leanprover-community/mathlib](https://github.com/leanprover-community/mathlib) is the Lean 3 mathematical library, the predecessor of Mathlib for Lean 4. It is no longer maintained: the community ported it to Lean 4 between 2021 and 2023 and froze it in July 2023. Its git history is used here as data about a software project.

## Pinned identity

| Field | Value |
| --- | --- |
| Repository | `leanprover-community/mathlib` |
| Commit | `65a1391a0106c9204fe45bc73a039f056558cb83` (30 October 2023, the last commit) |
| First commit | 21 July 2017, "Initial commit" by Leonardo de Moura |
| First-parent commits up to the pin | 18,245 |

Sources sit under `src/` from early 2019 and at the repository root before that. Consumers clone with `git clone --filter=blob:none` and check out the quarterly snapshots they need.

## Licence

Apache License 2.0. Nothing is mirrored in this registry. Cite the mathlib community.

Author names and email addresses in the history are personal data. Consumers publish aggregate counts only.

## Consumers

- `medium-blog/lean-mathlib-software`: `DiogoRibeiro7/Medium-Blog`, folder `lean-mathlib-software`, read by `analysis/history.py` together with `leanprover-mathlib4-git-history`.
