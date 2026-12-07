# World Bank WDI: innovation and economic convergence, 1995–2024

Four WDI source-2 responses, four original indicator metadata responses, and the original acquisition manifest. Requested annual grid: Czechia, Germany, Spain, Japan, Poland, Portugal and the United States, 1995–2024.

This immutable snapshot fills a gap identified by [proposal #366](https://github.com/DiogoRibeiro7/data/issues/366) for [Medium-Blog/portugal-low-wage-trap](https://github.com/DiogoRibeiro7/Medium-Blog/tree/main/portugal-low-wage-trap). Existing GDP and population data are not duplicated here.

## Source and coverage

| Indicator | Unit | Non-null / requested | Coverage |
| --- | --- | ---: | --- |
| [GB.XPD.RSDV.GD.ZS](https://data.worldbank.org/indicator/GB.XPD.RSDV.GD.ZS) | R&D expenditure, % GDP | 196 / 210 | All seven countries, 1996–2023 |
| [SP.POP.SCIE.RD.P6](https://data.worldbank.org/indicator/SP.POP.SCIE.RD.P6) | Researchers per million people | 195 / 210 | 1996–2023; US through 2022 |
| [IP.PAT.RESD](https://data.worldbank.org/indicator/IP.PAT.RESD) | Resident patent applications, count | 210 / 210 | All seven countries, 1995–2024 |
| [IP.PAT.NRES](https://data.worldbank.org/indicator/IP.PAT.NRES) | Nonresident patent applications, count | 210 / 210 | All seven countries, 1995–2024 |

840 requested cells, 811 observed, 29 explicit nulls, no absent keys. No interpolation or zero filling. All four observation responses carry WDI lastupdated 2026-11-11. The underlying UIS and WIPO release histories may differ from that WDI-wide stamp.

## Integrity and acquisition

Acquired by [workflow run 47799793355](https://github.com/DiogoRibeiro7/data/actions/runs/47799793355) on 2026-12-07. Artifact 16051126469 archive SHA-256: `2f87174bc191219481995476e5e3ae65914f62bea87ac788ee407aa98ae088a1`. Every uncompressed file was verified against its SHA-256 in the original manifest. All nine committed files were checked against Git blob identities calculated from the original downloaded bytes. Raw JSON and the manifest are preserved byte for byte; the acquisition manifest's original candidate status is historical evidence, not the current canonical decision.

Original retrieval timestamps, URLs, response headers, dimensions and coverage are in [raw/manifest.json](raw/manifest.json). [metadata.yaml](metadata.yaml) records the verified SHA-256 of every file and the WDI observation release stamp.

## Attribution and limitations

All four linked WDI indicator pages explicitly display CC BY 4.0. Follow the [World Bank dataset terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) and cite the original providers: UNESCO Institute for Statistics for R&D expenditure and researchers, and World Intellectual Property Organization (WIPO Patent Report: Statistics on Worldwide Patent Activity) for patent applications. WIPO disclaims responsibility for transformations of its data. The source metadata is retained.

GERD combines expenditure performed across business, government, higher education and private nonprofit institutions; it does not identify business-performed R&D separately. Researchers per million measures research personnel, not the quality of research or commercial output. Patent application counts are not grants, patent families, unique inventions, or ultimate domestic ownership. Filing office, route and residence conventions affect comparisons. Use the existing pinned WDI population series for per-capita normalization, verify common years, and do not infer causal effects from these indicators.

The OECD BERD acquisition failed separately (HTTP 404). It is not part of this snapshot. No OECD series is represented as acquired or canonical here. The first downstream consumer will be registered when its exact dependency contract and implementation are merged and verified; the adoption exemption records that sequencing.
