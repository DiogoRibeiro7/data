# τ-bench and τ²-bench released agent runs

Sierra Research released the agent runs behind [τ-bench](https://github.com/sierra-research/tau-bench) and
[τ²-bench](https://github.com/sierra-research/tau2-bench), two benchmarks in which a tool-calling agent helps a
simulated customer. Every task was run four or eight times by the same model under the same setup, so the runs show
how much an agent's result changes between repeats.

## Research use

`medium-blog/agent-eval-runs` reads 16 JSON files pinned to commits `59a200c` (τ-bench) and `57e5414` (τ²-bench) and
keeps one row per run: benchmark, domain, model, task, repeat, reward and, for τ²-bench, the dollar cost of the agent
and of the simulated user. The table has 6,428 runs of six models. `medium-blog/agent-adaptive-reruns` reads the same
table, checked against its SHA-256, to compare ways of spending reruns.

The τ²-bench airline and retail runs use the June 2025 task sets, which were corrected later. Costs are at mid-2025
prices.

## Licence and attribution

Both repositories are MIT licensed. Credit Sierra Research and the papers (arXiv:2406.12045 and arXiv:2506.07982).
