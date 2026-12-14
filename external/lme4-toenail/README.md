# Toenail onychomycosis trial (lme4)

De Backer, M., De Vroey, C., Lesaffre, E., Scheys, I. and De Keyser, P. (1998). Twelve weeks of continuous oral therapy for toenail onychomycosis caused by dermatophytes: a double-blind comparative trial of terbinafine 250 mg/day versus itraconazole 200 mg/day. Journal of the American Academy of Dermatology 38(5, Suppl. 2), S57-S63. The binary outcome is moderate or severe onycholysis at up to seven visits per patient. Lesaffre and Spiessens (2001) used these data to show how estimates of a logistic random-intercept model change with the number of quadrature points.

## Consumer contract

`Medium-Blog/glmm-laplace-vs-quadrature` downloads the file listed in `metadata.yaml` from the pinned URL, checks the SHA-256 and rebuilds every table at each run. `Medium-Blog/lgt-bayesian-posterior` reads the same file with the same digest through `data_sources/lme4-lgt-bayesian-posterior.json`, to sample the posterior of a binomial GLMM with one random intercept (real-data validation of Part 7 of *Generative Modelling Beyond Neural Networks*).

## Why the bytes are not mirrored

The data are distributed under the GPL in the R package lme4. The consumer reads a pinned third-party CSV conversion (Rdatasets) whose digest is recorded here, so no bytes are stored in this registry.
