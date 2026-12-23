# European Paradox: market outcomes acquisition design

This scope supplements registered R&D, researcher, publication and patent snapshots
with the missing World Development Indicators for industrial scaling and cross-border
commercialisation. It does not duplicate GDP, population or manufacturing as a
percentage of GDP already stored in the shared registry.

| Indicator | Concept | Use |
| --- | --- | --- |
| [NV.IND.MANF.KD](https://data.worldbank.org/indicator/NV.IND.MANF.KD) | Manufacturing value added, constant 2015 US dollars | Real growth within an economy |
| [NV.IND.MANF.CD](https://data.worldbank.org/indicator/NV.IND.MANF.CD) | Manufacturing value added, current US dollars | Same-year shares of world nominal manufacturing output |
| [BX.GSR.ROYL.CD](https://data.worldbank.org/indicator/BX.GSR.ROYL.CD) | Charges for use of IP, receipts, BoP current US dollars | Cross-border licensing receipts |
| [BM.GSR.ROYL.CD](https://data.worldbank.org/indicator/BM.GSR.ROYL.CD) | Charges for use of IP, payments, BoP current US dollars | Cross-border licensing payments |
| [TX.VAL.TECH.MF.ZS](https://data.worldbank.org/indicator/TX.VAL.TECH.MF.ZS) | High-technology exports, percentage of manufactured exports | Export composition, not domestic value added |

Each indicator requests 33 geographies (EU27 members, published EU aggregate,
US, China, UK, Japan and the published world aggregate) for 1995–2024. The
4,950 requested cells are a target grid, not a promise of coverage. High-tech
exports have a shorter published series. EU and world aggregate coverage is
audited separately; a missing aggregate is never replaced with an unweighted
country mean. World nominal manufacturing observations are required for
the global-share calculation. The provider pages list CC BY 4.0; preserve
original source metadata, attribution and provider-specific exceptions before
canonical registration.

Reuse [GDP-resilience](https://github.com/DiogoRibeiro7/data/blob/c97c4e44ba4f42734de167497ea619c5db3de56e/datasets/world-bank-wdi-gdp-resilience-2026-11-26/metadata.yaml)
for GDP, population and manufacturing share; reuse the [Part 1 WDI snapshot](https://github.com/DiogoRibeiro7/data/blob/c97c4e44ba4f42734de167497ea619c5db3de56e/datasets/world-bank-wdi-european-paradox-2026-12-09/metadata.yaml) for
real output context. Check vintage and denominator compatibility instead of
refreshing all earlier inputs. Preserve provider aggregates, exact raw
bytes, explicit nulls, observation flags and signed IP corrections.

IP payments and receipts reflect cross-border use of intellectual property,
including intragroup transactions. They do not measure total commercial
revenues or prove the origin of inventions. Gross high-tech exports do not
measure technological ownership, domestic value added or local innovation.
Do not add national trade flows to a published EU aggregate or interpret
intra-EU transactions as external EU trade.

## Direct commercialisation remains a separate measurement question

The [OECD Business Innovation Statistics](https://www.oecd.org/en/data/datasets/business-innovation-statistics-and-indicators.html)
include innovation outcomes and turnover indicators; the 2026 edition covers
2020–2022, rather than a harmonised 1995–2024 time series. Verify comparable
geography, firm populations, industry coverage, reference periods, aggregation,
and reuse rights before incorporating a survey measure. The registry already
has external-only records for [OECD venture capital](https://github.com/DiogoRibeiro7/data/blob/c97c4e44ba4f42734de167497ea619c5db3de56e/external/oecd-venture-capital-investments/metadata.yaml)
and [high-growth enterprises](https://github.com/DiogoRibeiro7/data/blob/c97c4e44ba4f42734de167497ea619c5db3de56e/external/oecd-sdbs-high-growth-enterprises/metadata.yaml);
redistribution remains unresolved, so do not mirror those bytes by default.

No direct harmonised measure of realised innovation sales or adoption across
all target regions is established by this acquisition. Treat licensing and
exports as proxies, not as evidence resolving the commercialisation claim.

## Run and review

The existing innovation acquisition workflow requests only WDI market
indicators automatically on merge. Historical scopes are explicit dispatch
options. Review exact artifacts and coverage, licences, source release,
and country/year keys before canonical promotion. No manuscript-specific
downloader or private archive credentials are introduced.
