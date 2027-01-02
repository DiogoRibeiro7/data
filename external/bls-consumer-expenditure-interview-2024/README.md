# Consumer Expenditure Interview Survey, 2024 public-use microdata

[Official BLS PUMD download page](https://www.bls.gov/cex/pumd_data.htm)
lists a 2024 Interview CSV ZIP (approximately 52.4 MB). The
[2023–2024 survey booklet, section 19A](https://www.bls.gov/cex/research_papers/pdf/interview-survey-information-booklet-23-24-english-version.pdf)
includes lotteries or games of chance. The
[BLS expenditure item categories](https://www.bls.gov/cex/ce-gemini-oplc-2022.pdf)
document lists UCC 620926 (lotteries and pari-mutuel losses); confirm
its presence and actual definition in the selected current release.
BLS [copyright policy](https://www.bls.gov/opub/copyright-information.htm)
states that its materials are public domain with specified exceptions
not applicable to these federal statistical data.

## Revised research design

The source is a candidate for the original expenditure burden analysis
after review identified a noncommercial-only licence for the Lockwood et
al. survey datasets. The latter remains citation-only for the potentially
monetized Medium article. The BLS category is broader than spending on
state-run lottery tickets. Do not label its expenditure as exclusively
state-lottery ticket sales; any relationship to household income is
descriptive and no geographic targeting or causal conclusion follows.

Target one calendar-year 2024 baseline, nominal USD, civilian consumer
units represented by the CE Interview Survey. Confirm official definitions
before implementation. Follow the [documentation](https://www.bls.gov/cex/pumd_doc.htm)
and [PUMD FAQs](https://www.bls.gov/cex/csxfaqs.htm) for the applicable
quarter files, interview weights, income imputation, expenditure reference
months and UCC source selection. Calendar-year and collection-year estimates
are different. Verify whether the first quarter of 2024 must be obtained
from the 2023 archive and pin every input actually required.
Use NEWID at the interview grain and an explicitly validated join of
FMLI and MTBI; zero qualifying expenses only when the interview and category
coverage permit. Respect the repeated-interview design and replicate
weights if supported for uncertainty. Record sample counts, positive
reporting, weighted spending and income denominators; report disclosure-safe
income-group aggregates and distinguish real zeros from nonresponse.

The registry catalogues did not contain a compatible CE Interview
release. No new input bytes, schema, release hash or estimates are asserted
here. Confirm actual archive and UCC availability before implementing the
analysis. Preserve public-domain provenance and do not mirror individual
respondent records. The Census canonical archive is a *separate* fiscal
accounting source; do not combine it with CE expenditure as if either
dataset identifies the same transactions.

## Acquisition attempt, 2027-01-02

[Hosted workflow run 53273321112](https://github.com/DiogoRibeiro7/data/actions/runs/53273321112)
passed the synthetic aggregation tests but the official CSV archive download
returned HTTP 403. No archives were saved and no survey estimates were produced.
The offline builder expects authorized local copies of both release archives;
run it with `python scripts/aggregate_ce_lottery_losses.py --input-dir /path/to/archives --output-dir /path/to/aggregates`.
The aggregate includes UCC 620926 only, using the Interview Survey (not
an integrated Interview/Diary table), December-to-March carryover accounted
for by the reference-year filter and interview-month denominator. Review actual
coverage, source selection, income summary definitions and replicate variance
method before publication. No exact upstream hash is asserted before capture.
