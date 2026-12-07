# Renewable Energy Planning Database (REPD), DESNZ

The Department for Energy Security and Net Zero tracks UK renewable electricity and storage projects through the
planning system, from application to operation and decommissioning. Barbour ABI manages the data. The database is
published every quarter, and each file replaces the earlier ones.

- Source: [GOV.UK, Renewable Energy Planning Database: quarterly extract](https://www.gov.uk/government/publications/renewable-energy-planning-database-quarterly-extract).
- File used: `REPD_Publication_Q3_2026.csv`, October 2026 (published 13 November 2026), 14,968 projects.

## Rights

Open Government Licence v3.0. Contains public sector information licensed under the Open Government Licence v3.0.

## Data notes

- The dates are those of planning and construction stages: application submitted, application withdrawn, permission
  refused, appeal lodged, withdrawn, refused or granted, Secretary of State decisions, permission granted, under
  construction and operational.
- `Planning Permission Expired` is the scheduled expiry of the permission, filled for most granted projects, not the
  date of an event. Abandoned projects carry no date.
- The size threshold was 1 MW until the end of 2020 and has been 150 kW since, so comparisons across years should use
  projects of 1 MW or more.
- The file is Latin-1 encoded.

## Consumer contracts

- `Medium-Blog/queue-competing-risks`: competing-risks models from planning application to operation.
