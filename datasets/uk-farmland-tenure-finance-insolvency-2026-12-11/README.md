# UK: farmland tenure, farm balance sheets and company insolvencies by industry, retrieved 11 December 2026

Three published table sets kept byte for byte: Defra land ownership and tenure for England (2002-2026), Defra Farm Business Survey balance sheet tables for England (2015/16-2024/25), and Insolvency Service company insolvency tables by industry (2016 to October 2026). Aggregates only.

## Upstream identity

- Publisher: Department for Environment, Food and Rural Affairs; The Insolvency Service
- Retrieved: **2026-12-11** with `python scripts/acquire_farmland_aggregates.py uk --output <folder>`
- `raw/manifest.json` records the exact URL, size, SHA-256 and retrieval time of every file.

## Files

| File | Bytes | SHA-256 | Content |
| --- | ---: | --- | --- |
| `raw/England_land_ownership_and_land_tenure_dataset_20260924.ods` | 57,081 | `a536dbe6cbf6f429ae97cd603fa71faf36e0d99ab397e413bfa5d8a31f967547` | Owned and rented agricultural land in England, 2002-2026, and tenure structure of holdings. |
| `raw/fbs_balancesheetanalysis_machine_readable_2024_25.zip` | 121,556 | `db2b21f83e40a48d5f59cc3e31f962f3cd319c2c75b7798927bca51e3d41ceb2` | Farm Business Survey, England: grouped liabilities, gearing, net worth and interest tables, 2015/16-2024/25. Estimates with confidence intervals, no farm records. |
| `raw/Data_Tables_in_Excel__xlsx__Format_-_Company_Insolvency_Statistics_October_2026.xlsx` | 396,142 | `eca4a309d023fc714d616188838f498807f967a0cd101cdcdeddbcd2542c201a` | Company insolvency counts; Table 1c gives monthly counts by industry for England and Wales, January 2016 to October 2026. |
| `raw/manifest.json` | 1,278 | `9f1e018185f56bfd7e68c9138c9c0a1f6043da090c76bff60242892ab7438d19` | Retrieval record: URL, size, SHA-256 and time for every file. |

## Known limits

- The tenure and balance sheet tables cover England, not the whole UK.
- A register clean-up in 2009 and a commercial-holdings threshold from 2010 break the tenure series.
- Owned and rented areas do not add up to the total farmed area (Defra note 1).
- Insolvency tables cover companies. Most farms are sole traders or partnerships, so they are largely missing.
- The record-level insolvency file published on the same page is deliberately not stored.

## Licence and attribution

Open Government Licence v3.0: <https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/>.

> Contains public sector information licensed under the Open Government Licence v3.0.
