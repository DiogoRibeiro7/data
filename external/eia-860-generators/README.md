# EIA-860 Annual Electric Generator Report

Generator-level data on every US power plant of 1 MW or more: operable, proposed, and retired or canceled generators, with capacity, operating and retirement dates, energy sources and, in separate workbooks, plant, wind and solar details.

- Source: [eia.gov/electricity/data/eia860](https://www.eia.gov/electricity/data/eia860/), one zip per year (`eia860YYYY.zip`).
- Snapshot of the 2025 file, 8 December 2026: `datasets/eia-860-generators-2025-2026-12-08`.

## Rights

U.S. federal government work, public domain. Cite the U.S. Energy Information Administration.

## Data notes

- A plant whose last generator retires drops out of later files, so dating closures needs every year, not only the latest.
- Years up to 2024 are in EIA's archive folder, with stable URLs, and consumers download and verify them by SHA-256.
- The latest year sits in the current folder and moves to the archive when the next year is published. Use the snapshot.

## Consumer contracts

- `Medium-Blog/fossil-plant-closures`: retirement years of US coal and gas generators, 2011-2025, for a survival analysis with left truncation.
- `Medium-Blog/wind-farm-ageing`: operating and retirement years, capacity and uprates of US wind generators (2025 file only).
