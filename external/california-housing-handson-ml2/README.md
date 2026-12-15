# California housing, 1990 census block groups (handson-ml2 copy)

Pace, R. K. and Barry, R. (1997). Sparse spatial autoregressions. *Statistics and Probability Letters* 33(3), 291-297. One row per 1990 US Census block group in California: location, median age, room and bedroom totals, population, households, median income and median house value. The consumer reads the copy distributed with Aurélien Géron's *Hands-On Machine Learning* (`ageron/handson-ml2`), which removes 207 bedroom totals on purpose and adds an `ocean_proximity` column.

## Consumer contract

`Medium-Blog/lgt-regularisation` and `Medium-Blog/lgt-representation-geometry` download the file listed in `metadata.yaml` through their `data_sources/california-housing-*.json` contracts, check the SHA-256 and rebuild every table at each run (real-data validation of Parts 10 and 11 of *Generative Modelling Beyond Neural Networks*). `Medium-Blog/lgt-comparative-assessment` reads the same file through `data_sources/california-housing-lgt-comparative-assessment.json` for the real-data run of the Part 12 benchmark.

## Why the bytes are not mirrored

The consumers read a pinned copy whose digest is recorded here, so no bytes are stored in this registry. The copy differs from the StatLib and scikit-learn versions, which is recorded under `resolution`.
