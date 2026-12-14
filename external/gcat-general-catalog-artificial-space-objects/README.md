# GCAT: General Catalog of Artificial Space Objects

Jonathan C. McDowell's catalogue of every artificial object tracked in space, the database behind Jonathan's Space Report. This record covers the Standard Satellite Catalog (`satcat`), one row per phase of each object in the US satellite catalog.

- Source: [GCAT](https://planet4589.org/space/gcat/), file [`tsv/cat/satcat.tsv`](https://planet4589.org/space/gcat/tsv/cat/satcat.tsv), column descriptions in the [object catalog documentation](https://planet4589.org/space/gcat/web/cat/cols.html).
- Snapshot: `datasets/gcat-satcat-2026-12-14` (release 1.8.9 of 6 November 2026, data update of 13 December 2026).

## Rights

Creative Commons Attribution 4.0 (CC BY 4.0). Cite as: data from GCAT (J. McDowell, planet4589.org/space/gcat). Full form: McDowell, Jonathan C., 2020. General Catalog of Artificial Space Objects, Release 1.8.9, https://planet4589.org/space/gcat.

## Data notes

- `LDate` is the launch date, `SDate` the start of the phase and `DDate` its end, usually reentry. A blank `DDate` means the phase continues.
- `Status` codes the event that ends the phase. Dates use GCAT's vague-date format, with a `?` where the value is uncertain.
- Measurement columns have companion flag columns, where `?` marks an estimate.
- Space Force catalog numbers of 100000 and above are in a separate file, `satcat100k.tsv`, not part of this snapshot.
- The catalogue is revised continuously, so analyses pin a dated snapshot.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 5 of the survival series, parametric and accelerated failure time models, and extrapolation, on Starlink satellites' time to reentry.
