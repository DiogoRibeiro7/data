# RCAEval: microservice observability and fault localisation

## Source identity

RCAEval is a measurement benchmark for identifying faulty services in
distributed applications. Its authors collected telemetry from instrumented
testbed systems under controlled fault injections, rather than relying on
synthetic time series or on unlabelled production incident tickets.

- Paper: Luan Pham, Hongyu Zhang, Huong Ha, Flora Salim and Xiuzhen Zhang,
  *RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with
  Telemetry Data*, WWW 2025 companion proceedings, pp. 777–780.
  [Preprint (v5)](https://arxiv.org/abs/2412.17015v5).
- Original data release: [Zenodo, DOI 10.5281/zenodo.14590730](https://doi.org/10.5281/zenodo.14590730).
- Author-maintained [benchmark repository](https://github.com/phamquiluan/RCAEval).
- Author-maintained [Parquet dataset card](https://huggingface.co/datasets/phamquiluan/RCAEval).
- Selected distribution revision:
  [8b6c06a7a15bcecdbf70b611a13b789c5925dc17](https://huggingface.co/datasets/phamquiluan/RCAEval/commit/8b6c06a7a15bcecdbf70b611a13b789c5925dc17).
  This is a Hugging Face dataset repository revision, not a commit of the benchmark's
  software repository; the DOI identifies the original data release, not the Parquet bytes.

The dataset card explicitly declares MIT licensing. Retain the applicable
licence and attribution with any redistribution. This record is external:
raw and derived files are not included in this repository. Large raw
telemetry should stay in the shared data platform's verified storage/cache,
not in Git. Review text and telemetry attributes for sensitive material
before publishing any excerpts or derived research artifacts.

## Data structure and intended subset

The publisher documents 735 labelled fault cases across Online Boutique,
Sock Shop and Train Ticket. Some suites do not contain traces or logs.
RE2-OB (Online Boutique) is the initial target because the publisher reports
90 cases with all three signal types and repeated resource and network fault
injections. These are source-reported counts; the local acquisition must
independently validate that inventory and modality coverage.

| File | Publisher-documented contents | Expected grain |
| --- | --- | --- |
| `cases.parquet` | Case key, benchmark/system, injected fault, repetition, service label, injection time, modality coverage | One row per case |
| `<case>/metrics.parquet` | Metric observations in wide format with Unix-second `time`; individual metric units vary | Observation timestamp |
| `<case>/logs.parquet` | Event timestamp, container identity, message | Log event |
| `<case>/traces.parquet` | Trace/span/parent identifiers, service identity, time, duration and status | Span record |
| `<case>/inject_time.txt` | Unix-second injection timestamp | Case |

Units and semantics of log/span timestamps, duration and status, service
identity mapping, duplicate keys and missingness must be checked against
the actual files before curation. Keep trace and span identifiers as strings.
Unobserved metric values are not zeros and must not be silently filled with
future values.

## Acquisition and provenance

1. Check the shared analytical catalogue/cache for an exact existing
   compatible vintage. No archived vintage was verified when this source
   record was prepared.
2. Resolve and download `cases.parquet` from the exact revision in
   `metadata.yaml`, then enumerate every `dataset == "RE2-OB"` case.
   Download only the matching case folders' required files, not unrelated
   suites or the full original archives.
3. Record the upstream revision, exact file paths, byte counts and SHA-256
   hashes; verify against upstream object digests when available. Check the
   case-key inventory, modality presence, coverage, label/injection-time
   consistency, and schemas. Retain missing/failed cases and reasons; do not
   silently filter to cases that a model can diagnose.
4. Use the existing shared data-platform access and storage mechanisms;
   record actual validated catalogue and artifact hashes before making a
   downstream analytical contract. Keep source labels separate from the
   candidate feature tables and restrict label access to evaluation.

Status: **source metadata verified; data acquisition, file integrity,
platform publication and downstream use not yet verified**. No source
hashes, archived dataset identity or implemented consumer is asserted.

## Planned research use

The initial motivation is a Medium article on treating logs as event data,
metrics as measurements in time, and traces as linked operations. The
practical question is whether combining complementary signals improves
service-level fault localisation relative to each signal on its own.

The population for the first comparison is the publisher's RE2-OB
controlled fault cases at this exact revision. For each case, compare
telemetry before the known injection time to a fixed observation window
after injection, using only observations available by the diagnostic
cutoff. The injection time serves as an oracle incident start for this
localisation study; this is not a detection evaluation. Compare
metrics-only, logs-only, traces-only and combined rankings on identical
cases and candidate services. Define the candidate universe from telemetry
or a fixed service inventory independent of fault labels. Evaluate top-1,
top-3 and mean reciprocal rank with per-fault stratification and paired
uncertainty. Missing labels from the candidate universe count as misses.

The case paths themselves reveal the answer. Use opaque IDs in the analysis;
exclude fault type, labelled service and root-cause annotations from features,
ranking and candidate selection. Group repeated injections by service/fault
pair in uncertainty estimates and any tuning/evaluation split. Preserve
negative results and distinguish ranking the injected service from identifying
causation in unrestricted production systems.

The intended research companion is
[medium-research-lab](https://github.com/DiogoRibeiro7/medium-research-lab).
A detailed study design and verified data contract belong there after
source registration and data preparation. No consumer record is created
until a real consumer exists.
