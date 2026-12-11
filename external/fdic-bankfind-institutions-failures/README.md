# FDIC BankFind Suite: institutions and failures

Every institution the FDIC has insured since 1934, with its structure dates, and the FDIC's list of bank failures and assistance transactions.

- Source: [FDIC BankFind Suite API](https://api.fdic.gov/banks/docs/), endpoints `institutions` (fields `CERT`, `NAME`, `STALP`, `ESTYMD`, `INSDATE`, `INSDROPDATE`, `ENDEFYMD`, `EFFDATE`, `ACTIVE`, `INACTIVE`, `INSFDIC`, `CHANGEC1`, `BKCLASS`, `REGAGNT`, `INSAGNT1`, `NEWCERT`, `ULTCERT`, in pages of 10,000 sorted by certificate) and `failures` (all fields).
- Snapshot: `datasets/fdic-bankfind-institutions-failures-2026-12-11`.

## Rights

US public domain, as recorded for the BankFind Suite API on data.gov. Cite the FDIC, BankFind Suite.

## Data notes

- `ESTYMD` is the date the institution began operations, `INSDATE` the date it obtained federal deposit insurance, and `ENDEFYMD` the date that closes its last structural event, for a closed institution the day it became inactive.
- The institutions file has no failure flag. Failures and assistance transactions come from the `failures` endpoint and join on `CERT`.
- An institution established before 1934, or long before it was insured, is observed only from its insurance date: survival analyses on bank age must treat it as entering late.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 2 of the survival series, left truncation and delayed entry on the age of US banks.
