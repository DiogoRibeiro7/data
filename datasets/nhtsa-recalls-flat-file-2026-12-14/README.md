# NHTSA Office of Defects Investigation: safety recall campaigns, flat file (snapshot of 2026-12-14)

Source: National Highway Traffic Safety Administration (NHTSA), US Department of Transportation, https://www.nhtsa.gov/nhtsa-datasets-and-apis. Licence: [US public domain (work of the US federal government, 17 U.S.C. 105)](https://www.usa.gov/publicdomain/label/1.0/).

## Why the bytes are stored here

Consumers used to download these files from the live host, which can change or remove them. These are the exact files listed in the consumer contract, downloaded on 2026-12-14 and checked against it (some differed from the earlier pins, see `metadata.yaml`). The live-host history stays in [`external/nhtsa-recalls-flat-file`](../../external/nhtsa-recalls-flat-file/).

## Files

3 files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.

## Data notes

- Each zip holds one tab-separated text file without a header row (`FLAT_RCL_PRE_2010.txt`, 83,786,559 bytes, and `FLAT_RCL_POST_2010.txt`, 314,970,165 bytes, Windows line endings). The 29 fields, in order, are described in `RCL.txt`. Text is UTF-8, almost all of it ASCII. In this snapshot, 331,034 records have 29 fields and 5 lines are empty.
- `RCLTYPECD` separates vehicle (`V`), equipment (`E`), tire (`T`) and child restraint (`C`) reports. `RCDATE` is the date NHTSA received the Part 573 defect or noncompliance report, in `YYYYMMDD`. `YEARTXT` is the model year, `9999` when unknown.
- A campaign (`CAMPNO`) appears once for each make, model and model year it affects, and again for each recalled component (`RCL_CMPT_ID`), so counts of campaigns need deduplication.
- Cite: National Highway Traffic Safety Administration, Office of Defects Investigation, recalls flat file.

## Consumers

`medium-research-lab/survival-analysis-for-data-scientists`, through the contract named in `metadata.yaml`. See `consumers/`.
