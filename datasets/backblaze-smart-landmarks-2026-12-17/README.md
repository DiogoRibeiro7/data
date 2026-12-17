# Backblaze Drive Stats on two landmark days (1 January 2024 and 1 January 2025)

Every drive in Backblaze's data centres on 1 January 2024 and on 1 January 2025, with what its SMART
readings said that day. Source: Backblaze, Hard Drive Data and Stats,
<https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data>. Backblaze asks to be cited as
the source and does not allow the data itself to be sold.

The two zips (`data_Q1_2024.zip` and `data_Q1_2025.zip`, about 1 GB each) are pinned by size and SHA-256
in [`external/backblaze-drive-stats/capture-2026-12-14/inventory.json`](../../external/backblaze-drive-stats/capture-2026-12-14/inventory.json)
and are not stored here. [`scripts/build_backblaze_smart_landmarks.py`](../../scripts/build_backblaze_smart_landmarks.py)
extracts the landmark days, and the workflow
[`build-backblaze-smart-landmarks.yml`](../../.github/workflows/build-backblaze-smart-landmarks.yml)
rebuilds these files from the pinned zips and fails unless the content matches.

## Contents

- 2024-01-01: 274,660 drives, 3 of them with `failure` = 1 that day.
- 2025-01-01: 304,957 drives, 6 of them with `failure` = 1 that day.
- No duplicate serial numbers, short rows or non-integer SMART values on either day.

## Files

`derived/smart_landmark_<day>.csv.gz`, one row per serial number, sorted:

- `serial_number`, `model`, `capacity_bytes` (blank when not positive), `failure` (the flag of that day)
- `datacenter`, `cluster_id`, `vault_id`, `pod_id`: where the drive was
- `smart_<n>_raw` for SMART attributes 1, 3, 4, 5, 7, 9, 10, 12, 183, 184, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 240, 241 and 242: the raw value as an exact integer, blank when the drive does not report it

`derived/smart_landmarks_profile.json`: the zips and daily files with their sizes and checksums, the
header of each day, counts, the number of drives reporting each attribute and the SHA-256 of each
uncompressed CSV.

## Reading notes

The landmark rows describe what was known on that day. The outcome after it (first day with
`failure` = 1, last day seen) is in
[`backblaze-drive-stats-lifetimes-2026-12-14`](../backblaze-drive-stats-lifetimes-2026-12-14/README.md),
joined by serial number. Raw SMART values are vendor-specific: the same attribute number can count
different things, or pack several counters into one number, on drives from different makers, and
several attributes are reported only by some models. The rows include the solid-state boot drives,
which have small capacities and their own attributes. The gzip files are compared after
decompression, so a newer zlib that compresses differently does not fail the rebuild.
