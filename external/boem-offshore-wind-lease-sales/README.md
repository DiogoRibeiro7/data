# BOEM offshore wind lease sales

The Bureau of Ocean Energy Management sells leases for offshore wind development on the outer continental shelf by multiple-round ascending auctions. It publishes a table of every competitive offshore wind lease sale since 2013 (acres offered and leased, minimum bid, winning bid and its cash part), the round-by-round results of the sales held since 2018, and a lease and grant page with the current lessee and status (active, relinquished, cancelled) of every renewable energy lease. Material produced by federal agencies is generally in the public domain ([BOEM copyright notice](https://www.boem.gov/copyright)).

## Consumer contract

`Medium-Blog/wind-auctions-winners-curse` downloads and checks against `metadata.yaml`:

- the competitive lease sale table (`Swiler Table`, updated 3 April 2025),
- the lease and grant page (updated 30 September 2026),
- the round-by-round results of ATLW-4A (Massachusetts, December 2018), ATLW-8 (New York Bight, February 2022, version 2), ATLW-9 (Carolina Long Bay, May 2022), PACW-1 (California, December 2022), GOMW-1 (Gulf, August 2023) and ATLW-10 (Central Atlantic, August 2024).

The consumer reads the four layouts of the round-by-round PDFs and checks that every winning bid in the sale table appears among the bids it reads.

## Snapshot

BOEM is the authoritative source. The round-by-round PDFs do not change, but the sale table and the lease page are revised in place, so their pins stop matching at the next update. All of the files are federal works, and the pinned bytes of the eight files are stored, unmodified, in [`datasets/boem-offshore-wind-lease-sales-2026-12-06`](../../datasets/boem-offshore-wind-lease-sales-2026-12-06/).
