# OECD MSTI: innovation and economic convergence, 1995–2024

One immutable labelled SDMX-CSV response containing gross domestic expenditure on R&D (GERD, measure G) and business enterprise expenditure on R&D (BERD, measure B), both expressed as a percentage of GDP (PT_B1GQ). The natural key is country, measure and year within the selected dimensions. Annual data for Czechia, Germany, Spain, Japan, Poland, Portugal and the United States, 1995–2024.

This snapshot complements the existing [World Bank WDI innovation data](../world-bank-wdi-innovation-convergence-2026-12-07/README.md) for proposal [#366](https://github.com/DiogoRibeiro7/data/issues/366) and [Medium-Blog/portugal-low-wage-trap](https://github.com/DiogoRibeiro7/Medium-Blog/tree/main/portugal-low-wage-trap). It fills the business-performed R&D gap; existing sources are not reacquired.

## Source and coverage

- [OECD Main Science and Technology Indicators](https://www.oecd.org/en/data/datasets/main-science-and-technology-indicators.html), dataflow OECD.STI.STP:DSD_MSTI@DF_MSTI(1.3).
- Annual, PT_B1GQ, PRICE_BASE=_Z, TRANSFORMATION=_Z, UNIT_MULT=0. Both price-base and transformation labels are Not applicable. Values are percentages, not fractions.
- 210 observations per measure, 420 total; all requested cells observed. No imputation.
- Primary OBS_STATUS: 312 blank, 26 B (time series break), 44 D (definition differs), 22 E (estimated), 16 P (provisional). Additional status columns are also retained, so these counts do not exhaust all flagged values.
- Preserve and report flags, especially breaks and definition differences. Do not equate complete coverage with final or perfectly comparable data.

## Acquisition and byte identity

Acquired by [workflow 47836558991](https://github.com/DiogoRibeiro7/data/actions/runs/47836558991) on 2026-12-07, after the targeted OECD retry. Artifact 16065863357 archive SHA-256: `cbe7a397954f1c48efa5d92f2259393b75787a41911be7680642cb94cb5cc36b`. Both files were checked against their SHA-256 values calculated from the downloaded archive; the CSV also matches the original acquisition manifest. Remote Git blob IDs were compared with IDs calculated from the original bytes. The exact CSV CRLF line endings are preserved by a dataset-specific .gitattributes rule.

[raw/manifest.json](raw/manifest.json) records the query, retrieval timestamp, HTTP headers, structure version, primary flags and cell coverage. [metadata.yaml](metadata.yaml) pins both file digests. The HTTP Last-Modified header is not a verified statistical release date, and dataflow version 1.3 identifies the SDMX structure, not the vintage of every observation.

## Reuse and interpretation

The OECD [terms and conditions, section 3 (Data)](https://www.oecd.org/en/about/terms-conditions.html) permit reuse and distribution with attribution except where additional restrictions apply. The official MSTI description identifies expenditure indicators as derived from the joint OECD/Eurostat R&D statistics collection. The selected GERD and BERD data do not identify a separate third-party commercial source or restriction. Cite OECD MSTI and the joint collection, retain provider attribution and do not imply OECD endorsement.

GERD combines R&D performed in all domestic institutional sectors; BERD is R&D performed in the business enterprise sector regardless of funding source. BERD/GERD describes the business-performed share, not the private-financed share. R&D expenditure is an input, not a measure of commercial success, invention quality or automation adoption. Compare OECD GERD with WDI GERD in common observed years, retain both vintages and never splice their levels silently. Observational country-year comparisons do not establish causal effects.

The first companion consumer will register exact canonical paths, hashes and the merged registry revision after verified integration. The adoption exemption documents this sequencing.
