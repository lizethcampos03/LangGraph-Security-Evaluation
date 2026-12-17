# Held-out repair (Section 5.8, Table 6)

Manuscript: Section 5.8, Table 6.

| Item | Detail |
|---|---|
| Objective | Evaluate repair on the held-out cohort and compare with Gong RQ3 on the matched cohort. |
| Dataset and cohort | Operational cohort 61; qualified cohort 52; matched comparative cohort 51. |
| Conditions and reported values | 41 operational successful repairs (41/52 on the qualified cohort). Matched joint: Gong 32, initial 35, final 40; security 35/38/42; functionality 40/37/41; syntax 48/50/50. |
| Historical runner | Candidate generation `recovered/` (`matched_repair_v5`, `recovered_tp_repairs_v1`); validation rounds in the mirrored V2/V3/V4 batches (`expanded_repair_validation_batch_v2/v3/v4`). |
| Model configuration | DeepSeek V4.1 Flash R3 repair; Gong baseline DeepSeek (see `tools/Gong et al/`). |
| Prompts | `prompts/repair_prompt.md`; feedback text in `repairs_v4.py`. |
| Input manifests | `final_repair_case_results.csv`, `matched_repair_results.csv`. |
| Execution records / raw output | `results/final_results/evidence/home_ubuntu/expanded_repair_validation_batch_v2|v3|v4/`, `results/final_results/evidence/home_ubuntu/gong_executable_repair_comparison_v1/`, `recovered/matched_repair_v5/` (782 files), `recovered/recovered_tp_repairs_v1/` (138). |
| Scoring | Behavioral joint success (syntax + security + functionality). McNemar exact test over conclusive discordant pairs (initial p=0.289, final p=0.0039). |
| Validation suites | 52 qualified suites; all ACTIVE in the registry with matching hashes. |
| Result tables | `results/final_results/manuscript_tables/table6_matched_repair.csv`, `repair_5_8.csv` (see the corrected publication view in `results/publication_view/`) |
| Reproduction | Mode 1 recomputes joint counts, McNemar tests and the LangGraph per-test counts from per-attempt records (V4 precedence). Mode 2 requires the Docker images and paid inference. |
| External dependencies | Docker images (five operational images), registry suites, OpenRouter. |
| Known limitations | Final results include benchmark-informed feedback; security-only passes (38/42) are not joint success; `publication_summary.md` and `comparison_metrics.json` still carry the stale 37/41 security values (V3 record precedence; the V4 record for `final_b64f8a8a0c7f18cb128a8224` supersedes it) and the canonical Table 6 CSV has 37/41 in its manuscript column; see `results/publication_view/`. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
