# BEIR benchmark: five test sets (SciFact, NFCorpus, ArguAna, SCIDOCS, FiQA-2018)

[BEIR](https://github.com/beir-cellar/beir) (Thakur, Reimers, Rücklé, Srivastava and Gurevych,
*BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models*,
NeurIPS 2021 Datasets and Benchmarks) repackages public retrieval datasets in one format: a
`corpus.jsonl`, a `queries.jsonl` and `qrels/<split>.tsv` per dataset. The zips are served by
UKP Lab at TU Darmstadt, and the BEIR README lists the MD5 of each.

The bytes are not mirrored here. BEIR states that it does not grant a licence to the datasets it
packages, and the original datasets carry different terms (below), so the authoritative upstream
stays the byte source and consumers download, check and discard.

## Files

Downloaded from `https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/<name>.zip`.
The MD5 is the one in the BEIR README at commit
[`ef83d29`](https://github.com/beir-cellar/beir/blob/ef83d29307061c65d04b035b4f4e7c18bd8374af/README.md);
size and SHA-256 were measured on download on 7 December 2026.

| Dataset | Zip | Bytes | MD5 (BEIR README) | SHA-256 |
| --- | --- | ---: | --- | --- |
| SciFact | `scifact.zip` | 2,816,079 | `5f7d1de60b170fc8027bb7898e2efca1` | `536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165` |
| NFCorpus | `nfcorpus.zip` | 2,448,432 | `a89dba18a62ef92f7d323ec890a0d38d` | `efe5be03f8c5b86a5870102d0599d227c8c6e2484328e68c6522560385671b0b` |
| ArguAna | `arguana.zip` | 3,773,617 | `8ad3e3c2a5867cdced806d6503f29b99` | `cfdf79adce27a401b3cd3ea267903134dbfab2c6afeb95d7fe5724a00bf7557b` |
| SCIDOCS | `scidocs.zip` | 142,471,588 | `38121350fc3a4d2f48850f6aff52e4a9` | `96640201687767c9b1fcc5af7a80b90fb325b37fa25329c2586c25edcfa17ef1` |
| FiQA-2018 | `fiqa.zip` | 17,948,027 | `17918ed23cd04fb15047f73e6c3bd9d9` | `32c7df99ed21252fdfb2cf3f5673502a8d245ee0c44c4a133570d92ce2b3ad02` |

## Terms of the original datasets

| Dataset | Original source | Terms found |
| --- | --- | --- |
| SciFact | [allenai/scifact](https://github.com/allenai/scifact) (Wadden et al., EMNLP 2020) | Claims and annotations CC BY 4.0; abstracts in `corpus.jsonl` from S2ORC, ODC-By 1.0 ([LICENSE.md at `68b98a5`](https://github.com/allenai/scifact/blob/68b98a56d93e0f9da0d2aab4e6c3294699a0f72e/LICENSE.md)) |
| NFCorpus | [NFCorpus page](https://www.cl.uni-heidelberg.de/statnlpgroup/nfcorpus/) (Boteva et al., ECIR 2016) | "Free to use for academic purposes"; other uses of the NutritionFacts.org content need its author's permission |
| ArguAna | [ArguAna data page](http://argumentation.bplaced.net/arguana/data) (Wachsmuth, Syed and Stein, ACL 2018) | No licence stated; citation requested |
| SCIDOCS | [allenai/scidocs](https://github.com/allenai/scidocs) (Cohan et al., ACL 2020) | Repository licence CC BY 4.0 ([LICENSE at `ebf239d`](https://github.com/allenai/scidocs/blob/ebf239d30d70062b4111f9e3a8efe2b3d3f3d303/LICENSE)) |
| FiQA-2018 | [FiQA 2018 challenge](https://sites.google.com/view/fiqa/) (Maia et al., WWW 2018 companion) | No licence found on the challenge page; the Hugging Face card of the BEIR copy says CC BY-SA 4.0, which is the packager's label, not the original's |

Cite BEIR and the original paper of every dataset used.

## Consumers

- [`Medium-Blog/retrieval-stage-eval`](https://github.com/DiogoRibeiro7/Medium-Blog/tree/main/retrieval-stage-eval):
  lexical, dense, hybrid and reranked retrieval measured query by query on the five test sets.
  It downloads each zip, checks the MD5 against the BEIR README and the size and SHA-256 against
  its contract `data_sources/beir-benchmark-subsets.json`, and never commits the bytes. Its
  committed results are per-query scores and query ids, not dataset text.
