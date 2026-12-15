# MIT Election Data and Science Lab: 2024 precinct returns

Precinct-level returns of the 5 November 2024 general election, one zip file per state and the District of Columbia (`individual_states/*24.zip`, 51 files, 124 MB), from the MEDSL repository `MEDSL/2024-elections-official` at commit `df53108`. Citation and office-level datasets: [Harvard Dataverse, 2024 precincts](https://dataverse.harvard.edu/dataverse/2024_precincts).

## Consumer contract

`Medium-Blog/house-votes-seats-gerrymandering` downloads the 51 files, checks the SHA-256 of each against `metadata.yaml`, and aggregates the U.S. House rows to the 435 districts. Fixes it applies, documented in its `build_returns.py`: bookkeeping rows in the candidate column, TOTAL rows next to by-mode rows, Bergen County municipal totals, spelling variants, missing party labels in NJ-3, TX-18 flagged as a special election, and two unopposed seats not printed on the ballot (FL-20, OK-3). The aggregated table reproduces the official 215-220 division of the House.

## Why the bytes are not mirrored

The repository states no licence of its own; the Dataverse terms apply. See the `resolution` block.
