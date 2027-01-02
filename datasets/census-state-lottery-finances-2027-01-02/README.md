# State-administered lottery accounts

Source: US Census Bureau, [Annual Survey of State Government Finances,
GS00STATEFIN02](https://data.census.gov/table/GOVSSTATEFINTIMESERIES.GS00STATEFIN02).

The pinned original ZIP and its source licence are unchanged. The derived
CSV is a complete panel of 663 rows (50 states and the published US
aggregate, 13 fiscal years from 2012 to 2024). It has nine columns:
year, two-digit FIPS (00 is US), geographic label, published Z51 sales,
Z52 prizes, Z53 administration, Z54 proceeds, sales minus prizes, and
the accounting residual (sales minus prizes minus administration minus
published proceeds). Every amount is nominal USD **thousands**. The national
rows match the sum of the 50 states exactly for each published code and year.
Do not sum national and state rows together.

Zero sales values are preserved as reported (do not infer adoption dates
without additional information). There is no District of Columbia row.
No amount flags occur in this exact vintage. The source has nonzero
accounting residuals in several years, notably FY2019 and FY2021; retain
rather than silently rebalance. FY2024 sales less prizes are 34,510,467
thousand dollars; published proceeds are 29,657,386 thousand dollars.
Neither amount measures tax incidence across income groups. Sales less
prizes is an accounting proxy for gross retention, not individual losses,
net government income, or an estimate of intentional targeting.

Reproduce from repository root:

```bash
python scripts/derive_state_lottery_finances.py \
  datasets/census-state-lottery-finances-2027-01-02/raw/GS00STATEFIN02.zip \
  datasets/census-state-lottery-finances-2027-01-02/derived/state_year_accounts.csv
python -m unittest discover -s tests -p test_derive_state_lottery_finances.py -v
```

The original live-host history and source capture are in [external/census-state-lottery-finances](../../external/census-state-lottery-finances/). The original archive URL, size, exact SHA-256, and consumer contract remain in `metadata.yaml`.
