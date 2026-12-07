# Queued Up: US generator interconnection queues, project level (LBNL and GridTracker)

Lawrence Berkeley National Laboratory and GridTracker (interconnection.fyi) compile the interconnection queues of the
seven US ISO/RTOs and 50 non-ISO utilities into one cleaned, project-level table, every year. The 2026 edition covers
requests entered from 1995 to the end of 2025.

- Source: [emp.lbl.gov/queues](https://emp.lbl.gov/queues), data file `lbnl_ix_queue_data_file_thru2025.xlsx` (May 2026).
- Report: Rand, J., Cheyette, A., Talley, C., Zhang, S., Gorman, W., Wiser, R., Seel, J., Jeong, S. and Kahrl, F. (2026).
  *Queued Up: 2026 Edition, Characteristics of Power Plants Seeking Transmission Interconnection As of the End of 2025.*
  Lawrence Berkeley National Laboratory.
- Sheet `03. Complete Queue Data`: 38,201 requests. Sheet `04. Data Codebook`: the fields.

## Rights

CC BY 4.0. Attribute to Lawrence Berkeley National Laboratory and GridTracker.

## Data notes

Request dates are nearly complete. Operational and withdrawal dates are complete for CAISO, MISO and PJM, and partly
missing elsewhere: no operational dates for ISO-NE, about half of the withdrawal dates for ERCOT and NYISO, and most
dates for the non-ISO West. Consumers that need event times should restrict to regions where they are recorded or
model the gaps explicitly.

## Consumer contracts

- `Medium-Blog/queue-competing-risks`: competing-risks models of time to operation and time to withdrawal.
