# REPDEM Basic and Election datasets — 2026.10

## Identity and provenance

- Publisher: Representative Democracy Data Archive (REPDEM), part of
  DEMSCORE, funded by the Swedish Research Council (grant 2021-00162).
- [Dataset page and citation instructions](https://repdem.org/index.php/current-dataset/).
- [Release announcement, 16 October 2026](https://repdem.org/index.php/2026/10/16/new-data-release-october-2026/).
- [DEMSCORE static datasets](https://www.demscore.se/data/static-datasets/repdem-static-datasets/)
  provide an alternative distribution route; DEMSCORE version 8.0 is a
  separate version identifier, not interchangeable with REPDEM 2026.10.

The Basic and Election releases describe 33 parliamentary democracies
from 1945 or democratic transition through 30 September 2026. The October
release introduced party/alliance-level national lower-house results
covering only parties or alliances that obtained seats. A missing result
therefore does not imply zero votes; vote-share changes need independently
verified records or explicit missingness. Keep alliance totals distinct
from constituent-party votes.

Cite Hellström, Johan, Jonas Lindahl, and Elsa Karlsson Gustafsson (2026),
*The Representative Democracy Data Archive (REPDEM) – Basic dataset,
Version 2026.10*, and the corresponding *Election dataset, Version 2026.10*
when using those files; follow the provider's funding attribution.

## Acquisition and review

See [proposal #335](https://github.com/DiogoRibeiro7/data/issues/335).
No dataset or documentation bytes have been acquired or mirrored.
A public download and citation instructions do not establish redistribution
permission. Keep this external record until exact release-specific rights
are verified.

1. Check publisher and file-specific terms for the Basic government,
   party, election and alliance datasets, codebooks, coding principles
   and change log. Request explicit clarification if the terms do not
   address redistribution; do not infer a licence from DEMSCORE's
   distribution of data or from the website's copyright notice.
2. On the provider dataset page select the October 2026 release and
   one original-format tabular representation per required table,
   preferably CSV if published. Record exact filenames, download URLs,
   version, upstream dates and file sizes. If the page has advanced,
   obtain an explicit archived release; do not use a floating latest.
3. Where permitted, retrieve into a local staging directory outside Git.
   Record UTC retrieval time, source URL, content type, size and SHA-256
   for every original byte stream; validate file type and completeness.
   Review the codebook before assigning column names or deriving keys.
4. Validate election/cabinet/party relationships, stable IDs, start/end
   dates, country coverage, cabinet parties and PM-party identity.
   Record exclusions, caretaker conventions and left-censored histories.
   Do not assume that all party election records are present.
5. If rights explicitly permit canonical storage, review a separate
   immutable snapshot PR. Otherwise use only the permitted local
   research access route, document exact checksums and cite the source;
   do not publish or archive restricted bytes.

Planned research use:
[the electoral-fatigue companion](https://github.com/DiogoRibeiro7/Medium-Blog/tree/main/electoral-fatigue-analysis).
The initial analysis cutoff is 31 December 2025, retaining older history
for continuous-incumbency coding. No active consumer is registered yet.

## Release discrepancy discovered during acquisition review (2026-12-02)

The [October download page](https://repdem.org/index.php/current-dataset/)
reports 33 democracies through 30 September 2026. Its linked
[election codebook, p. 1](https://repdem.org/index.php/download/128/election-dataset/5566/repdem-election-dataset-codebook-oct-2026.pdf)
is internally dated 21 September 2026 and describes 34 countries through
1 July 2026 with version 2026.09. The party codebook identifies 2026.10.
Do not silently reconcile the discrepant release descriptions. Determine
actual file coverage, verify release/schema correspondence and record
a reviewed exception or publisher clarification before analytical use.
The codebook also lists ParlGov among its underlying sources; comparisons
with ParlGov are cross-source consistency checks, not independent
validation.

The [candidate election plan](election-candidate-plan.json) records the
four exact publisher links exposed on the October download page: election
CSV, alliance CSV and both codebooks. It deliberately has
`local_research_access_reviewed: false`. These URLs are observed links,
not confirmed downloadable byte streams or checksums. The candidate
captures only the electoral component; the full profile additionally
requires the government and party tables, Basic codebook, coding notes
and change log. Confirm those exact file URLs and release identities
before constructing a full plan.

After confirming local research rights and documenting the version
discrepancy, copy the candidate JSON outside the checkout, update the
review note and explicitly set the local research access review gate to
true. This gate is an operator attestation, not a licence determination
by software. Do not use any output for modelling until the complete
release and its coverage have been reviewed.

```bash
python scripts/acquire_electoral_sources.py stage \
  --plan "$HOME/electoral-staging/repdem-reviewed-plan.json" \
  --output "$HOME/electoral-staging/repdem-election"
```

If necessary, acquire the same files through the publisher's documented
download interface and provide their local directory with
`--source-dir`. This is useful if direct downloads are unavailable to
command-line clients. The receipt explicitly distinguishes operator-
supplied local files from HTTPS retrieval and reports whether an
upstream checksum was available. It cannot certify publisher identity
for unpinned local inputs. Store the resulting receipt digest separately
and use the script's offline `verify` command as described in the
[ParlGov acquisition instructions](../parlgov-2024/README.md).
No restricted source files are uploaded to GitHub or R2 by this tool.
