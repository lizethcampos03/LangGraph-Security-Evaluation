# Detection model selection and information ablations (Table 2A)

Manuscript: Section 5.2, Table 2A.

| Item | Detail |
|---|---|
| Objective | Select the detection model (A0 comparison of DeepSeek V4.1 Flash, Qwen3.8 27B and GLM-5.3; A3 finalist comparison) and measure the detector information ablations A0–A3. |
| Dataset and cohort | Calibration dataset (106 implementations). |
| Conditions and reported values | A0 source code alone; A1 context augmentation; A2 mechanism-guided retrieval augmentation (R1-K30); A3 combined augmentation (context + retrieval) — A3 is the final detection configuration. Final F1 82.98 / 93.07 / 85.11 / 95.15; A3 TP49 TN52 FP1 FN4. Model-selection A0 F1: GLM 86.02, DeepSeek 82.98, Qwen 76.92; A3 DeepSeek and GLM both 95.15 (first-attempt validity 100% vs 84.91%; cost $0.66 vs $3.46). |
| Historical runner | Recovered runners in `recovered/runners/` (prepare_/execute_/reconcile_/evaluate_ scripts for A0, A1/A2, A3 and GLM recovery) plus `evaluate_a1_a2_a3.py`. |
| Model configuration | DeepSeek `deepseek/deepseek-v4.1-flash-1017` (DeepInfra fp8, xhigh reasoning, 65536 tokens, no fallback); GLM `z-ai/glm-5.3:batch` (Together); Qwen `qwen/qwen3.8-27b:batch`. Candidates are model-selection candidates, not production models. |
| Prompts | Saved request files under `recovered/` and the mirrored evidence (`shared_prompt_manifest.json`). |
| Input manifests | Preparation summaries and frozen request manifests in the evidence trees. |
| Execution records / raw output | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/formal_detection_ablations_v1/` (mirror) + `recovered/a0_model_comparison_v1/`, `recovered/remaining_information_ablations_v1/`. |
| Scoring | Structured exact-target scoring (S0); explanation-aware scores are a post-hoc secondary analysis (see `final_explanation_aware_analysis_v1`). Verified offline from per-case classifications. |
| Validation suites | Not applicable. |
| Result tables | `results/final_results/manuscript_tables/table2a_detection_ablation.csv`, `model_selection.csv` |
| Reproduction | Mode 1 recomputes confusion counts and F1. Mode 2 is paid and provider-dependent (batch model IDs may be retired); GLM and Qwen used batch endpoints with recovery steps. |
| External dependencies | OpenRouter API (DeepInfra, Together, batch endpoints), OpenAI embeddings for A2/A3. |
| Known limitations | Stochastic outputs; GLM first-attempt structural validity 84.91% required recovery runs; per-case classifications are derived from parsed responses by the original analysis. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
