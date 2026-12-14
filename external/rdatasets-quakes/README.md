# Fiji earthquakes (R datasets)

1,000 seismic events of magnitude above 4.0 near Fiji since 1964, with latitude, longitude, depth, magnitude and the number of reporting stations; one of the Harvard PRIM-H project data sets, from Dr John Woodhouse, Department of Geophysics, Harvard University. The file is the Rdatasets CSV conversion of the `quakes` object of the R `datasets` package, at a pinned commit.

## Consumer contract

`Medium-Blog/lgt-foundations` downloads the file listed in `metadata.yaml` through `data_sources/rdatasets-quakes-lgt-foundations.json`, checks the SHA-256 and rebuilds every table at each run (real-data validation of Part 1 of *Generative Modelling Beyond Neural Networks*).

## Why the bytes are not mirrored

The data are distributed with R under the GPL. The consumer reads a pinned third-party CSV conversion whose digest is recorded here, so no bytes are stored in this registry.
