# Old Faithful geyser (R datasets)

Azzalini, A. and Bowman, A. W. (1990). A look at some data on the Old Faithful geyser. *Applied Statistics* 39(3), 357-365; Härdle, W. (1991). *Smoothing Techniques with Implementation in S*. Springer. 272 eruptions of the Old Faithful geyser in Yellowstone National Park: eruption duration and waiting time to the next eruption, in minutes. The file is the Rdatasets CSV conversion of the `faithful` object of the R `datasets` package, at a pinned commit.

## Consumer contract

`Medium-Blog/lgt-foundations` downloads the file listed in `metadata.yaml` through `data_sources/rdatasets-faithful-lgt-foundations.json`, checks the SHA-256 and rebuilds every table at each run (real-data validation of Part 1 of *Generative Modelling Beyond Neural Networks*).

## Why the bytes are not mirrored

The data are distributed with R under the GPL. The consumer reads a pinned third-party CSV conversion whose digest is recorded here, so no bytes are stored in this registry.
