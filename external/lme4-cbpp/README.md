# Contagious bovine pleuropneumonia in Ethiopian herds (lme4)

Lesnoff, M., Laval, G., Bonnet, P., Abdicho, S., Workalemahu, A., Kifle, D., Peyraud, A., Lancelot, R. and Thiaucourt, F. (2004). Within-herd spread of contagious bovine pleuropneumonia in Ethiopian highlands. Preventive Veterinary Medicine 64(1), 27-40. Serological incidence in 15 zebu herds of the Boji district, by quarterly period. The `cbpp` file is the one used in the lme4 examples.

## Consumer contract

`Medium-Blog/glmm-laplace-vs-quadrature` downloads the file listed in `metadata.yaml` from the pinned URL, checks the SHA-256 and rebuilds every table at each run. `Medium-Blog/lgt-bayesian-posterior` reads the same file with the same digest through `data_sources/lme4-lgt-bayesian-posterior.json`, to sample the posterior of a binomial GLMM with one random intercept (real-data validation of Part 7 of *Generative Modelling Beyond Neural Networks*).

## Why the bytes are not mirrored

The data are distributed under the GPL in the R package lme4. The consumer reads a pinned third-party CSV conversion (Rdatasets) whose digest is recorded here, so no bytes are stored in this registry.
