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
