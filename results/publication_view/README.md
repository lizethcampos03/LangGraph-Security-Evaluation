# Manuscript-aligned publication view (authoritative result view)

**Use this directory as the authoritative manuscript-aligned view of the result tables.** The original canonical tables under `../final_results/manuscript_tables/` and their provenance are preserved unchanged; where the two differ (held-out CWEs 63 → **65**; Table 6 LangGraph security 37/41 → **38/42**), this view matches the final manuscript and the recorded per-case evidence. Table 2B scoring formulas: [Table 2B Denominator Policy](Table%202B%20Denominator%20Policy.md).


Corrected copies of the two canonical tables that still carried older draft values. The originals in `../final_results/manuscript_tables/` are **unchanged** (their hashes are in `../final_results/SHA256SUMS`).
Only the `manuscript_value` and `status` columns of three rows were changed; `verified_value` columns (from recorded evidence) were not touched.

| Table | Row | Canonical (older draft) | Publication view (final manuscript) | Evidence for the verified value |
|---|---|---|---|---|
| `dataset_configuration.csv` | held-out distinct CWEs | 63 | 65 | held-out manifests: 65 distinct CWEs (Python 23, Go 28, TypeScript 27) |
| `table6_matched_repair.csv` | initial LangGraph security pass | 37 | 38 | per-attempt test records: `expanded_repair_validation_batch_v4/work/repair_v4/final_b64f8a8a0c7f18cb128a8224/attempt1_tests.json` (security PASS) supersedes the V3 label-disclosed record (security FAIL); recomputed by `reproducibility/scripts/verify_offline.py` (REP-T6-LG-initial-tests) |
| `table6_matched_repair.csv` | final LangGraph security pass | 41 | 42 | same case, same V4 record (REP-T6-LG-final-tests: 50/42/41) |

Security-only passes are not joint repair success (joint: Gong 32, initial 35, final 40 of 51). The stale `publication_summary.md` under `gong_executable_repair_comparison_v1/` (security 37/41) is not used and was not regenerated.
**Why the stale values exist:** `gong_executable_repair_comparison_v1/aggregate.py` (which produced `comparison_metrics.json` and `publication_summary.md`) looks up a case's first-attempt tests in the order V2, V3, V4 and therefore picked the superseded V3 record for `final_b64f8a8a0c7f18cb128a8224`, giving 37/41. Using V4 first (the reported repair) gives 38/42. That script and its outputs were not altered; the verifier reproduces both values (REP-T6-LG-stale-aggregate documents 37/41).
Details in `publication_view_changes.csv`.
