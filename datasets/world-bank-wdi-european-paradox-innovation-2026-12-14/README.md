# World Bank WDI: European Paradox innovation supplement, 1995–2024

25 additional geographies including China, UK and EUU; 3,000 records, 2,656 observed, 344 explicit nulls, no absent keys. R&D expenditure, researchers, resident and nonresident patent applications. EUU patent observations are all null. Four identical indicator metadata files are referenced from the original snapshot, not duplicated.

## Provenance

Complements the [original snapshot](../world-bank-wdi-innovation-convergence-2026-12-07/README.md); the requested geography sets are disjoint. [Acquisition run 49343417713](https://github.com/DiogoRibeiro7/data/actions/runs/49343417713), artifact 16784468943, recorded archive SHA-256 `aeb040c578c0d87baac866703f972eb55e6d3877ffbbf8c49d186f1237d2f98f`. Manifest and original source bytes are checked against independently reviewed hashes. WDI source 2, observation lastupdated 2026-11-11; matches original snapshot. See [manifest](raw/manifest.json).

## Reused indicator metadata

- [GB.XPD.RSDV.GD.ZS.metadata.json](../world-bank-wdi-innovation-convergence-2026-12-07/raw/GB.XPD.RSDV.GD.ZS.metadata.json) — SHA-256 `8b86f8208807c1ba1fa83a27f753bc5e59e7fbec115a22aabf574d2449fe22ae`.
- [IP.PAT.NRES.metadata.json](../world-bank-wdi-innovation-convergence-2026-12-07/raw/IP.PAT.NRES.metadata.json) — SHA-256 `70a5e692468f10f31f831d5ec50bcccd2340d5d6fc189217d4ff3ed2021763d9`.
- [IP.PAT.RESD.metadata.json](../world-bank-wdi-innovation-convergence-2026-12-07/raw/IP.PAT.RESD.metadata.json) — SHA-256 `9232b94c638bd64284deaa06e543bec5b9624045b47a9cbc9e396a02ae9c94e0`.
- [SP.POP.SCIE.RD.P6.metadata.json](../world-bank-wdi-innovation-convergence-2026-12-07/raw/SP.POP.SCIE.RD.P6.metadata.json) — SHA-256 `08eb4cad05cde99e4cfe51d15023abd82e6f096c8f5b70eb8c141d6c59ea3f25`.

## Reuse and interpretation

[Source](https://databank.worldbank.org/source/world-development-indicators); [reuse terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets). R&D expenditure and researcher data originate with UNESCO UIS; patent data originate with WIPO. WIPO assumes no responsibility for transformations. Resident/nonresident patent applications are office-based indicators, not unique international inventions or international patent families. EUU has no patent observations; do not construct a unique EU invention count by summing national patent office filings. No interpolation, zero filling, causal attribution or unverified vintage splicing.
