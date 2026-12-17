# Retrieval Configuration (R1-K30)

Frozen record: `source code/assets/retrieval/formal_retrieval_ablations_v1/finalized_retrieval_configuration_v1/frozen_retrieval_configuration.json`
(SHA-256 `f75d53837f16cc87ddbab68ada0750834cac51b2f6ec8e03da12369799c1f2c2`).

| Parameter | Value |
|---|---|
| Configuration ID | `R1-K30` (selected on calibration; mechanism-guided, mean aggregation, no RRF, no balanced selection) |
| Query representation | mechanism-guided; channel `Q1_conceptual`; ≤3 retrieval queries per discovered mechanism (`[:3]` in the code) |
| Embedding model | OpenAI `text-embedding-3-large`, 3072 dimensions, cosine similarity |
| Knowledge index | 578 chunks over 127 CWEs (`cwe_v22_embedded.jsonl`, SHA-256 `7d00dc8ea0b0effce686b4ae9bfc5fb9b7379e5af2d89d0c36e2f3c56bed2061`) |
| CWE similarity aggregation | 0.7 × maximum chunk similarity + 0.3 × mean of top two |
| Candidate admission | union of each query's top-20 (`query_depth` 20) |
| Within-mechanism aggregation | mean similarity over that mechanism's queries |
| Global aggregation | equal-weight mean across mechanisms (equal weighting) |
| Final candidate budget | K = 30 (`glob(...)[:30]`, `multilingual_workflow.py:109`) |
| RRF / balanced selection / reference code | disabled |
| Compact CWE knowledge | `f3_architecture_v1/frozen_retrieval_v1/authoritative_compact_knowledge.json` (SHA-256 `5c7d14870396eade44ccd234f6a4474e49f88b0d56a6236080b35d72daf4371f`, 984 CWE entries) |
| CWE catalog | MITRE CWE v5.0 XML, SHA-256 `47165a9593def89c69b9ef50c34d99ac68db55df8373613e85e9cc9ceecefb1d` (`cwe_catalog.xml`) |

Calibration metrics (106 implementations): R@1 37.74, R@5 74.53, R@10 88.68, R@15 93.40, R@20 95.28, R@30 100.00; MRR@20 0.537.
Historical retrieval ablations (R0–R4, Table 1) are in `experiments/01_retrieval_ablations/`; candidate rankings are in
`results/final_results/evidence/home_ubuntu/retrieval_optimization_v2/formal_retrieval_ablations_v1/offline_ablation_results_v1/candidate_rankings.json`.

## Detector-facing evidence policy
The detector receives the compact CWE knowledge records for the ≤30 candidate CWEs, grouped by mechanism (`make_evidence`, adapted so the evidence budget equals the number of selected CWEs).
**No retrieved reference-code examples are supplied to the final detector** (`reference_code_enabled: false`). Any code-pattern retrieval resources that exist in the research
repository (for example `datasets/Retrieval_dataset/`, excluded from reproduction) are internal development material and are not detector-facing evidence.
The provisional CVE database is not part of the official configuration and is not enabled.

## Asset locations and requirements
| Mode | Required | Location |
|---|---|---|
| Offline ranking verification | per-variant results / rankings | `results/final_results/evidence/.../offline_ablation_results_v1/` |
| Historical retrieval reproduction | saved mechanism embeddings, source embeddings, index | `experiments/01_retrieval_ablations/recovered/`, `source code/assets/external/` |
| Final integrated workflow | index + catalog (hash-checked at start-up), compact knowledge | `source code/assets/` (override with `LGV_EMBEDDING_INDEX`, `LGV_CWE_CATALOG`) |
Query embeddings for new code require OpenAI API calls. No embedding vectors were regenerated during finalization.
