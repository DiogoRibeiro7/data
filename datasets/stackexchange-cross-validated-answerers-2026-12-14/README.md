# Cross Validated answerers, 2010 to 2024 (aggregate counts)

Daily risk sets of Cross Validated (stats.stackexchange.com) answerers, for survival analysis of when
users stop answering and of acceptance as a time-varying covariate. Source: the Stack Exchange data
dump, community re-upload of the 2025-12-31 release on the Internet Archive
(<https://archive.org/details/stackexchange_20251231>). The content is CC BY-SA. Attribute Cross
Validated and its contributors. These derived counts are shared under CC BY-SA 4.0.

The site archive (632 MB) is pinned in
[`external/stackexchange-data-dump/capture-2026-12-14`](../../external/stackexchange-data-dump/capture-2026-12-14/stats.stackexchange.com.json)
and is not stored here. [`scripts/aggregate_stackexchange_answerers.py`](../../scripts/aggregate_stackexchange_answerers.py)
builds the files, and [`build-stackexchange-answerers.yml`](../../.github/workflows/build-stackexchange-answerers.yml)
rebuilds them from the pinned archive and fails unless every byte matches.

No row per user is stored. User-level records are personal data, and the counts below are the
sufficient statistics of Cox models with one binary covariate.

## Definitions

- Answerer: a user with at least one answer and a user account. 2,820 answers without an owner are left out.
- Time zero: the day of the first answer (day 1). Followed until 2024-12-31, one year before the dump ends.
- Stopped answering: the day of the last answer, when it is on or before 2024-12-31. The dump then shows at least a year without an answer after it. Otherwise censored on 2024-12-31.
- Accepted: an answer accepted by the asker (vote type 1) when the asker is another user. 3,485 self-accepted answers do not count.

## Contents

- 28,536 answerers with a first answer from 2009 to 2024 (a few migrated posts carry 2009 dates). 28,110 stopped by 2024-12-31. 18,440 posted a single answer.
- 7,543 had an answer accepted by 2024-12-31: 4,276 before their last answer and 3,267 on or after it.
- In the naive ever-accepted classification, 971,477 of the accepted answerers' days came before their first acceptance.

## Files

- `derived/risk_sets_time_varying.csv`: cohort, day, accepted (time-varying), at_risk, stopped
- `derived/risk_sets_ever_accepted.csv`: cohort, day, ever_accepted, at_risk, stopped
- `derived/risk_sets_landmark.csv`: landmark (7, 30, 90, 365), days_after, accepted_by_landmark, at_risk, stopped
- `derived/cohorts.csv`: one row per year of first answer
- `derived/monthly_activity.csv`: questions, answers, acceptances and new answerers per month
- `derived/answerers_profile.json`: parameters, totals and row counts
