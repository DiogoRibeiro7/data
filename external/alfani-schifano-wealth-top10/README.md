# Historical top 10% wealth shares, 1820–2010

External source record and review history. See the latest review and acquisition decision below for the current state.

## Source and version

- Authors: Guido Alfani and Sonia Schifano.
- [Clio Infra indicator](https://clio-infra.eu/Indicators/WealthTop10percentshare.html):
  metadata production date 10 March 2020, geographic scope 39 countries,
  240 observations reported by the indicator page. These are metadata
  counts, not counts verified from a downloaded workbook.
- [DataverseNL DOI](https://doi.org/10.34894/AYMP5W):
  [harvested record in B2FIND](https://b2find.eudat.eu/dataset/7f5fdd38-e419-5f3f-b4e0-617ecc809d5f)
  identifies version 1.2 and two files, an Excel spreadsheet (60,535 bytes)
  and Word documentation (32,768 bytes). File names, identifiers and
  checksums have not been independently obtained.
- Legacy IISH handle linked from the indicator:
  [10622/BI8EQU](https://hdl.handle.net/10622/BI8EQU).
  Treat the DOI, legacy handle and
  [author's replication download](https://guidoalfani.eu/data/)
  as distinct candidate endpoints until file identity is established.

## Citation and measurement

Alfani, G., and Schifano, S. (2021). Wealth inequality in the long run.
In *How Was Life? Volume II: New Perspectives on Well-being and Global
Inequality since 1820*, OECD Publishing, chapter 5.
[Chapter and original references](https://www.oecd.org/en/publications/how-was-life-volume-ii_3d96efc5-en/full-report/component-10.html).
[Volume DOI](https://doi.org/10.1787/3d96efc5-en).

The intended measure is the proportion of aggregate wealth held by
the wealthiest decile, not a share of income, a wealth Gini, or a
measure of median household wealth. The historical compilation is
sparse and combines different source types and reconstructed estimates.
Retain the original units, country definitions, years, population
concepts, primary references and quality annotations. Consult Tables
5.1 and 5.6 and the chapter's discussion of methods. The Clio Infra
overview also warns that some indicators draw on third-party material.

A possible downstream use is comparison of Britain, France, the
United States and Sweden around 1870–1910 with harmonised historical
GDP per capita. Check actual observed coverage before selecting the
sample. Distinguish original estimates, interpolated values, tentative
estimates and absent observations; never silently fill missing years.
Changes in England/UK coverage and estate-based versus national
wealth measures require explicit treatment. No actual consumer is
registered until its verified dependency exists.

## Reuse and preservation decision

Reviewed 8 December 2026. B2FIND reports CC0 1.0 and open access for
DataverseNL version 1.2. This is dataset-specific harvested metadata
rather than the licence of a related dataset. The primary DOI landing
page and versioned API could not be retrieved from the review
environment. The deposit's exact file terms and any inherited
third-party restrictions therefore remain to be verified.

CC0, if confirmed for the relevant files and rights, is compatible
with commercial reuse. The licence of a dataset does not by itself
authorise copying the OECD chapter's text, figures or third-party
material. Cite the authors and underlying sources regardless of the
eventual licence decision. Until verified, keep redistribution
unresolved; this record is not an acquisition or promotion approval.

Next: check the shared analytical catalogue and retained local cache,
inspect the exact primary deposit and terms, and obtain an approved
source inventory and byte-level checksums if a compatible snapshot
does not already exist. Follow the registry's canonical proposal and
licensing workflow before adding raw files. Do not refresh an existing
snapshot or create an independent downloader in a downstream project.

## Uploaded workbook verification

On 8 December 2026 the owner supplied `Wealth_Top10_percent_share.xlsx`.
The original file is 60,535 bytes with SHA-256
`95d5552aab4e3d3c2c54aa0acff4dd04f5eff23c7d05f1509aab20ed9d2bae8b`.
All ZIP members passed CRC checks. The size matches the harvested
DataverseNL record, and the workbook's title and numeric coverage match
the Clio Infra indicator: 240 populated estimates for 39 country names
and 39 numeric country codes, 1820–2010; no repeated country-name/year
keys among those values. Values range from 32.8 to 92.6571, in percent.
The webmapper layout contains many empty historical-entity rows and
year headings from 1500 through 2050; these are not extra observations.
Do not treat blanks as zeros, infer source quality from cell presence,
or use webmapper codes as ISO codes. All four initial comparison
countries (United Kingdom, France, United States, Sweden) have values
in 1870 and 1910. The entries include historical reconstructions.

This pins the supplied file, not the publisher's file ID or independent
publisher checksum. The primary deposit and documentation are still
needed to confirm file-specific licence and source limitations. The
reported CC0 1.0 in the harvested record is promising but the
redistribution decision remains unresolved. No wealth workbook bytes
are committed or acquired by this change.

## Primary-source evidence capture

The read-only [capture workflow](../../.github/workflows/capture-wealth-dataverse.yml)
requests DataverseNL DOI 10.34894/AYMP5W, released version 1.2, with its
file inventory. It records the actual licence and terms; when the CC0
URI, harvested inventory and unrestricted access agree, it checks the
files against the publisher's checksums and compares the workbook SHA-256
with the owner-supplied snapshot. Only the public metadata and checksum
receipt are retained as workflow artifacts, not either source file.
Inspect the receipt and source documentation before approving canonical
redistribution or commercial reuse. A completed capture is not approval.

## Primary-source verification, 9 December 2026

[Capture run 48285871288](https://github.com/DiogoRibeiro7/data/actions/runs/48285871288)
succeeded. The [exact released version](capture-2026-12-09/version.json)
and [checksum receipt](capture-2026-12-09/receipt.json) are preserved from
the workflow artifact, with no modification.

The earlier blocker concerning the primary deposit is resolved:
DataverseNL DOI 10.34894/AYMP5W, version 1.2 (released 8 January 2026),
explicitly declares CC0 1.0. Both files are unrestricted; the API
contains no custom terms of use or access. The file inventory matches
the harvested record.

| File ID | Name | Bytes | Publisher SHA-1 | Verified SHA-256 |
| --- | --- | ---: | --- | --- |
| 576120 | Wealth_Top10_percent_share.doc | 32,768 | `8b437b330f92e0b79ba315d3245ae126711af4c0` | `cebde2c5b2e802d7ae973bb2a25f3b45eb5c512a5e30636e8f84af2b6a96d405` |
| 576121 | Wealth_Top10_percent_share.xlsx | 60,535 | `d23314afc26860af2125aba08dc991653b8aea1b` | `95d5552aab4e3d3c2c54aa0acff4dd04f5eff23c7d05f1509aab20ed9d2bae8b` |

The downloaded workbook exactly matches the owner's previously inspected
workbook. No change of vintage or substitution is allowed.

**Deposit-level rights decision:** the explicit dataset-specific grant
permits storing the two unchanged deposit files. Prepare the acquisition
on a review branch, using the [pinned file contract](../../acquisitions/contracts/alfani-schifano-wealth-top10.json).
The original source notes in the Word file have not yet been inspected;
review them before merging the candidate and before analytical curation
or publication. This decision does not extend to independently sourced
third-party data or the OECD chapter's copyright material. Preserve
attribution and measurement limitations.

The earlier paragraphs in this README describe the state before this capture;
the version-specific primary evidence supersedes their licence and file
identity uncertainty.

## Source documentation review completed

The merged source snapshot includes the exact `Wealth_Top10_percent_share.doc`.
Its 18-field Clio Infra metadata form (production date 10 March 2020)
was inspected. It identifies country-level top-decile wealth percentages
in 1820–2010 and refers to the OECD chapter for source, methods and
quality (Table 5.1). No additional reuse condition is stated in this
document. The earlier pending source-document check is therefore
complete for deposit storage and normalization. Measurement comparability
still needs the chapter and the underlying sources during research.
See the [canonical dataset](../../datasets/alfani-schifano-wealth-top10/README.md) for the normalized
observations and reproducible transformation.
