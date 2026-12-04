# San Francisco AIDS diagnoses, deaths and persons living with AIDS, 1980-2025

Table 10 of the San Francisco Department of Public Health [Preliminary HIV Surveillance Annual Report 2025](https://media.api.sf.gov/documents/Preliminary_HIV_Surveillance_Annual_Report_2025_post.pdf), *Diagnoses of HIV infection stage 3 (AIDS), AIDS deaths and persons living with AIDS by year, San Francisco, 1980-2025*. Transcribed by hand on 4 December 2026 because the PDF could not be downloaded from the compiling environment, so the original is not stored here.

## File

| File | Rows | Columns | Content |
| --- | ---: | ---: | --- |
| `raw/sf_aids_by_year_1980_2025.csv` | 46 | 4 | year, AIDS diagnoses, deaths among persons diagnosed with AIDS, persons living with AIDS |

SHA-256 checksums are in `metadata.yaml`.

## Checks on the transcription

- The column sums equal the totals printed in the table, 30,645 diagnoses and 22,419 deaths.
- Every year satisfies living(t) = living(t-1) + diagnoses(t) - deaths(t), starting from 3 in 1980.

## Interpretation

- Deaths are deaths from any cause among persons ever diagnosed with AIDS, by year of death. They are not deaths coded to AIDS on the death certificate.
- Counts refer to persons who lived in San Francisco when they were diagnosed. People who moved to the city after diagnosis are not counted, and people who left are.
- The report marks 2025 as incomplete. Cases and deaths are reported late, so each annual vintage revises earlier years slightly. The numbers belong to this vintage.

## Consumers

- `DiogoRibeiro7/Medium-Blog`, folder `san-francisco-dance-floor` (contract `data_sources/sfdph-aids-cases-deaths-1980-2025-2026-12-04.json`).
