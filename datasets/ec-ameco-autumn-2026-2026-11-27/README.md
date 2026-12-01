# European Commission AMECO database, autumn 2026 release (re-issue of 27 November 2026)

Source: [AMECO](https://economy-finance.ec.europa.eu/economic-research-and-databases/economic-databases/ameco-database_en), the annual macro-economic database of the European Commission's Directorate-General for Economic and Financial Affairs, bulk file `ameco0.zip`, retrieved 1 December 2026. Reused under the [Commission reuse policy](https://commission.europa.eu/legal-notice_en) (Decision 2011/833/EU), with attribution.

## Why the bytes are stored here

The Commission serves AMECO from one URL and replaces the file at every forecast. In the autumn 2026 release it did so three times in two weeks (members dated 16, 24 and 27 November), and the earlier files can no longer be downloaded. Consumers that pinned a hash of the live URL stopped at every re-issue, and results built on a replaced file could no longer be rerun on it. This dataset keeps the exact bytes of one issue so that consumers read an immutable copy. The live-URL history stays in [`external/ec-ameco-autumn-2026`](../../external/ec-ameco-autumn-2026/).

The identity of the snapshot is its SHA-256. This repository is the first place the bytes live; an object-storage mirror can be added later without changing the hash or any consumer contract.

## File

`raw/ameco0.zip`: 7,358,991 bytes, SHA-256 `c7dabc8029bdc69fa56ca67963a83895bbcda0969849eb22b4ef6ec499341dbd`. Eighteen members, `AMECO1.TXT` to `AMECO18.TXT`: latin-1, semicolon-separated, one row per series code and country, years 1960 to 2028 as columns, `NA` for missing values. Only `AMECO16.TXT` (general government revenue) is dated 27 November 2026; the other 17 members are dated 24 November 2026. The years 2026 to 2028 are Commission forecasts.

## New releases

`.github/workflows/ameco-release-watch.yml` compares the live file with this snapshot every week and opens an issue when they differ. A new release becomes a new dataset folder (`ec-ameco-<season>-<year>-<date>`), and each consumer moves to it by a reviewed change, after rerunning its analysis.

## Consumers

Five folders of `DiogoRibeiro7/Medium-Blog`: `portugal-fiscal-reaction`, `portugal-fiscal-rules`, `portugal-realtime-output-gap`, `social-contract-break-dates` and `europe-pay-ratchet`, through the contracts `data_sources/ec-ameco-autumn-2026.json` and `data_sources/ec-ameco-autumn-2026-2026-11-27.json`. See `consumers/medium-blog/`.
