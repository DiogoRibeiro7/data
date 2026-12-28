# UNSD SNAAMA: European Paradox real manufacturing, 1995–2024

Manufacturing (ISIC D, item 12), constant 2020 US dollars, series 24, 31 economies: 921 observed positive country-year values out of 930 requested. China (mainland) covers 2004–2024; nine earlier keys are absent, not null or zero. All other economies, including the fixed EU-27 members, cover 1995–2024. The 991 manufacturing footnotes document classification and valuation differences.

## Coverage

| Geography | Observed | Absent | First–last |
| --- | ---: | ---: | --- |
| China (mainland) | 21 | 9 | 2004–2024 |
| Each other economy (30) | 30 | 0 | 1995–2024 |
| Total | 921 | 9 | 1995–2024 |

Fixed EU-27 completeness spans 1995–2024; the joint comparison window with China, US and Portugal is 2004–2024. The EU-27 total is not an API-published EU aggregate; compute it only from complete national observations.

## Provenance and reuse

[Acquisition run 52371190702](https://github.com/DiogoRibeiro7/data/actions/runs/52371190702), artifact 18083150076; archive SHA-256 `699488e7cc6883c136f03ede91cc0741f499bdb90f666dc0341fc55e8887263c`. Release 2026-01-28T00:00:00. The [manifest](raw/manifest.json) records every original file, request, response and hash. The two release responses are identical; only [one copy](raw/release.json) is stored. The response includes all 7,431 activity rows returned by API series 24, not just manufacturing. The two derived CSVs are byte-identical to the reviewed candidate projections. Follow the [UNdata reuse terms](https://data.un.org/Host.aspx?Content=UNdataUse) and cite the publisher.

## Source notes and interpretation

The 991 manufacturing footnotes consist of 910 notes about recycling/publishing exclusions, 51 about inclusion of taxes net of subsidies (China 2004–2024, US 1995–2024), and 30 about producer-price valuation (Japan 1995–2024). China's exclusion note is recorded only for 2015–2024; this is a change in documented notes, not proof of a structural break. See the [source footnotes](derived/manufacturing-footnotes.csv). No observation-level notes are populated in this response. The database includes UNSD estimates and uses exchange-rate conversions; national valuation and classification differences limit cross-country level comparisons. Compare within-source real indices on common observed endpoints and test sensitivity to 2015 start. Do not splice WDI constant-2015-dollar and UNSD constant-2020-dollar levels. Do not treat nine absent Chinese years as zero, infer values, or assume the two statistical sources are independent measurements.
