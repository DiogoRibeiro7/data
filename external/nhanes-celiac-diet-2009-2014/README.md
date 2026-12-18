# NHANES coeliac disease and gluten-free diet, 2009–2014

## Source identity

CDC/NCHS National Health and Nutrition Examination Survey (NHANES), three two-year public-use releases. This external reference supports [food-intolerance-risk-perception](https://github.com/DiogoRibeiro7/medium-research-lab/tree/main/studies/social-sciences/food-intolerance-risk-perception).

Review date: 2026-12-14. The nine codebooks were located in the official CDC archive. The binary URLs below follow the CDC XPT release convention; a successful binary retrieval, format verification, file size and SHA-256 are still required for every file. This record is a discovery contract, not an immutable data vintage.

| Cycle | Data file | Codebook | Candidate download |
| --- | --- | --- | --- |
| 2009-2010 | DEMO_F.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2009/DataFiles/DEMO_F.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2009/DataFiles/DEMO_F.xpt) |
| 2009-2010 | MCQ_F.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2009/DataFiles/MCQ_F.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2009/DataFiles/MCQ_F.xpt) |
| 2009-2010 | TGEMA_F.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2009/DataFiles/TGEMA_F.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2009/DataFiles/TGEMA_F.xpt) |
| 2011-2012 | DEMO_G.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/DEMO_G.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/DEMO_G.xpt) |
| 2011-2012 | MCQ_G.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/MCQ_G.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/MCQ_G.xpt) |
| 2011-2012 | TGEMA_G.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/TGEMA_G.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/TGEMA_G.xpt) |
| 2013-2014 | DEMO_H.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DEMO_H.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DEMO_H.xpt) |
| 2013-2014 | MCQ_H.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/MCQ_H.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/MCQ_H.xpt) |
| 2013-2014 | TGEMA_H.xpt | [CDC documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/TGEMA_H.htm) | [XPT](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/TGEMA_H.xpt) |

## Minimal analytical input contract

| Component | Required fields | Purpose |
| --- | --- | --- |
| DEMO | SEQN, RIDAGEYR, RIDSTATR, RIAGENDR, RIDRETH1, WTMEC2YR, SDMVSTRA, SDMVPSU | Eligibility, common demographic groups, examination weights and survey variance design |
| MCQ | SEQN, MCQ082, MCQ086 | Reported coeliac diagnosis by a health professional and gluten-free dietary behaviour |
| TGEMA | SEQN, LBXTTG, LBXEMA | Two-stage IgA tissue transglutaminase and endomysial antibody testing |

Use the CDC-released participant sequence number only for documented within-survey joins. Keep cycle as part of the analytical key; enforce unique keys within each source file, check join coverage, and retain missingness rather than silently dropping participants during ingestion.

The assay codebooks report positive (1), negative (2), and weakly positive (3) results. EMA is available for a small subset after initial screening; its absence is not automatically a missing entire serology screen or a negative laboratory result. Do not blanket-drop records with missing EMA. The research implementation must document the screening logic, handling of equivocal results and missing questionnaire responses against the publication methods and codebooks.

Use appropriate exam weights and masked design variables; preserve the underlying design and use domain estimation where needed. Confirm any direct standardization target before claiming exact reproduction of published estimates.

## Published benchmarks (not newly calculated)

- Kim et al. (2016), [DOI 10.1001/jamainternmed.2016.5254](https://doi.org/10.1001/jamainternmed.2016.5254): original primary reproduction target. Published cycle sample counts 7,798; 6,903; 7,577. Uses reported clinical diagnosis with a gluten-free diet or double-positive serology to define coeliac disease, and separates gluten avoidance without identified coeliac disease.
- Choung et al. (2017), [PMID 28017411](https://pubmed.ncbi.nlm.nih.gov/28017411/): secondary comparison using overlapping NHANES data, not an independent population replication. Different analytic choices may explain discrepancies. Participants avoiding gluten without coeliac disease by cycle: 49 of 7,798, 69 of 6,903 and 95 of 7,576. Undiagnosed coeliac disease 0.6%, 0.6% and 0.3% (29, 27 and 23 cases, P for trend 0.01). These published aggregates are transcribed by the [challenge-evidence part](https://github.com/DiogoRibeiro7/medium-research-lab/tree/cbb041f6757e386e672ddb4026f290b9a5ec0635/studies/social-sciences/food-intolerance-risk-perception/parts/challenge-evidence), which does not use the microdata.
- CDC [NHANES analytic guidelines](https://wwwn.cdc.gov/nchs/nhanes/analyticguidelines.aspx) and [tutorial](https://wwwn.cdc.gov/nchs/nhanes/tutorials/).

The source does not establish lactose intolerance prevalence, motivations for avoidance, social-media exposure, or the absence of other gluten/wheat-related medical conditions.

## Rights and storage

Read the [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html) before using any data. CDC [citation guidance](https://wwwn.cdc.gov/Nchs/Nhanes/Nhanescitation.Aspx) describes attribution and the generally public-domain status of federal materials, but the specific NCHS confidentiality and use restrictions remain applicable. The [public-use access page](https://www.cdc.gov/rdc/public-nchs-data/index.html) confirms researchers can use these datasets without an RDC application.

As a conservative project policy, do not mirror respondent-level health records in this public registry or public research repo. Do not assume a generic open-data licence removes the restrictions. Use access-controlled storage, the minimum necessary columns for analysis and disclosure-reviewed aggregate results. No external identifiable data linkage or re-identification is permitted.

## Acquisition and handoff

The shared data platform owns acquisition. The next platform change should use existing ingestion and receipt contracts, capture the nine exact XPT files and relevant documentation, validate content type/format, required columns and unique keys, and write source URL, retrieval timestamp, byte count and SHA-256 for each acquired file. Keep original bytes unchanged, block incomplete sets and record a dataset vintage only after verification. Do not create a canonical registry handoff until the applicable storage and redistribution basis has been reviewed and the files actually pinned.

No source bytes, credentials, participant records, invented hashes, or research results are committed by this reference.
