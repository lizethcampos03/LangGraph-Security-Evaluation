# Retrieval ablations (Table 1)

Manuscript: Section 5.1, Table 1.

| Item | Detail |
|---|---|
| Objective | Compare five retrieval conditions (R0 source-conditioned baseline; R1 mechanism-guided + mean aggregation; R2 +balanced selection; R3 mechanism-guided + RRF; R4 RRF + balanced selection) by exact-label recall (R@5/10/20/30) and MRR@20 against the benchmark target CWE, and freeze the selected configuration R1-K30. |
| Dataset and cohort | Calibration dataset (53 pairs, 106 implementations). |
| Conditions and reported values | Five retrieval conditions over the same 106 implementations; selected R1 with candidate budget K=30 (R@5 74.53, R@10 88.68, MRR@20 0.537, R@20 95.28, R@30 100). |
| Historical runner | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/formal_retrieval_ablations_v1/run_retrieval_ablations.py` and `generate_source_embeddings.py` (mirrored, hash-identical to the originals); mechanism discovery `recovered/runners/mechanism_discovery.py`. |
| Model configuration | Mechanism discovery uses the DeepSeek V4.1 Flash settings (see `configurations/Model Configuration.md`); embeddings are OpenAI `text-embedding-3-large`, 3072 dimensions. |
| Prompts | Saved stage-1 mechanism requests in `recovered/calibration_v3_experiment_v1/stage1_batch_v1/`. |
| Input manifests | `recovered/calibration_v3_experiment_v1/` (stage-1/2 requests, finalized queries), `formal_retrieval_ablations_v1/source_embeddings_v1/` (saved source embeddings), knowledge index `source code/assets/external/cwe_v22_embedded.jsonl` (SHA-256 `7d00dc8e…`). |
| Execution records / raw output | `results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/formal_retrieval_ablations_v1/offline_ablation_results_v1/` (`per_variant_results.csv`, `candidate_rankings.json`, `configuration_metrics.json`, `evaluation_summary.json`). |
| Scoring | Exact target-CWE label hit within the top-K candidates; MRR over the first 20. Recomputed offline by `reproducibility/scripts/verify_offline.py` (checks T1-*). |
| Validation suites | Not applicable. |
| Result tables | `results/final_results/manuscript_tables/table1_retrieval.csv` |
| Reproduction | Mode 1: verify rankings from saved per-variant results (no network). Mode 2: re-ranking from the saved mechanism and source embeddings is offline in principle; regenerating embeddings requires OpenAI access and is not done by default. |
| External dependencies | Embedding index (bundled), saved embedding batches (recovered), OpenAI API only for regeneration. |
| Known limitations | Exact-label recall only (no credit for related CWEs). The downstream retrieval-budget ablation was never executed and is not reported. |

Historical runners are preserved byte-for-byte and contain absolute paths from the original machine; do not edit them. Use the path-remapping
adapter described in [Reproducing the Paper Results](../../reproducibility/Reproducing%20the%20Paper%20Results.md). The `recovered/` directory holds
artifacts that previously existed only outside this repository (see `repository_finalization/artifact_provenance.csv`); it complements, and does not replace,
the evidence mirror under `results/final_results/evidence/`.
