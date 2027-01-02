# State-run lotteries: Lockwood et al. replication package

Source: [Zenodo v1](https://doi.org/10.5281/zenodo.10850867).
Benjamin B. Lockwood, Hunt Allcott, Dmitry Taubinsky and Afras Y. Sial,
"What Drives Demand for State-Run Lotteries? Evidence and Welfare
Implications", *Review of Economic Studies* 92(4), 2025, pp. 2578–2623.
The [author-hosted paper](https://benlockwood.com/papers/Lockwood_Allcott_Taubinsky_Sial_2024_RES_Lotteries.pdf)
describes the survey instrument, weights, response-quality exclusions and
the authors' models. The [NLM dataset record](https://datasetcatalog.nlm.nih.gov/dataset?q=0002001605)
identifies CC BY 4.0. The deposit's own metadata confirmed this licence in the
[successful capture run](https://github.com/DiogoRibeiro7/data/actions/runs/53223086531).
The [metadata-only audit](https://github.com/DiogoRibeiro7/data/actions/runs/53271287307)
found that the authors specify CC BY-NC for their three survey datasets.
We therefore treat survey-file use as noncommercial for this project.
The commercial La Fleur's data are omitted.

## Source and research gap

The version-specific deposit identifies `Lotteries_Replication.zip` (about
36.1 MB; publisher MD5 `437ba3fa4c393d1805cfe3f3f0b120e1`).
It reports non-confidential data and replication scripts. The successful capture verified the archive's publisher checksum and ZIP
CRCs. Its exact identity and candidate member paths are now pinned in
[identity.json](capture-2027-01-02/identity.json). The presence of a Stata file
does not establish whether its data are real, complete, or available for
independent analysis. The audit confirmed 3,013 header observations and 228 variable definitions,
including `weight` (adult post-stratification weight) and `expend_total`
(monthly lottery spending). No respondent observations were read. These
metadata do not by themselves validate the analytical sample or values.

The 2020 survey elicits respondent-level typical monthly spending on
state lottery products in 2019; the paper reports a follow-up in April 2021.
The survey is not an administrative ledger and the spending numerator is not
necessarily the entire household's spending. Do not infer individual income,
net losses or actual prizes from an income category or gross expenditure.

The canonical and external registry catalogues were inspected on
2027-01-02; neither contains a compatible lottery survey or lottery finance
dataset. Relevant existing tax research does not answer this question.
The hosted analytical catalogue was not accessible in the current environment
and no verified local catalogue was present. Check it again before any
subsequent canonical promotion or shared-platform curation.

## Original research design (superseded for this article)

Given the survey-specific noncommercial licence, the planned potentially
monetized Medium article will cite the published Lockwood et al. findings
without using the microdata for original estimates. The candidate replacement
is the [BLS Consumer Expenditure Interview Survey](../bls-consumer-expenditure-interview-2024/README.md).
Its expense category is broader than state-run lotteries. The original
pre-acquisition question and design below are preserved for provenance.

New programme: `medium-research-lab/studies/economics/lottery-regressivity`.
Editorial destination: private `research-articles-medium`, following verified
research evidence. No new standalone repository.

Question: is state-lottery spending disproportionately burdensome to adults
in lower-income households, and how much of aggregate ticket revenue returns
to players versus finances administration and public purposes?

Primary population and grain: adults in the authors' 2020 US survey, one
eligible respondent per row; 2019 spending, nominal USD/month; household
income (annual USD, as defined in the codebook); published survey weights
and original quality exclusions. Confirm exact population and reference
period from the codebook; do not silently pool the follow-up.

Predeclared estimands:
- weighted fraction reporting positive spending, weighted unconditional
  mean monthly gross spending (including non-players) and conditional mean
  among players, by reported household income category; sample counts and
  weight totals for denominators;
- annualised reported individual spending relative to household income:
  only use an exact denominator if the archive provides it. If income is
  interval-coded, report ratio-of-means bounds for closed positive-income
  bins and a transparent midpoint sensitivity, separately from any
  respondent-level mean ratio. No fabricated midpoint for zero-income
  or open-ended categories;
- concentration of gross spending by income rank and by player spending
  intensity, with appropriately labelled grouped estimates; investigate
  nonresponse, top spenders, weighting and alternative category definitions;
- fiscal accounting using a separate [Census source](../census-state-lottery-finances/README.md);
  sales less prizes is not the same as government proceeds after expenses.
  Never allocate national receipts to income groups as if observed;
- independent Portuguese evidence from the
  [2023 scratch-card report](../ces-portugal-scratchcard-survey-2023/README.md),
  kept distinct in population, product, income measure and outcome.

Use survey-design uncertainty where the required sampling information is
available; otherwise label any weighted bootstrap intervals as approximate,
state assumptions and do not imply design-valid precision. Document missing
income, weights and spending separately before complete-case analyses.
No causal claim about poverty causing lottery play, behavioural biases
causing all demand, or deliberate government targeting. Neither the survey
nor the fiscal data identifies sales by ZIP code; that requires a separately
validated geographic study and is outside this first article.

## Capture and data boundary

The original capture checked the fixed Zenodo record, deposit-level licence,
advertised size and MD5, archive structure and SHA-256. The completed scoped
workflow ran `scripts/inspect_lottery_inputs.py` against the pinned archive
bytes to audit the authors' README, codebook and Stata variable metadata.
It reads no survey observations. Only review metadata and documentary
excerpts are retained. It does not publish archive contents,
respondent data or a canonical dataset. The completed audit and
file-specific licence decision are recorded in
[review.json](capture-2027-01-02/review.json). The survey stays upstream and
is not selected for original estimates in the potentially monetized
article. No unverified data contract or implemented consumer is registered.
