# US interstate migration: reviewed snapshot registration

All four acquisition workflows passed. Their downloaded archives were independently
inspected on 2026-12-10 and every one of the 47 source SHA-256 checks matched its
manifest. Registration re-verifies all four immutable manifest identities and
all listed files, then selects the reviewed public-domain or CC BY sources.

| Dataset ID | Source files |
| --- | ---: |
| census-state-population-vintage-2025 | 1 |
| census-state-population-vintage-2020 | 1 |
| irs-soi-state-migration-2015-2024 | 27 |
| bea-state-regional-price-parities-2026-12-09 | 1 |
| fhfa-state-all-transactions-hpi-2026-12-09 | 1 |
| census-state-tax-collections-2025 | 1 |
| taxmath-income-tax-v9 | 4 |

The IRS count includes 18 bilateral inflow/outflow files and nine gross migration
files. The seven per-dataset registration receipts record original acquisition
manifest hashes, run IDs and file-level provenance. Exact bytes are preserved
by per-dataset Git attributes. No generated registry indexes are committed.

## Exclusions

- The eleven annual BLS CSVs delivered through FRED were verified but are not
  promoted. Although BLS publishes public-domain statistics, the distribution
  service has [additional terms](https://fred.stlouisfed.org/legal/terms/).
  Use direct [BLS public-domain releases](https://www.bls.gov/opub/copyright-information.htm)
  or a separately reviewed retrieval route before adding LAUS data.
- The ITEP historical workbook was identified in the tax acquisition, but
  its original bytes were never retained. Its redistribution terms remain
  unresolved. Do not copy ITEP tables into the public registry or invent
  historical tax rates.
- TaxMath v9 explicitly permits reuse under CC BY 4.0, with attribution.
  It is a secondary source and not an annual statutory-rate panel back to 2014.

## Workflow boundary

The staging workflow retrieves existing artifacts, rather than re-downloading
any upstream source. It validates the registry and commits the seven snapshots
only to the dedicated review branch. It cannot update main and does not
automatically open or merge a pull request. The branch must be reviewed before
canonical promotion. The platform's normal raw-mirror and curation processes
remain separate; no hosted deployment or consumer registration is asserted.

After canonical review, build the descriptive population-component and IRS
migration analysis from these immutable source pins. Add missing labour-market
and historical statutory-rate inputs before estimating tax effects.
