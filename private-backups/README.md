# Private backups of restricted sources

Each file here asks the workflow [`r2-restricted-backup.yml`](../.github/workflows/r2-restricted-backup.yml)
to keep a private copy of one source whose licence does not allow storing its bytes in this public
repository. The files listed in the consumer contract are downloaded, checked against their pinned
SHA-256 and stored only in the private R2 bucket, under `restricted/sha256/<hash>`, with a manifest at
`restricted/manifests/<external record>.json`. Nothing is committed here and nothing is published. Uploads stop at an 8 GB cap on the
bucket, so it stays inside Cloudflare's free tier, and a file past the cap is reported and not
downloaded.

The copies exist so the owner can still reproduce an article if an upstream file changes or
disappears. To restore one source on your own machine, with the four R2 variables in the environment:

```sh
python scripts/backup_restricted_to_r2.py --restore roses-wolf-regional-gdp-v7 --to restored
```

Current backups:

- `freddie-mac-pmms-fred`: FRED's MORTGAGE30US download (Freddie Mac PMMS), read by Medium-Blog/rent-or-buy-us.
- `roses-wolf-regional-gdp-v7`: the Rosés-Wolf v7 workbook and shapefile, read by Medium-Blog/europe-industrial-regions.
- `miller-2008-suffrage-mortality-finance`: two Stata files of Miller (2008), read by Medium-Blog/suffrage-public-health.
- `low-carbon-london-smart-meters`: the Low Carbon London readings archive (801.7 MB, too large for this repository) and price schedule, read by Medium-Blog/dynamic-pricing-london.
- `lbnl-tracking-the-sun`: the Tracking the Sun public data file of 28 July 2026 (252.3 MB, too large for this repository), read by Medium-Blog/rooftop-solar-diffusion.
- `nosql-labs-*` (15 records): the datasets that left DiogoRibeiro7/nosql-databases-labs in December 2026 because no lab used them (146 files, 373.7 MB), read from data-platform-lab's `configs/nosql-teaching-datasets-sources.json` with one `paths` prefix per course folder. Fourteen have no recorded licence, and `nosql-labs-medical-database` is MIT but has no consumer yet.
- `ec-ameco-vintages-2011-2021`: the 17 AMECO vintages from spring 2011 to autumn 2021 (97.8 MB, too large for this repository), read by Medium-Blog/portugal-realtime-output-gap and Medium-Blog/spending-line-multipliers.
- `nyserda-large-scale-renewables`: NYSERDA's export of the large-scale renewable contracts (data through 30 September 2026), read by Medium-Blog/wind-auctions-winners-curse, until the OPEN-NY Terms of Use are checked.

Format of a request:

```json
{
  "external_record": "<id in external/>",
  "contract_url": "https://raw.githubusercontent.com/<owner>/<repo>/<commit>/data_sources/<name>.json",
  "reason": "<why the bytes cannot be stored in the public registry>",
  "paths": ["<optional: only the contract files under these prefixes>"]
}
```
