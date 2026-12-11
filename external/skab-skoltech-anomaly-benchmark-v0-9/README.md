# Skoltech Anomaly Benchmark (SKAB) v0.9

[SKAB](https://github.com/waico/SKAB) by Iurii Katser and Vyacheslav Kozitsin
records eight sensors on a water-circulation testbed driven by a centrifugal
pump, once a second: two vibration accelerometers, motor current and voltage,
pressure after the pump, motor body temperature, fluid temperature and volume
flow rate. Version 0.9 has 35 runs: one without anomalies and 34 with one
labelled anomaly each (valve closures at the pump inlet or outlet, leaks and
additions of fluid, rotor imbalance, water added, cavitation, warm water).

The runs were recorded on three days at three clearly different flow levels,
so the dataset contains three operating points. The documentation does not
say how they were set.

## Research use

`medium-blog/pca-monitoring-pumps` downloads the 35 CSV files from GitHub at
commit `b2c0d46` and checks each against a SHA-256 in its `digests.txt`. It
compares a single PCA monitor with monitors that remove the operating point,
leaving one run out at a time.

`medium-blog/lgt-change-point` and `medium-blog/lgt-anomaly-detection` read the
same 35 files with the same digests through `data_sources/skab-lgt-change-point.json`
and `data_sources/skab-lgt-anomaly-detection.json`. They test change and anomaly
detectors built on lifted Gaussian distances against labelled SKAB faults (real-data
validation of Parts 3 and 9 of *Generative Modelling Beyond Neural Networks*).

## Licence and attribution

The repository that contains the data is licensed GPL-3.0. Cite Katser and
Kozitsin (2020), *Skoltech Anomaly Benchmark (SKAB)*, Kaggle,
doi:[10.34740/KAGGLE/DSV/1693952](https://doi.org/10.34740/KAGGLE/DSV/1693952).
