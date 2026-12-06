# Bundesnetzagentur onshore wind tenders

The Bundesnetzagentur runs the tenders for onshore wind support under the Renewable Energy Sources Act (EEG) and publishes, after every round, a statistics workbook (`Statistik_Onshore.xlsx`) and a page of completed tenders. The workbook has one row per bidding date since May 2017 in the sheet `Übersicht` (tendered volume, ceiling, bid and award volumes and counts, the lowest, highest and volume-weighted mean bid values of all bids and of the awarded bids, excluded bids, and the commissioning deadlines) and the split by bidder type in `Übersicht_Bietertyp`. The page adds the realisation rate of the rounds of 2017 to 2021 and the results of the latest round before they reach the workbook.

The Bundesnetzagentur's legal notice licenses its .xls, .xlsx and .csv data under the [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0) unless otherwise indicated. The HTML page is © Bundesnetzagentur and is not covered by that licence.

## Consumer contract

`Medium-Blog/wind-auctions-winners-curse` downloads both files and checks them against the size and SHA-256 in `metadata.yaml` (and in the consumer's `data_sources/wind-auctions-winners-curse.json`). `source_updated` of the workbook is its printed status date (Stand: 14.09.2026).

## Why the bytes are not mirrored

The Bundesnetzagentur is the authoritative source. Both files are replaced in place after every round, so the pins stop matching at the next update. The workbook could be stored as a canonical snapshot under its licence; the HTML page would need the Bundesnetzagentur's consent.
