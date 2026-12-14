# Backblaze Drive Stats, one row per drive (April 2013 to June 2026)

Reduction of the Backblaze Drive Stats daily files to one row per drive, for survival analysis of
hard drives and SSDs by model, capacity and age. Source: Backblaze, Hard Drive Data and Stats,
<https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data>. Backblaze asks to be
cited as the source and does not allow the data itself to be sold.

The 45 zips (`data_2013.zip` to `data_Q2_2026.zip`, about 35 GB) are pinned by size and SHA-256 in
[`external/backblaze-drive-stats/capture-2026-12-14/inventory.json`](../../external/backblaze-drive-stats/capture-2026-12-14/inventory.json)
and are not stored here. [`scripts/reduce_backblaze_drive_stats.py`](../../scripts/reduce_backblaze_drive_stats.py)
reduces them, and the workflow
[`build-backblaze-drive-lifetimes.yml`](../../.github/workflows/build-backblaze-drive-lifetimes.yml)
rebuilds these files from the pinned zips and fails unless every byte matches.

## Contents

- 744,525,683 daily rows on 4,830 days from 2013-04-10 to 2026-06-30, reduced to 512,600 serial numbers.
- 33,566 drives have a day with `failure` = 1. 1,212 of them have rows after that day, and 57 have more than one such row.
- 13,079 drives changed model string over time (for example Hitachi to HGST), and 447 never reported power-on hours.
- Three days (2014-11-02, 2015-11-01, 2017-01-30) have a daily file with no drives. 7 rows without a serial number were skipped.

## Files

`derived/drive_lifetimes_<year>.csv`, by the year the drive was first seen (2013 includes every drive
already in service when the data begin), sorted by serial number:

- `serial_number`, `model` (at the last observation), `models_seen` (every model string, joined by `|`, only when it changed)
- `capacity_bytes`: last positive capacity reported, blank if none
- `first_date`, `last_date`, `days_observed`: first and last day with a row, and the number of days with a row
- `failure_date`, `failure_rows`: first day with `failure` = 1 (blank if none) and the number of such rows
- `poh_first`, `poh_first_date`, `poh_last`, `poh_last_date`: power-on hours (SMART 9 raw) at the first and last observation that reported a non-negative value, and their days

`derived/daily_counts.csv`: drives with a row and drives with `failure` = 1 on each day.

`derived/drive_stats_profile.json`: the 45 zips (size, SHA-256, days, rows, drives, failure rows,
skipped rows), the 12 header variants with their columns, and the totals above.

## Reading notes

A drive appears in the data from its first day in a Backblaze data centre or from 10 April 2013,
whichever is later, so drives first seen in 2013 often entered at an advanced age. Power-on hours
give the age at entry. Backblaze removes a failed drive after the day with `failure` = 1. Drives
that leave without that flag were retired or migrated, which censors them. SMART 9 is reported in
hours by most models, but not by every model and firmware, so age from power-on hours should be
checked against the calendar.
