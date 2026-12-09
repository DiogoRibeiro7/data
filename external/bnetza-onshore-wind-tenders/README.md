# Bundesnetzagentur onshore wind tenders

The Bundesnetzagentur runs the tenders for onshore wind support under the Renewable Energy Sources Act (EEG) and publishes, after every round, a statistics workbook (`Statistik_Onshore.xlsx`) and a page of completed tenders. The workbook has one row per bidding date since May 2017 in the sheet `Übersicht` (tendered volume, ceiling, bid and award volumes and counts, the lowest, highest and volume-weighted mean bid values of all bids and of the awarded bids, excluded bids, and the commissioning deadlines) and the split by bidder type in `Übersicht_Bietertyp`. The page adds the realisation rate of the rounds of 2017 to 2021 and the results of the latest round before they reach the workbook.

The Bundesnetzagentur's [legal notice](https://www.bundesnetzagentur.de/DE/Service/Impressum/start.html) licenses its .xls, .xlsx and .csv data under the [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0) and the contents of its website under the Creative Commons licence Namensnennung-Keine Bearbeitung 4.0 ([CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/)), unless otherwise indicated. Attribution: Bundesnetzagentur.

## Consumer contract

`Medium-Blog/wind-auctions-winners-curse` downloads both files and checks them against the size and SHA-256 in `metadata.yaml` (and in the consumer's `data_sources/wind-auctions-winners-curse.json`). `source_updated` of the workbook is its printed status date (Stand: 14.09.2026).

## Snapshot

The Bundesnetzagentur is the authoritative source, and both files are replaced in place after every round. The workbook pinned on 6 December 2026 (status date 14 September 2026) was replaced under the same URL by 8 December 2026 (the new file has 1,153,447 bytes and SHA-256 48433ecf47d357c6b51b4a72214162996a9803528320ec4bf7e80a00dde75651). The pinned bytes of both files are stored, unmodified, in [`datasets/bnetza-onshore-wind-tenders-2026-12-06`](../../datasets/bnetza-onshore-wind-tenders-2026-12-06/).
