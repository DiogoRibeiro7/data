# SEC EDGAR 8-K buyback announcements and Form 4 insider sales (S&P 500, 2010-2026)

Filings used to test whether insiders sell more after a company announces a buyback.

## What the source provides

- The EDGAR submissions index for each company (filing dates, form types, item codes).
- 8-K full-submission text, including press-release exhibits, searched for a new or enlarged buyback authorization.
- Form 4 XML, from which open-market sales (transaction code S) outside Rule 10b5-1 plans are taken.

## Consumer

`medium-blog/stock-buybacks-insider-sales` fetches everything directly from sec.gov in a GitHub Actions workflow and rebuilds the event table on each run. Results are published to the throwaway branch `ci-results`, not committed.

## Why the bytes are not mirrored

Filings are public, immutable and addressed by accession number. The record pins the consumer's code that fetches and parses them (commit and SHA-256 per file) and names the workflow run behind the published results. It does not pin the run outputs: they sit on the throwaway `ci-results` branch and are not retained, so a replay means fetching the filings again (see the `resolution` block).

## Personal data

Form 4 filings name the reporting insiders. They are public under Section 16 of the Securities Exchange Act of 1934, which requires officers, directors and holders of more than 10 percent of a class of equity to report their transactions, and the SEC publishes them on EDGAR and in its Insider Transactions Data Sets. The consumer keeps the reporting owner's CIK, role flags and officer title, never names, and this registry stores no filing bytes.

## Known data characteristics

- The ticker list is today's S&P 500, so firms that left the index are missing.
- Announcements are detected by wording, and firms that announce only in the annual report or on their website (Microsoft, Coca-Cola, Procter and Gamble) show none.
- 8-K dates are filing dates, which can lag the board decision by a few days.

## Open items

See the `resolution` block: freeze historical membership and, if replay is needed, publish one pinned events table.
