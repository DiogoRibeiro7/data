# NHTSA recalls flat file

The National Highway Traffic Safety Administration's file of safety recall campaigns: one record per campaign and affected make, model and model year.

- Source: [NHTSA datasets and APIs](https://www.nhtsa.gov/nhtsa-datasets-and-apis), recalls flat files [`FLAT_RCL_PRE_2010.zip`](https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_PRE_2010.zip) and [`FLAT_RCL_POST_2010.zip`](https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip), with the data dictionary [`RCL.txt`](https://static.nhtsa.gov/odi/ffdd/rcl/RCL.txt).
- Snapshot: `datasets/nhtsa-recalls-flat-file-2026-12-14`.

## Rights

Work of the US federal government, in the public domain in the United States. Cite NHTSA, Office of Defects Investigation, recalls flat file.

## Data notes

- The archives hold tab-separated text without a header row. The field order and meaning are in `RCL.txt`.
- A campaign appears once for each make, model and model year it affects, so campaigns must be deduplicated before counting.
- NHTSA updates the files daily. Analyses pin a dated snapshot.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 6 of the survival series, recurrent events, on repeated recalls of the same make, model and model year.
