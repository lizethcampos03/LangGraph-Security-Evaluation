# Workflow repeatability (Section 5.5)

Manuscript: Section 5.5.

| Item | Detail |
|---|---|
| Objective | Measure run-to-run consistency of the end-to-end workflow. |
| Dataset and cohort | Calibration: 106 implementations × 5 repetitions = 530 attempts. |
| Conditions and reported values | 530 attempted, 528 completed; TP242 TN257 FP8 FN21 (resolved); schedule seed 20261203, 24 workers. |
| Historical runner | `recovered/runners/prepare_repeatability_experiment_v1.py`, `recovered/runners/analyze_formal_repeatability_v1.py`; the historical workflow runtime is in `recovered/final_langgraph_workflow_v1/` and the mirror. |
| Model configuration | Historical workflow `multilingual_workflow.py` (SHA-256 `78d33a71226a9de147096dd27b3823b7e09322c609d296e9a09c4f90b9c16f83`), DeepSeek V4.1 Flash, R1-K30, A3, R3. |
| Prompts | Saved per-run requests in `recovered/formal_workflow_repeatability_v2/production_execution_v1/`. |
| Input manifests | `frozen_production_configuration.json`, `evaluation_labels.json`, `execution_manifest.json`. |
| Execution records / raw output | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/formal_workflow_repeatability_v2/` (mirror) + `recovered/formal_workflow_repeatability_v2/` (531 originals-only files). |
| Scoring | Resolved-attempt exact-target scoring; per-repetition and across-repetition statistics in `formal_analysis_finalization_v1/`. |
| Validation suites | Not applicable. |
| Result tables | `results/final_results/manuscript_tables/repeatability_5_5.csv` |
| Reproduction | Mode 1 recomputes counts and mean latency from `per_execution_results.json`. Mode 2: 530 paid workflow runs. |
| External dependencies | OpenRouter + OpenAI. |
| Known limitations | Two failed attempts excluded from resolved counts; the historical runtime identity is the hash recorded at run time, but its dependencies (LangGraph 1.2.25) differ from the integrated requirements. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.

Additional mirrored runners: `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/final_langgraph_workflow_v1/run_formal_repeatability.py` and `run_formal_heldout.py`.
Mode 1 also recomputes cost from per-call `usage.cost` (total $4.8372 over 530 attempt directories).
