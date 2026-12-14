# GCAT: General Catalog of Artificial Space Objects

Jonathan C. McDowell's catalogue of every artificial object tracked in space, the database behind Jonathan's Space Report. This record covers the Standard Satellite Catalog, one row per phase of each object in the US satellite catalog, in two files: `satcat` (catalog numbers below 70000) and `satcat100k` (Space Force catalog numbers from 100000, used for new objects once the numbers below 70000 were used up).

- Source: [GCAT](https://planet4589.org/space/gcat/), files [`tsv/cat/satcat.tsv`](https://planet4589.org/space/gcat/tsv/cat/satcat.tsv) and [`tsv/cat/satcat100k.tsv`](https://planet4589.org/space/gcat/tsv/cat/satcat100k.tsv), column descriptions in the [object catalog documentation](https://planet4589.org/space/gcat/web/cat/cols.html).
- Snapshot: `datasets/gcat-satcat-2026-12-14` (release 1.8.9 of 6 November 2026, data update of 13 December 2026).

## Rights

Creative Commons Attribution 4.0 (CC BY 4.0). Cite as: data from GCAT (J. McDowell, planet4589.org/space/gcat). Full form: McDowell, Jonathan C., 2020. General Catalog of Artificial Space Objects, Release 1.8.9, https://planet4589.org/space/gcat.

## Data notes

- `LDate` is the launch date, `SDate` the start of the phase and `DDate` its end, usually reentry. A blank `DDate` means the phase continues.
- `Status` codes the event that ends the phase. Dates use GCAT's vague-date format, with a `?` where the value is uncertain.
- Measurement columns have companion flag columns, where `?` marks an estimate.
- Objects catalogued after the US catalog numbers reached the 70000 range carry numbers of 100000 and above and are in `satcat100k.tsv`. An analysis of recent launches needs both files.
- The catalogue is revised continuously, so analyses pin a dated snapshot.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 5 of the survival series, parametric and accelerated failure time models, and extrapolation, on Starlink satellites' time to reentry.
