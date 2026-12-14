# FORCE 2020 well logs: the 20 test wells

Bormann, P., Aursand, P., Dilib, F., Manral, S. and Dischington, P. (2020). *FORCE 2020 Well well log and lithofacies dataset for machine learning competition*. Zenodo, [doi:10.5281/zenodo.4351156](https://doi.org/10.5281/zenodo.4351156). Wireline logs from wells on the Norwegian continental shelf, slightly cleaned and partially despiked for the FORCE 2020 lithology competition; the original logs come from the Norwegian government under the Norwegian Licence for Open Government Data (NLOD 2.0). The consumer reads the leaderboard and hidden test files of the competition repository at a pinned commit, 20 wells in all.

## Consumer contract

`Medium-Blog/lgt-pde-solutions` downloads the two files listed in `metadata.yaml` through `data_sources/force-2020-lgt-pde-solutions.json`, checks each SHA-256, cuts the deep resistivity log into 64-sample windows and rebuilds every table at each run (real-data validation of Part 8 of *Generative Modelling Beyond Neural Networks*). `Medium-Blog/lgt-comparative-assessment` reads the same files through `data_sources/force-2020-lgt-comparative-assessment.json` and uses eight logs of individual depth samples for the real-data run of the Part 12 benchmark.

## Why the bytes are not mirrored

The files are 62 MB and published with attribution terms by the competition organisers; the consumer reads pinned copies whose digests are recorded here, so no bytes are stored in this registry.
