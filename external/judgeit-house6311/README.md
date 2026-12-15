# House elections 1896-1992 by district (ICPSR 6311, via JudgeIt)

District-level two-party Democratic vote share and turnout for U.S. House elections, 1896-1992, as packaged in the `house6311` data object of the JudgeIt R package 1.5.1 (Gelman, King and Thomas), from ICPSR study 6311. The consumer reads `data/house6311.RData` from the CRAN mirror `cran/JudgeIt` at commit `88fe1b5`.

## Consumer contract

`Medium-Blog/house-votes-seats-gerrymandering` uses the 1972 and 1974 elections only, which MEDSL does not cover. It checks the SHA-256 recorded in `metadata.yaml`. The data leave the share missing where no votes were printed (unopposed candidates in Arkansas and Florida, fusion-only races in New York) or where a third candidate won; the consumer fixes five winners against the official party division of the House.

## Why the bytes are not mirrored

The package is GPL, but the data come from ICPSR 6311, whose terms of use govern redistribution; see the `resolution` block.
