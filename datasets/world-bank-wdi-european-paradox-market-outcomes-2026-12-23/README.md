# World Bank WDI: European Paradox manufacturing and market outcomes, 1995–2024

Five indicators across 33 geographies, including published EU and world aggregates; 4,950 records, 4,263 observed and 687 explicit nulls, no absent keys. Manufacturing value added (constant 2015 and current US dollars), charges for the use of intellectual property (receipts and payments), and high-technology exports as a share of manufactured exports. China's real manufacturing series has only the 2015 observation; Bulgaria's two manufacturing series are all null. High-tech export coverage is 2007–2024. All observation files share WDI lastupdated 2026-12-16.

## Coverage

| Indicator | Concept | Observed | Explicit nulls |
| --- | --- | ---: | ---: |
| [NV.IND.MANF.KD](https://data.worldbank.org/indicator/NV.IND.MANF.KD) | Manufacturing value added (constant 2015 US dollars) | 922 | 68 |
| [NV.IND.MANF.CD](https://data.worldbank.org/indicator/NV.IND.MANF.CD) | Manufacturing value added (current US dollars) | 947 | 43 |
| [BX.GSR.ROYL.CD](https://data.worldbank.org/indicator/BX.GSR.ROYL.CD) | Charges for the use of intellectual property, receipts (BoP, current US dollars) | 894 | 96 |
| [BM.GSR.ROYL.CD](https://data.worldbank.org/indicator/BM.GSR.ROYL.CD) | Charges for the use of intellectual property, payments (BoP, current US dollars) | 906 | 84 |
| [TX.VAL.TECH.MF.ZS](https://data.worldbank.org/indicator/TX.VAL.TECH.MF.ZS) | High-technology exports (% of manufactured exports) | 594 | 396 |

## Provenance and reuse

[Acquisition run 51395848217](https://github.com/DiogoRibeiro7/data/actions/runs/51395848217), artifact 17689536446; recorded archive SHA-256 `108f1fd18765f94623e61c1061ef7e72cfccb214f6a25f1cac6c42b03c3ebb5d`. Manifest and original response bytes are verified against reviewed hashes; WDI release 2026-12-16. See [original manifest](raw/manifest.json). All five WDI indicator pages list CC BY 4.0. Follow the [World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets) and retain original-provider attribution, including IMF Balance of Payments Statistics and UN Comtrade/WITS. Only these WDI-published aggregate responses are registered, not the underlying third-party databases.

## Interpretation limits

Constant-dollar manufacturing measures real growth, not PPP levels. China has only one real manufacturing observation (2015); do not interpolate or calculate its real growth from this series. Bulgaria is missing in both manufacturing series. China's nominal manufacturing coverage is 2004–2024 and the published world denominator covers 1997–2024. Calculate shares only in common observed years; keep the provider EU aggregate separate from national totals. IP charges are cross-border licensing proxies, not total innovation sales, and can reflect multinational tax and ownership structures. High-tech exports are gross trade shares, not domestic value added or technological ownership. Do not average national shares or interpret intra-EU flows as external trade. No direct harmonised innovation-sales or adoption measure is established. The December 16 WDI release differs from earlier November 11 GDP and population snapshots; review compatibility before normalization. No interpolation or zero filling.
