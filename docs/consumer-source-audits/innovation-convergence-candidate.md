# Innovation convergence acquisition review

Proposal: [#366](https://github.com/DiogoRibeiro7/data/issues/366). The consumer is [Portugal low-wage trap](https://github.com/DiogoRibeiro7/Medium-Blog/tree/main/portugal-low-wage-trap).

This recipe fills an identified gap, not an automatic refresh. The existing GDP, population, wages, investment and capital sources are already pinned and are not retrieved from their original providers again.

## Scope

Annual country-year observations, 1995–2024, for Czechia, Germany, Spain, Japan, Poland, Portugal and the United States.

| Source | Measure | Unit |
| --- | --- | --- |
| WDI GB.XPD.RSDV.GD.ZS | Gross domestic expenditure on R&D | % GDP |
| WDI SP.POP.SCIE.RD.P6 | Researchers in R&D (full-time equivalent) | per million residents |
| WDI IP.PAT.RESD | Resident patent applications | count |
| WDI IP.PAT.NRES | Nonresident patent applications | count |
| OECD MSTI G | GERD | % GDP |
| OECD MSTI B | BERD (business-performed) | % GDP |

The OECD API slice follows the [published Data Explorer query](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.STI.STP&df%5Bid%5D=DSD_MSTI%40DF_MSTI&dq=CHN%2BUSA.A.B%2BG.USD_PPP%2BPT_B1GQ.V._Z&pd=2023%2C2024), restricted to the required countries, years and GDP-percentage unit. It retains labelled CSV and observation statuses. WDI retains original JSON and indicator metadata. Source update dates are taken from WDI's response header; the OECD structure identity and available HTTP headers are recorded, not represented as a statistical release date.

## Rights and interpretation

The [WDI series glossary](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/GB.XPD.RSDV.GD.ZS) and [World Bank dataset terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) are the basis for reuse, including original UNESCO UIS and WIPO attribution. The [OECD data terms](https://www.oecd.org/en/about/terms-conditions.html) permit reuse subject to source-specific restrictions and third-party rights; inspect actual metadata before canonical promotion. No automatic licence assertion is generated. GERD from different providers must be compared on overlapping years, not spliced. BERD measures the performing sector, not the funding sector. Patent applications are not grants, patent families, invention quality, or ultimate domestic ownership; filing systems differ across countries. Population normalization should reuse the existing pinned WDI population data.

## Execute and review

```bash
python -m unittest discover -s tests -p test_acquire_innovation_convergence.py -v
python scripts/acquire_innovation_convergence.py --provider wdi --output /tmp/innovation/wdi
python scripts/acquire_innovation_convergence.py --provider oecd --output /tmp/innovation/oecd
```

PRs exercise only synthetic tests. The initial workflow acquired WDI successfully; OECD returned HTTP 404. Subsequent merges that modify the recipe retry OECD only. Manual dispatch explicitly selects the provider; WDI must not be reacquired merely to recover OECD. Each run retains a short-lived review artifact. It does not publish to the registry, R2 or Neon. The candidate manifests record raw file hashes, byte sizes, URLs, UTC times, source identity and coverage, distinguishing absent keys, explicit nulls and zero values. No silent imputation.

Review each successful artifact independently, verify exact hashes and source-specific redistribution terms, record coverage and source vintages, and submit an explicit canonical dataset PR. Use the actual acquisition dates in dataset slugs. Do not commit generated catalogues manually; register the real consumer after its dependency contract and analysis are verified. No article should report candidate figures before these gates.

## Review of 7 December 2026

[Run 47799793355](https://github.com/DiogoRibeiro7/data/actions/runs/47799793355): WDI passed; OECD failed at the HTTP request with 404, before validation. WDI artifact 16051126469 was downloaded and all nine raw file hashes verified. The canonical WDI snapshot is in [the dataset folder](https://github.com/DiogoRibeiro7/data/blob/main/datasets/world-bank-wdi-innovation-convergence-2026-12-07/README.md); the original candidate manifest is retained verbatim. Indicator-specific WDI pages explicitly display CC BY 4.0, with UIS and WIPO attribution.

The [OECD Data Explorer version 1.3 API builder](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.STI.STP&df%5Bid%5D=DSD_MSTI%40DF_MSTI&df%5Bvs%5D=1.3&dq=.A.G%2BT_RS.PT_B1GQ..) exposes the versioned dataflow and unfiltered trailing dimensions for the GDP-percentage unit. The recovery query explicitly pins schema version 1.3, selects B/G and PT_B1GQ, and leaves the price-base/transformation dimensions open for discovery. The validator accepts only V or _Z with no transformation and requires a single consistent dimension pair per measure, unique keys and Portugal/Poland observations. No duplicate is averaged or silently discarded. The exact revised API response is not yet verified; this is a targeted retry, not a confirmed fix. WDI remains unchanged.
