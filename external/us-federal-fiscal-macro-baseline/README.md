# US federal fiscal and macroeconomic baseline

Consumer: [US tax policy counterfactuals](https://github.com/DiogoRibeiro7/medium-research-lab/tree/main/studies/economics/us-tax-policy-counterfactuals), gate 02 of 08, planned PR 2 of 10 across the project. This is the first historical input acquisition, not an analysis or a tax-shock dataset.

## Existing inputs reviewed

- The [canonical catalog](https://github.com/DiogoRibeiro7/data/blob/60d1175c764a2ca67cd2a216def74b2b0f23f2b7/datasets/catalog.json) has Maddison GDP/population, WDI annual GDP/productivity, AMECO and selected OECD and BLS statistics. These do not replace a coherent federal fiscal-year debt/budget and quarterly NIPA panel. Do not re-acquire these existing sources.
- The [general FRED reference](../fred-economic-data/metadata.yaml) has series-dependent rights, not a pinned panel. This separate, narrowly scoped source record does not change that policy.
- [Existing research data access](https://github.com/DiogoRibeiro7/medium-research-lab/blob/main/docs/architecture/data-access.md) uses exact catalog and Parquet identities. No new downloader or provider client is added to the research repository. The archive access and curation stage must verify actual table identities and cache availability.

## Requested files and sources

The immutable acquisition contract lists the exact download endpoints and fixed observation-date cutoffs. The request uses the existing acquisition workflow's first-snapshot mode (no historical hashes exist yet; allow_revised permits initial capture, not silent replacement of an accepted snapshot). A successful workflow records the SHA-256 of every retrieved file. No hashes, retrieval success or observed coverage are asserted in advance.

1. [OMB FY2027 historical tables](https://www.whitehouse.gov/omb/information-resources/budget/historical-tables/), published April 2026: original ZIP, including Tables 1.1/1.2 (receipts, outlays, balance), 2.1 (receipts by source), 3.1/3.2 and 8.1 (net interest and expenditure categories), 7.1 (debt at year end) and 10.1 (GDP/deflators). Use only actual historical observations through FY2025; keep FY2026 and later estimates out of the observed baseline. Preserve notes and budget concepts. The ZIP is about 1 MB.
2. [Treasury Debt to the Penny](https://fiscaldata.treasury.gov/datasets/debt-to-the-penny/about), 30 September 2026: debt held by the public in dollars, not gross debt. Compare overlapping definitions against OMB and CBO before joining.
3. [Treasury Monthly Treasury Statement](https://fiscaldata.treasury.gov/datasets/monthly-treasury-statement/), September 2026: actual fiscal-year-to-date and financing data in millions of USD, tables 2, 3, 5 and 6. Do not sum subtotal rows or mistake gross Treasury interest for net budget interest; use the [CBO November 9, 2026 fiscal-year summary](https://www.cbo.gov/publication/61986) as a cross-check. If FY2026 net interest or debt definitions cannot be reconciled, use FY2025 as the complete baseline and report FY2026 separately rather than splice inconsistent observations.

### FRED series (native frequency; no transforms during acquisition)

| Series | Original publisher and intended concept | Requested start | Requested cutoff |
| --- | --- | --- | --- |
| [FYGFDPUB](https://fred.stlouisfed.org/series/FYGFDPUB) | CEA; fiscal-year debt held by the public; billions USD | 1939-01-01 | 2025-09-30 |
| [FYFR](https://fred.stlouisfed.org/series/FYFR) | OMB; fiscal-year receipts; millions USD | 1947-01-01 | 2026-09-30 |
| [FYONET](https://fred.stlouisfed.org/series/FYONET) | OMB; fiscal-year net outlays; millions USD | 1947-01-01 | 2026-09-30 |
| [GDP](https://fred.stlouisfed.org/series/GDP) | BEA; nominal GDP; billions USD, SAAR | 1947-01-01 | 2026-09-30 |
| [GDPC1](https://fred.stlouisfed.org/series/GDPC1) | BEA; real GDP; billions of chained 2017 USD, SAAR (verify vintage) | 1947-01-01 | 2026-09-30 |
| [GPDIC1](https://fred.stlouisfed.org/series/GPDIC1) | BEA; real gross private domestic investment; chained dollars, SAAR | 1947-01-01 | 2026-09-30 |
| [PCECC96](https://fred.stlouisfed.org/series/PCECC96) | BEA; real personal consumption expenditure; chained dollars, SAAR | 1947-01-01 | 2026-09-30 |
| [GDPDEF](https://fred.stlouisfed.org/series/GDPDEF) | BEA; GDP implicit price deflator; index, seasonally adjusted | 1947-01-01 | 2026-09-30 |
| [W006RC1Q027SBEA](https://fred.stlouisfed.org/series/W006RC1Q027SBEA) | BEA; federal current tax receipts; billions USD, SAAR | 1947-01-01 | 2026-09-30 |
| [A074RC1Q027SBEA](https://fred.stlouisfed.org/series/A074RC1Q027SBEA) | BEA; federal personal current taxes; billions USD, SAAR | 1947-01-01 | 2026-09-30 |
| [B075RC1Q027SBEA](https://fred.stlouisfed.org/series/B075RC1Q027SBEA) | BEA; federal corporate income taxes; billions USD, SAAR | 1947-01-01 | 2026-09-30 |
| [PAYEMS](https://fred.stlouisfed.org/series/PAYEMS) | BLS; nonfarm payroll employment; thousands, monthly SA | 1947-01-01 | 2026-09-30 |
| [FEDFUNDS](https://fred.stlouisfed.org/series/FEDFUNDS) | Federal Reserve Board; monthly effective federal funds rate; percent | 1947-01-01 | 2026-09-30 |

These are government statistical observations, not the FRED website or third-party datasets. See [FRED legal notices](https://fred.stlouisfed.org/legal/) and series-specific citation labels. Original-agency citations and FRED attribution are required. The BEA series are calendar-quarter, seasonally adjusted annual rates unless noted; GDPDEF is an index, not a flow. Preserve native monthly frequency for payrolls and policy rate. The requested range is not a claim about actual available history (FEDFUNDS begins later than 1947; missing observations are not zero). The current-vintage historical observations are not real-time vintages or contemporaneous policy information sets.

## Acceptance checks for the next gate

- Check ZIP integrity and actual workbook names, distinguish actual and estimate columns, and retain workbook footnotes. Check API response schema, exact record dates and complete pagination; reject an error page or truncated payload even if it has a hash. Check each CSV header, dates, native frequency, duplicates, explicit missing cells, units, series identity and actual start/end dates.
- Preserve original bytes and source identity, record retrieval date and exact vintage. A timestamped snapshot is not the same as a vintage with a historical information set.
- Align FY1980 opening debt and FY1981–2025 actuals. Construct FY nominal GDP from the four preceding calendar-quarter annualized flows (divide each by four); compare against OMB Table 10.1. FY2026 is eligible only after actuals reconciliation. Derive primary spending from total outlays less genuine net interest; report stock-flow adjustment instead of forcing debt change to equal the deficit. Do not add chained-dollar components as if exactly additive.
- Select quarterly common estimation sample with no interpolated policy-rate or tax observations; assess quarterly averages of monthly variables only for complete quarters. NIPA tax receipts differ from cash-budget receipts and exclude social insurance contributions; retain both systems separately.
- Legislative revenue scores, narrative tax shocks and replication packages are separate gate 03 work. Do not infer structural tax shocks from observed receipts.
- Validate storage and publish through the existing platform only, then pin exact curated table identities in the research study. No new workflow or dependency environment.

The first capture is not canonical evidence of model readiness. Actual file integrity, coverage, official concepts, archive placement and study-side pins must be checked before passing gate 02.
