# Calibration behavioral-validation feedback (Table 3)

Manuscript: Section 5.4, Table 3.

| Item | Detail |
|---|---|
| Objective | Measure retrospective behavioral-validation feedback on calibration detection errors and on repair. |
| Dataset and cohort | Calibration (106 implementations; 49 repairs; 53 exact-target remediation). |
| Conditions and reported values | Five known detection errors fed back; four corrected: final TP52 TN53 FP0 FN1, F1 99.05. Matched repair 42/49 → 45/49; exact-target remediation yield 42/53 → 48/53. |
| Historical runner | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/integrated_validation_ablation_v1/` (mirror; contains the execution logs and scripts used). |
| Model configuration | DeepSeek V4.1 Flash (detector and repair). |
| Prompts | Feedback instructions are embedded in the experiment scripts; the integrated equivalent is `source code/workflow/validation/feedback_controller.py`. |
| Input manifests | Detection error audit and suite coverage files in the evidence tree. |
| Execution records / raw output | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/integrated_validation_ablation_v1/`. |
| Scoring | Strict S0 scoring; behavioral verdicts as recorded. |
| Validation suites | Calibration suites (52 active; six without an established vulnerable-side functionality PASS). |
| Result tables | `results/final_results/manuscript_tables/table3_validation_feedback.csv` |
| Reproduction | Mode 1 recomputes A3+validation counts. Mode 2 needs the exact Docker images and paid inference. |
| External dependencies | Docker images, OpenRouter. |
| Known limitations | **Benchmark-informed.** Feedback was applied retrospectively to five known errors; tests were built knowing the target CWE. This is not prospective autonomous validation. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
