# Comparative evaluation (Tables 5 and 6)

Manuscript: Section 5.7–5.8, Tables 5–6.

| Item | Detail |
|---|---|
| Objective | Compare the workflow with the adapted Gong baseline, Bandit and CodeQL on the same held-out cohort. |
| Dataset and cohort | Held-out dataset: Gong and CodeQL on 180 implementations; Bandit on the 60 Python implementations; repair on 51 matched. |
| Conditions and reported values | F1: LangGraph 74.70, Gong 77.49, Bandit 22.22, CodeQL 4.49. See [tools/](../../tools/README.md). |
| Historical runner | `tools/Gong et al/scripts/`, `tools/CodeQL/scripts/`, `tools/Bandit/scripts/` (copies) and originals under `09_comparative_evaluation/*/recovered/runners/`. |
| Model configuration | Gong: DeepSeek V4.1 Flash; Bandit 1.9.4; CodeQL 2.27.4 (python 1.9.0, javascript 2.5.0, go 1.6.14). |
| Prompts | Gong prompts are in the saved requests of the Gong evidence. |
| Input manifests | Baseline inventory `baseline_inventory.json`. |
| Execution records / raw output | `09_comparative_evaluation/gong/recovered/`, `gong_repair/recovered/`, `static_scanners/recovered/` (13,201 files; CodeQL databases excluded). |
| Scoring | Exact target-CWE scoring per tool; unresolved scans recorded. |
| Validation suites | As experiment 08 for Gong repair. |
| Result tables | `table5_comparative_detection.csv`, `table6_matched_repair.csv` |
| Reproduction | Mode 1 only for repair counts and F1 recorded values; scanner/Gong reproduction is Mode 2 (CodeQL CLI acquisition, paid Gong inference). |
| External dependencies | CodeQL CLI (restricted), Bandit, OpenRouter. |
| Known limitations | Different information conditions; reused Gong results (162/180); the older 18-implementation Bandit results and the Claude-based Gong baseline are superseded. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
