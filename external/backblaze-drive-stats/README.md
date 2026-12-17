# Backblaze Drive Stats

Daily records of every drive in Backblaze's data centres since April 2013, published by Backblaze at
<https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data>. Each day is one CSV with
one row per drive: date, serial number, model, capacity in bytes, a failure flag (1 on the last day
of a drive that failed) and raw and normalised SMART attributes. The columns change over time, and
Backblaze publishes schema files next to the zips.

The data are free to use. Backblaze asks users to cite Backblaze as the source, to accept that they
alone are responsible for how they use the data, and not to sell the data itself.

## Pinned files

The 45 zips, from `data_2013.zip` to `data_Q2_2026.zip`, are downloaded from
`https://f001.backblazeb2.com/file/Backblaze-Hard-Drive-Data/<name>`. Together they hold about
35 GB, so they are not stored in this registry or its mirror. Their sizes and SHA-256 are pinned in
[`capture-2026-12-14/inventory.json`](capture-2026-12-14/inventory.json), recorded by the first run
of [`build-backblaze-drive-lifetimes.yml`](../../.github/workflows/build-backblaze-drive-lifetimes.yml)
on 14 December 2026.

## Derived datasets

[`backblaze-drive-stats-lifetimes-2026-12-14`](../../datasets/backblaze-drive-stats-lifetimes-2026-12-14/)
keeps one row per drive (first and last day seen, model, capacity, failure day, power-on hours at
the first and last observation) and the number of drives and failures per day, built by
[`scripts/reduce_backblaze_drive_stats.py`](../../scripts/reduce_backblaze_drive_stats.py). The
workflow rebuilds it from the pinned zips on every change and fails unless the bytes match.

[`backblaze-smart-landmarks-2026-12-17`](../../datasets/backblaze-smart-landmarks-2026-12-17/)
keeps every drive in service on 1 January 2024 and on 1 January 2025 with its model, capacity,
location and 27 raw SMART attributes, taken from `data_Q1_2024.zip` and `data_Q1_2025.zip` by
[`scripts/build_backblaze_smart_landmarks.py`](../../scripts/build_backblaze_smart_landmarks.py).
Its workflow, [`build-backblaze-smart-landmarks.yml`](../../.github/workflows/build-backblaze-smart-landmarks.yml),
checks both zips against the same inventory and rebuilds the files on every change.

## Citation

Backblaze, Hard Drive Data and Stats (Drive Stats), https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data.
