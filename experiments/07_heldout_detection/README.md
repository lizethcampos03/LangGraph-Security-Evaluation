# Held-out detection (Table 5, Section 5.7)

Manuscript: Section 5.7, Table 5.

| Item | Detail |
|---|---|
| Objective | Evaluate the workflow on the held-out cohort, before and after benchmark-informed behavioral feedback, with structured and explanation-aware scoring. |
| Dataset and cohort | Held-out dataset: 90 pairs, 180 implementations, 65 CWEs (30 Python / 30 Go / 30 TypeScript). |
| Conditions and reported values | Structured F1 70.81 → 73.94 (final TP61 TN72 FP15 FN28 unresolved 4); explanation-aware F1 71.60 → 74.70 (TP62 FN27). |
| Historical runner | `recovered/runners/run_reconciled_workflow.py`, `run_a3_partitioned_v3.py`, `analyze_reconciled_detection.py`; feedback rounds V4/V5 scripts are in the mirrored evidence (`expanded_repair_validation_batch_v4/`, `heldout_final_completion_v5/`). |
| Model configuration | Historical runtime `78d33a71…` with DeepSeek V4.1 Flash settings. |
| Prompts | Saved requests in the evidence trees; feedback prompts in `repairs_v4.py` / `v4_lib.py`. |
| Input manifests | Dataset freeze `64d4b273…`; `final_detection_case_results.csv`. |
| Execution records / raw output | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/reconciled_workflow_evaluation_v1/` (mirror) + `recovered/reconciled_workflow_evaluation_v1/`; `results/final_results/evidence/home_ubuntu/heldout_final_completion_v5/`; audits `heldout_final_scientific_audit_v1/v4`. |
| Scoring | Strict S0 (primary); S1/S2 explanation-aware post-hoc secondary scoring with recorded manual classifications. |
| Validation suites | 77 held-out suites (qualified subset used for feedback). |
| Result tables | `results/final_results/manuscript_tables/heldout_detection_5_7.csv`, `table5_comparative_detection.csv` |
| Reproduction | Mode 1 recomputes counts and F1 (structured and explanation-aware). Mode 2 is paid and was run once on this cohort. |
| External dependencies | OpenRouter, OpenAI, Docker images for feedback, the dataset. |
| Known limitations | **Outcome-informed cohort** (90 pairs selected using observed detector errors; nine replaced); target-informed context profiles; **benchmark-informed feedback** (case selection, test construction and V4 round-2 routing used benchmark labels). Not a blind first-exposure evaluation. See `final_repository_audit/` and `heldout_final_completion_v5/provenance_discrepancy.md`. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
