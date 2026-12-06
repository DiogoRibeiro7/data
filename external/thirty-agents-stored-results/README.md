# thirty-agents stored per-item results

[FareedKhan-dev/thirty-agents](https://github.com/FareedKhan-dev/thirty-agents) is the companion repository of Fareed
Khan's *30 AI Agents Every AI Engineer Must Build* (Level Up Coding, December 2026). It builds thirty agent
architectures, runs each beside the simplest design that could do the same job on 5 to 30 items of public data, and
stores every model answer in a cache and the per-item outcome of every chapter as JSON. Replaying the course needs
no model call.

## Research use

`medium-blog/agent-equivalence-tests` reads 34 files at commit `8e681bacb117101d347eee69de1596be0e5c2b76`: the
per-item results of 28 chapters, the chapter 5 summary and five sample files that hold gold labels or training rows.
It checks each file against the SHA-256 and size in its `digests.txt` and pairs the outcomes item by item to
reanalyse the thirty comparisons with exact McNemar tests, equivalence tests and cluster permutation tests.

## Licence and attribution

The repository is MIT licensed. Each chapter's sample keeps its own licence, recorded in the repository's sample
manifests and `THIRD_PARTY_NOTICES.md`. The files read here include HelpSteer3 and Aegis 2.0 rows (NVIDIA, CC BY 4.0),
boltons (BSD-3-Clause) and bottle (MIT) test metadata. Credit Fareed Khan and the sample providers.
