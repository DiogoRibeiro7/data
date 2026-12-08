# UCI Diabetes 130-US hospitals, 1999 to 2008

Clore, J., Cios, K., DeShazo, J. and Strack, B. (2014). *Diabetes 130-US Hospitals for Years 1999-2008* [Dataset]. UCI Machine Learning Repository, [doi:10.24432/C5230J](https://doi.org/10.24432/C5230J), CC BY 4.0. 101,766 inpatient encounters of 71,518 patients with diabetes in 130 US hospitals, extracted from the Cerner Health Facts database, with the readmission outcome (none, after 30 days, within 30 days). The study that introduced it is Strack, B. et al. (2014), *Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records*, BioMed Research International, [doi:10.1155/2014/781670](https://doi.org/10.1155/2014/781670).

## Consumer contract

`Medium-Blog/preprocessing-leakage-cv` downloads `diabetic_data.csv` from the pinned URL (or the pinned mirror), checks its size and SHA-256 and rebuilds every table at each run, through `data_sources/preprocessing-leakage-cv.json`.

## Why the bytes are not mirrored

The UCI Machine Learning Repository is the authoritative source. The consumer reads pinned copies whose digest is recorded here, so no bytes need to be stored in this registry. The copies have not yet been compared with the UCI download, which is the open item in `metadata.yaml`.
