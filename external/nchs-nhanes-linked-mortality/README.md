# NHANES 1999-2018 with the 2019 public-use linked mortality files

The National Health and Nutrition Examination Survey (NHANES) interviews and examines a sample of the US civilian noninstitutionalised population in two-year cycles. The National Center for Health Statistics (NCHS) links adult participants to the National Death Index and publishes public-use linked mortality files (LMF) with vital status, leading underlying cause of death and months of follow-up to 31 December 2019.

- Sources: NHANES data files at `https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/<first year>/DataFiles/<name>.xpt` (for example [DEMO_J.xpt](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DEMO_J.xpt), documented in [DEMO_J.htm](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DEMO_J.htm)), and the [2019 public-use LMF](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm) on the [NCHS FTP site](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality/).
- Capture: [`capture-2026-12-21/inventory.json`](capture-2026-12-21/inventory.json), 40 files: `DEMO`, `SMQ` and `MCQ` with the cycle suffix (none for 1999-2000, `_B` to `_J` for 2001-2002 to 2017-2018) and `NHANES_<cycle>_MORT_2019_PUBLIC.dat`.
- Derived dataset: `datasets/nhanes-smoking-mortality-cells-2026-12-21`, built by `scripts/aggregate_nhanes_smoking_mortality.py` in `.github/workflows/build-nhanes-smoking-mortality.yml`.

## Rights

Public domain, as works of the US federal government, used under the [NCHS data use agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html): the data may be used only for statistical reporting and analysis, and no attempt may be made to learn the identity of any participant. Cite as: National Center for Health Statistics, National Health and Nutrition Examination Survey 1999-2018, and NCHS 2019 Public-Use Linked Mortality Files.

## Data notes

- The linked mortality files are fixed-width text. The layout of NCHS's read-in programs: `SEQN` columns 1-6, `ELIGSTAT` 15, `MORTSTAT` 16, `UCOD_LEADING` 17-19, `DIABETES` 20, `HYPERTEN` 21, `PERMTH_INT` 43-45, `PERMTH_EXM` 46-48. Only adults are eligible for follow-up (`ELIGSTAT` 1).
- In the public-use files NCHS replaced follow-up time or cause of death with synthetic values for some records to reduce disclosure risk. Vital status was not changed.
- `RIDAGEYR` is top-coded at 85 in 1999-2006 and at 80 from 2007. `INDFMPIR` is top-coded at 5.
- Cycles are combined with the pooled interview weight: `WTINT4YR` x 2/10 for 1999-2002 and `WTINT2YR` x 1/10 for 2003-2018, following the NHANES analytic guidelines.
- Each row describes one participant, so the registry stores no rows from these files.

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 11 of the survival series, hazard ratios against causal contrasts for smoking and mortality, through the aggregate dataset `nhanes-smoking-mortality-cells-2026-12-21`.
