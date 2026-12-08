# UCI SECOM semiconductor manufacturing data

McCann, M. and Johnston, A. (2008). *SECOM* [Dataset]. UCI Machine Learning Repository, [doi:10.24432/C54305](https://doi.org/10.24432/C54305), CC BY 4.0. 1,567 production runs of a semiconductor line, 590 sensor and process measurements per run with missing values, and a pass/fail label for in-house line testing (104 fails).

## Consumer contract

`Medium-Blog/simulated-annealing-feature-selection` downloads the file(s) listed in `metadata.yaml` from the pinned URL, checks the SHA-256 and rebuilds every table at each run. `Medium-Blog/preprocessing-leakage-cv` reads the same file(s) with the same digests through `data_sources/preprocessing-leakage-cv.json`. `Medium-Blog/statistical-process-control` (Parts 3 and 4) reads the same two files with the same digests.

## Why the bytes are not mirrored

The UCI Machine Learning Repository is the authoritative source; the consumers read pinned copies whose digests are recorded here, so no bytes need to be stored in this registry.
