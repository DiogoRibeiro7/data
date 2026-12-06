# Turing Change Point Dataset

Authoritative source record for the benchmark datasets used by `cpd-stress-test` and by the Medium-Blog companion `changepoint-penalty-tcpd`.

- Publisher/repository: The Alan Turing Institute
- Repository: https://github.com/alan-turing-institute/TCPD
- Pinned commit: `e8f19a3635e3b7f1a8aff59ce7f4d9bea17525c0`
- Code licence: MIT
- Data licensing: dataset-specific
- Paper: van den Burg, G. J. J. and Williams, C. K. I. (2020). An Evaluation of Change Point Detection Algorithms. arXiv:2003.06222.

The repository README explicitly distinguishes code licensing from data licensing: the code is MIT-licensed, while individual data files often have their own licences and some series cannot be redistributed because of licensing restrictions.

For that reason this registry does **not** assign MIT to the dataset collection as a whole.

The consuming project may retain small cached JSON files for offline benchmarking only when their individual source/licence terms permit it. The upstream repository remains the authoritative source for provenance and per-series metadata.

`medium_blog` in `metadata.yaml` pins `annotations.json` and the 27 real-world series that the repository distributes itself, each with its size and SHA-256 at the pinned commit. The companion downloads them from that commit and checks every digest. The five synthetic `quality_control` series and the ten series built from their providers are not used.
