# EIA-923 Power Plant Operations Report (net generation by plant)

Annual net generation and fuel consumption by plant, prime mover and energy source, from Form EIA-923 (2008 onward) and its predecessors EIA-906 and EIA-920 (2001-2007).

- Source: [eia.gov/electricity/data/eia923](https://www.eia.gov/electricity/data/eia923/), one zip per year (`f906920_YYYY.zip`, `f923_YYYY.zip`).
- Snapshot of the 2025 file, 8 December 2026: `datasets/eia-923-generation-2025-2026-12-08`.

## Rights

U.S. federal government work, public domain. Cite the U.S. Energy Information Administration.

## Data notes

- Years up to 2024 are in EIA's archive folder, with stable URLs, and consumers download and verify them by SHA-256.
- The latest year sits in the current folder and moves to the archive when the next year is published. Use the snapshot.
- Header rows and column names differ between years, and the 2001-2007 files come from a different form.

## Consumer contracts

- `Medium-Blog/wind-farm-ageing`: net generation of US wind plants by year, 2001-2025, for a mixed-effects model of output against age.
