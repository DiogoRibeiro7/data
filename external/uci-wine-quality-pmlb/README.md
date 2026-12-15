# UCI Wine Quality, PMLB copies

Cortez, P., Cerdeira, A., Almeida, F., Matos, T. and Reis, J. (2009). *Wine Quality* [Dataset]. UCI Machine Learning Repository, [doi:10.24432/C56S3T](https://doi.org/10.24432/C56S3T), CC BY 4.0. Physicochemical tests and a sensory quality score for 1,599 red and 4,898 white Vinho Verde wines from the north of Portugal. The consumer reads the tab-separated copies in the Penn Machine Learning Benchmarks repository at a pinned commit.

## Consumer contract

`Medium-Blog/lgt-tabular` downloads the two files listed in `metadata.yaml` through `data_sources/pmlb-wine-quality-lgt-tabular.json`, checks each SHA-256, removes exact duplicate rows and rebuilds every table at each run (real-data validation of Part 4 of *Generative Modelling Beyond Neural Networks*). `Medium-Blog/lgt-comparative-assessment` reads the white-wine file through `data_sources/pmlb-wine-quality-lgt-comparative-assessment.json`, removes exact duplicates and uses eight physicochemical columns for the real-data run of the Part 12 benchmark.

## Why the bytes are not mirrored

The UCI Machine Learning Repository is the authoritative source; the consumer reads pinned copies whose digests are recorded here, so no bytes need to be stored in this registry. A separate copy kept in a teaching repository is recorded as `nosql-labs-wine-quality` and is not used here.
