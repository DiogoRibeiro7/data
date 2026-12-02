# SEC EDGAR 8-K buyback announcements and Form 4 insider sales (S&P 500, 2010-2026)

Filings used to test whether insiders sell more after a company announces a buyback.

## What the source provides

- The EDGAR submissions index for each company (filing dates, form types, item codes).
- 8-K full-submission text, including press-release exhibits, searched for a new or enlarged buyback authorization.
- Form 4 XML, from which open-market sales (transaction code S) outside Rule 10b5-1 plans are taken.

## Consumer

`medium-blog/stock-buybacks-insider-sales` fetches everything directly from sec.gov in a GitHub Actions workflow and rebuilds the event table on each run. Results are published to the throwaway branch `ci-results`, not committed.

## Why the bytes are not mirrored

Filings are public, immutable and addressed by accession number, so the record pins the code that reads them and the run, not copies of the files.

## Known data characteristics

- The ticker list is today's S&P 500, so firms that left the index are missing.
- Announcements are detected by wording; firms that announce only in the annual report or on their website (Microsoft, Coca-Cola, Procter and Gamble) show none.
- 8-K dates are filing dates, which can lag the board decision by a few days.

## Open items

See the `resolution` block: freeze historical membership and, if replay is needed, publish one pinned events table.
