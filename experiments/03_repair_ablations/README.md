# Repair model selection and information ablations (Table 2B)

Manuscript: Section 5.3, Table 2B.

| Item | Detail |
|---|---|
| Objective | Select the repair model and the repair information condition (R0–R3) on the 49 A3 true-positive implementations. |
| Dataset and cohort | Calibration, 49 vulnerable implementations detected by A3. |
| Conditions and reported values | Models DeepSeek / Qwen / GLM under R3; DeepSeek under R0–R3 (R0 source + detector findings; R1 + application context; R2 + targeted CWE mitigation guidance; R3 both). Joint success (corrected suites): R0 85.71, R1 81.63, R2 83.67, R3 85.71 (R3 selected). |
| Historical runner | Recovered runners in `recovered/runners/` (prepare/execute/recover/evaluate/sensitivity scripts). |
| Model configuration | DeepSeek V4.1 Flash (selected), Qwen3.8 27B batch, GLM-5.3 batch; DeepSeek settings in `configurations/Model Configuration.md`. |
| Prompts | `prompts/repair_prompt.md` (repository prompts) and saved requests under `recovered/formal_repair_ablations_v1/`. |
| Input manifests | `prepared_inputs_v2` in the mirrored evidence; frozen suites `independent_validation_final_v1` and corrected `validation_sensitivity_v2`. |
| Execution records / raw output | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/formal_repair_ablations_v1/` (mirror) + `recovered/formal_repair_ablations_v1/`. |
| Scoring | Behavioral verdicts from recorded qualified suites (syntax, security, functionality; joint = all three). Verdicts are recorded, not re-executed. |
| Validation suites | Frozen primary suites (`independent_validation_final_v1`) and post-hoc corrected suites (`validation_sensitivity_v2`). |
| Result tables | `results/final_results/manuscript_tables/table2b_repair_ablation.csv`, `model_selection.csv` |
| Reproduction | Mode 1 verifies the model-selection counts (frozen 38/39/34 vs corrected 42/41/36 for DeepSeek/Qwen/GLM). Per-case Table 2B recomputation is PARTIAL. |
| External dependencies | Docker images `cwe-behavior-v2:repair-qualified-v2/v3` (SecurityEval suites need the exact image IDs), OpenRouter. |
| Known limitations | **Ranking changed after post-hoc suite correction** (frozen: Qwen 39 > DeepSeek 38; corrected: DeepSeek 42 > Qwen 41). Repair selection and Table 2B rest on the corrected suites. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
