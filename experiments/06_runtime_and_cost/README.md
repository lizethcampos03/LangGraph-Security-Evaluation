# Runtime and cost (Table 4)

Manuscript: Section 5.6, Table 4.

| Item | Detail |
|---|---|
| Objective | Report per-stage latency and LLM cost of the workflow. |
| Dataset and cohort | The same 530 repeatability attempts. |
| Conditions and reported values | Completed mean latency 184.78 s; total recorded LLM cost $4.8372; mean $0.00913 per attempt; repair LLM cost $0.6907. |
| Historical runner | Shares the repeatability runners (`experiments/05_repeatability/`); analysis in `analyze_formal_repeatability_v1.py`. |
| Model configuration | As 05. |
| Prompts | As 05. |
| Input manifests | As 05. |
| Execution records / raw output | Per-call `raw.json` usage fields and `transport.json` timings in the repeatability evidence. |
| Scoring | Provider-reported `usage.cost` (LLM cost only: excludes local compute, retrieval index and Docker time) and wall-clock seconds. |
| Validation suites | Not applicable. |
| Result tables | `results/final_results/manuscript_tables/table4_runtime_cost.csv` |
| Reproduction | Mode 1: latency mean is recomputed; per-attempt cost aggregation from raw usage is PARTIAL (aggregate recorded values only). |
| External dependencies | None for verification. |
| Known limitations | Latency and pricing vary with provider load and rates; costs are per-attempt LLM costs only. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
