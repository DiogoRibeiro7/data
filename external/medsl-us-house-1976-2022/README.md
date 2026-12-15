# MIT Election Data and Science Lab: U.S. House 1976-2022

Candidate-level returns for every U.S. House general election from 1976 to 2022, one row per candidate, party line and district (MEDSL dataset version 20230706, [doi:10.7910/DVN/IG0UN2](https://doi.org/10.7910/DVN/IG0UN2), CC0 1.0). The consumer reads the copy that the TidyTuesday project mirrored on 7 November 2023 (`data/2023/2023-11-07/house.csv`), pinned to commit `b4a59a5` of `rfordatascience/tidytuesday`, because it is a single file that a script can fetch and check.

## Consumer contract

`Medium-Blog/house-votes-seats-gerrymandering` downloads the file at the pinned commit, checks its size and SHA-256 against `metadata.yaml`, and rebuilds its district table at every run. Known issues the consumer handles: fusion candidates appear once per party line (summed by candidate); Louisiana and Georgia runoffs and court-ordered specials (Texas 1996 and 2006) need rules documented in its `build_returns.py`.

## Why the bytes are not mirrored

MEDSL remains the authoritative publisher; the mirror is pinned by commit and checksum, so a copy here adds nothing.
