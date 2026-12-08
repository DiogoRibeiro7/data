# UCI Spambase, PMLB copy

Hopkins, M., Reeber, E., Forman, G. and Suermondt, J. (1999). *Spambase* [Dataset]. UCI Machine Learning Repository, [doi:10.24432/C53G6X](https://doi.org/10.24432/C53G6X), CC BY 4.0. 4,601 e-mails collected at Hewlett-Packard Labs, 1,813 of them spam, described by 57 frequency features. The consumer reads the tab-separated copy in the Penn Machine Learning Benchmarks repository at a pinned commit.

## Consumer contract

`Medium-Blog/simulated-annealing-feature-selection` downloads the file(s) listed in `metadata.yaml` from the pinned URL, checks the SHA-256 and rebuilds every table at each run. `Medium-Blog/preprocessing-leakage-cv` reads the same file(s) with the same digests through `data_sources/preprocessing-leakage-cv.json`.

## Why the bytes are not mirrored

The UCI Machine Learning Repository is the authoritative source; the consumers read pinned copies whose digests are recorded here, so no bytes need to be stored in this registry.
