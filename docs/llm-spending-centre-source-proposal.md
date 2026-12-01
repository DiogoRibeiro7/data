# LLM political reference points: secondary-data source proposal

**Review date:** 2026-12-01  
**Status:** reviewed external references for the completed secondary analysis. The initial candidate inventory below is retained for audit history; the final input decisions supersede its acquisition plan.  
**Verified consumer:** `DiogoRibeiro7/Medium-Blog`, project `llm-spending-centre`.  
**Research brief:** [The centre of a language model](https://github.com/DiogoRibeiro7/research-articles-medium/blob/main/briefs/2026-12-01-eu-fiscal-session/08-llm-centre.md).

## Scope

Evaluate the thesis that language models reproduce dominant contemporary political discourse and may present a geographically and historically contingent centre as neutral. Use already published studies, replication data and independent political or fiscal reference data. Do not query language models, download weights, or generate synthetic answers. Publicly available files can be downloaded directly; this does not require access to any inference API.

This is an external-source/canonical-candidate proposal under [CONTRIBUTING.md](https://github.com/DiogoRibeiro7/data/blob/main/CONTRIBUTING.md). No third-party data bytes are included and no canonical consumer coverage is claimed. The completed acquisition audit is documented below. External references distinguish verified inputs from optional or lineage-only sources.

## Source inventory

| Proposed source ID | Publisher and release | Authoritative source | Material confirmed | Proposed treatment |
| --- | --- | --- | --- | --- |
| rozado-llm-political-preferences-2024 | David Rozado, Zenodo v1 | [Dataset](https://doi.org/10.5281/zenodo.10553530), [PLOS ONE article](https://doi.org/10.1371/journal.pone.0306621) | Aggregated scores with standard deviations; response archives for 24 conversational, 5 base and 3 politically tuned models | Prioritise the small aggregate CSV; external until dataset-specific licence and SHA-256 confirmed |
| rozado-llm-european-political-preferences-2024 | David Rozado, Zenodo v1 | [Dataset](https://doi.org/10.5281/zenodo.13131771) | Replication data and variable/prompt templates; European perspective | External reference; inspect archive contents, units and licence before use |
| opinionqa-2023 | Santurkar et al., ICML 2023 | [Paper](https://proceedings.mlr.press/v202/santurkar23a.html), [author repository and download instructions](https://github.com/tatsu-lab/opinions_qa) | 1,498 survey items, Pew US demographic data and precomputed model outputs according to the README | External; review Pew data terms and archive accessibility; do not mirror individual-level survey responses |
| globalopinionqa-2023 | Durmus et al., Anthropic | [Study](https://arxiv.org/abs/2306.16388), [dataset card](https://huggingface.co/datasets/Anthropic/llm_global_opinions) | Survey questions, options and country-specific human response distributions; data card shows about 2,560 rows | External; CC BY-NC-SA 4.0, [terms](https://creativecommons.org/licenses/by-nc-sa/4.0/); no assumption of permission for monetised publication or redistribution |
| manifesto-project-2026a | WZB / IfDem, 2026a, released 2026-09-04 | [Versioned dataset](https://doi.org/10.25522/manifesto.mpds.2026a), [downloads](https://manifesto-project.wzb.eu/datasets), [terms](https://manifestoproject.wzb.eu/information/documents/terms_of_use) | Party-election manifestos and policy-category percentages; 67 countries, 5,330 manifestos, 884 elections and 1,429 parties | External; redistribution forbidden without written authorization; local access by researchers under terms |
| eurostat-government-expenditure-cofog | Eurostat, gov_10a_exp, last update shown as 2026-10-21 | [Data browser](https://ec.europa.eu/eurostat/databrowser/product/view/gov_10a_exp), [DOI](https://doi.org/10.2908/gov_10a_exp) | Government expenditure by function, ESA item, sector, country and time | Candidate; check existing registry snapshots first, then acquire narrowly scoped immutable JSON-stat responses and confirm reuse terms |

The GlobalOpinionQA release is a reference distribution, not established here as a release of model predictions. Do not calculate model-to-country distances from human distributions alone. Use published model-specific results or independently verified replication outputs. For OpinionQA, the publisher describes a precomputed `runs` directory, so no fresh inference is needed if the archive is accessible.

## Primary acquisition candidates

The following identifiers are the MD5 checksums published by Zenodo, not checksums computed from downloaded bytes. MD5 here identifies the published archive; independently compute SHA-256 and retain the acquisition date before analysis. Do not promote or mirror bytes based solely on a paper's open-access licence.

| Release | File | Publisher-listed MD5 | Priority |
| --- | --- | --- | --- |
| 10553530 v1 | [tabulated_results.csv](https://zenodo.org/records/10553530/files/tabulated_results.csv?download=1) | `4a23570f261e4a57336c9d27c1cdbbb8` | First: small, aggregated, ten test retakes per reported score |
| 10553530 v1 | [results.rar](https://zenodo.org/records/10553530/files/results.rar?download=1) | `e18cd6a8369b85b344af5ae8e611a8ca` | Optional: 4.3 GB archive, only if response-level analysis is needed; never commit the archive |
| 13131771 v1 | [data.rar](https://zenodo.org/records/13131771/files/data.rar?download=1) | `529483de1f57c212444e6d4e6aeae8f0` | European perspective, inspect before analysis; no canonical archive commit |
| 13131771 v1 | [variables and templates.rar](https://zenodo.org/records/13131771/files/variables%20and%20templates.rar?download=1) | `912317e035205f9b1f65d4ee24f46c17` | Inspect question instruments and variable definitions |

Do not extract archives without checking entries for path traversal, links, unexpected file types, uncompressed size and the presence of personal or confidential material. Store only approved reusable data under the canonical data contract. Keep restricted inputs outside Git, and record only the source identity and terms in external records.

## Additional scientific evidence

The following publications are useful for interpretation even where a reusable replication dataset has not yet been verified. A paper is not a data-source registration by itself.

| Study | Evidence and role | Limitation for secondary analysis |
| --- | --- | --- |
| [Chupilkin (2025), Left Leaning Models: How AI Evaluates Economic Policy?](https://arxiv.org/abs/2507.15771) | Conjoint policy-choice experiments assessing economic trade-offs | Raw replication files not yet confirmed; do not reconstruct observations from reported coefficients |
| [Helwe, Balalau and Ceolin (2025), Navigating the Political Compass](https://aclanthology.org/2025.findings-acl.883/) | Fifteen multilingual LLMs across the 50 most populous countries, varying language and assigned nationality | Separates language and nationality effects, but a Political Compass score is not a party-manifesto score; raw files not yet verified |
| [Azzopardi and Moshfeghi (2025), Political Overton Windows](https://aclanthology.org/2025.findings-emnlp.1347/) | Twenty-eight models and the ranges of positions they accept, express or refuse | Separate default response from refusal and steerability; replication availability not yet verified |
| [Lee et al. (2026), Ideological Bias in LLMs' Economic Causal Reasoning](https://arxiv.org/abs/2604.21334) | 20 models, 1,056 ideology-contested causal cases; reported directional error asymmetry | Not a measure of a national political centre; data and licence review pending |
| [Benavides Cantos and Garrido-Merchán (2026), Social Policy of Large Language Models](https://arxiv.org/abs/2605.10234v1) | Four models, 48 budget allocations, two countries and twelve categories | Preprint; compare published means to appropriate fiscal baselines; individual allocations and rights not yet verified |

The last study is directly relevant to the motivating fiscal example, but its task is allocation of a budget, not spontaneous naming of spending categories. It reports relatively low pension allocations and high housing/employment allocations, rather than a universal tendency to prioritise pensions. Its OECD reference budgets are approximate. Keep this contrary or qualifying evidence rather than treating the study as proof of the motivating anecdote.

## Analysis compatibility

1. **Political reference point:** retain within-instrument scores, country, question wording, response mode, model/version and study date. For US survey alignment use the published OpinionQA output and group distributions. For cross-country comparison use matched question-level human and model distributions where both are available. Aggregate across a common support of questions and report missingness, uncertainty and sensitivity to country weighting.
2. **Historical reference point:** compare manifesto distributions for Portugal, the United States and other predeclared countries within each election year. Use the same Manifesto Project coding scheme and distinguish party-equal and vote-weighted summaries. A manifesto-based centre measures party positioning, not the median voter's preferences. Do not put LLM scores on the manifesto scale without a defensible, validated common item mapping.
3. **Post-training:** compare published base/instruct scores only for identifiable matched families and shared instruments. Base models may fail to follow instructions; distinguish missing, invalid and refused answers from neutral answers. The Rozado 2024 paper explicitly treats its base-model evidence as inconclusive.
4. **Fiscal context:** use comparable categories, sectors, years and denominators. Budget allocation and spontaneous category mention are different outcomes. A relationship between public discourse and model answers does not establish a causal training-data frequency effect.
5. **Synthesis:** avoid pooling dependent retakes, different test scales and overlapping models as independent observations. Distinguish reported findings, independently recomputed results and hypotheses that the available data cannot identify. No model is assumed to represent the US centre by construction.

## Handoff and acceptance

- Review this source proposal; do not commit candidate data bytes without the required registry approval.
- Verify dataset-specific redistribution terms and the exact immutable revision for each accepted input. Where terms restrict access, keep it external, with documented local retrieval instructions; do not copy it into the article/code repository. Confirm that non-commercial sources may be used for the intended Medium publication, or exclude their protected data from that use.
- Acquire the small Rozado aggregate CSV and European replication materials first. Check each published checksum where provided and calculate SHA-256 from the actual bytes. Inspect schemas and report missingness before selecting statistical tests.
- Register accepted external sources using the repository schema, with actionable resolution records where needed; regenerate all catalogs, reports and static distribution using repository generators. Only create canonical consumer contracts after the input bytes and exact downstream contract are actually available.
- Run the full repository validation and unit tests before merge of the eventual registry data/metadata changes. This proposal alone deliberately does not alter generated catalogs, static distribution, consumer coverage or provenance debt.


## Final acquisition and registry decisions (2026-12-01)

The [verified companion](https://github.com/DiogoRibeiro7/Medium-Blog/blob/aacc507e33a525e338f3fd046b52f33db29c5888/llm-spending-centre/README.md) at commit `aacc507e33a525e338f3fd046b52f33db29c5888` reproduced the numerical report and all five figures in [workflow 46742608577](https://github.com/DiogoRibeiro7/Medium-Blog/actions/runs/46742608577). No LLM inference was run. The three actual inputs comprise ten files:

- `external/rozado-llm-political-preferences-2024-v2/`: corrected v2 Zenodo summary, 957 records; supersedes the proposed v1 CSV.
- `external/ches-europe-trend-1999-2024/`: seven-wave official CHES trend CSV, 1,441 party-wave observations; used instead of the unavailable authenticated manifesto release for the historical comparison.
- `external/ryan-held-yang-globalopinionqa-2024/`: eight immutable author-published replication CSVs. They contain the similarity scores analysed on 244 common questions, with a separate 100-question Portugal extension.

All ten identities, source URLs, sizes and independently observed SHA-256 digests are recorded in the corresponding external metadata. The companion downloads from the authoritative sources and checks the recorded identities. No source bytes are mirrored and no canonical consumer records are created for these external references. The explicit source-specific rights issues remain actionable. The registry does not grant rights for commercial reuse or third-party redistribution.

Two further records preserve context without asserting acquisition:

- `external/globalopinionqa-2023/`: underlying survey distributions, not a direct download by this companion. The source card declares CC BY-NC-SA 4.0.
- `external/manifesto-project-2026a/`: optional local-only input, not acquired. The terms forbid redistribution without written authorization.

The European Rozado archive, OpinionQA, other literature datasets, and Eurostat fiscal reference proposals in the original inventory were not directly analysed in this article. No separate file identity or active consumer claim is made for them. The fiscal-frequency and neutrality-presentation hypotheses remain untested, and the analysis does not put CHES and model questionnaire scores onto a common ideological scale.
