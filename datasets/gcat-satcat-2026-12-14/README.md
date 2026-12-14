# GCAT: General Catalog of Artificial Space Objects (Jonathan C. McDowell), Standard Satellite Catalog (snapshot of 2026-12-14)

Source: Jonathan C. McDowell, planet4589.org, https://planet4589.org/space/gcat/. Licence: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## Why the bytes are stored here

Consumers used to download these files from the live host, which can change or remove them. These are the exact files listed in the consumer contract, downloaded on 2026-12-14 and checked against it (some differed from the earlier pins, see `metadata.yaml`). The live-host history stays in [`external/gcat-general-catalog-artificial-space-objects`](../../external/gcat-general-catalog-artificial-space-objects/).

## Files

2 files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.

## Data notes

- `satcat.tsv` holds objects with US catalog numbers below 70000 (69,999 rows in this snapshot). `satcat100k.tsv` holds objects catalogued with Space Force numbers from 100000 (1,651 rows, 1,603 of them launched in 2026, the rest older objects catalogued late). An analysis of recent launches needs both files. Both start with a `#JCAT` header line and a `# Updated` stamp (14 December 2026, 00:12 UTC).
- One row per phase. `LDate` is the launch date, `DDate` the end of the phase (`-` while it continues) and `Status` the event that ends it (`R` reentered, `O` still in orbit). Dates use GCAT's vague-date format, and a `?` marks an uncertain time.
- Byte 8 of `Type` is GCAT's status flag for payloads, including megaconstellation satellites: `O` active in operational orbit, `R` active lowering to reentry, `M` failed in orbit and decaying, `F` failed before reaching the operational orbit, `L` removed far from the constellation.
- Cite as: data from GCAT (J. McDowell, planet4589.org/space/gcat), release 1.8.9.

## Consumers

`medium-research-lab/survival-analysis-for-data-scientists`, through the contract named in `metadata.yaml`. See `consumers/`.
