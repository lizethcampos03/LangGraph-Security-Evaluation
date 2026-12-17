# Experimental Configuration

Authority: final manuscript (`results/manuscript_reference/`, PDF SHA-256 `5dd800d42bf08ef9b041fb9c3354622afdef263bbe0742d07c25d35ae08800af`) reconciled with the approved artifact inventory
(`repository_finalization/preflight/selected_artifacts.json`). Per-experiment details are in `experiments/*/README.md`.

## Datasets and cohorts
| Name | Definition |
|---|---|
| Calibration | SecurityEval-derived finalized V3: 53 pairs, 106 implementations, 39 CWEs (Python). Status `FROZEN_CONDITIONAL_DEVELOPMENT_RELEASE`; 7 pair-level limitations; 6 suites lack an established vulnerable-side functionality PASS |
| Held-out | MoreFixes-derived: 90 pairs, 180 implementations, 65 CWEs; 30 Python, 30 Go, 30 TypeScript; dataset freeze `64d4b27335df2d734f18e5b44474c9c81753c19f4d8e2be7dde31cd3032048a7` |
| Repair (calibration) | 49 implementations detected as vulnerable under A3 |
| Held-out repair | operational 61; qualified (suite available and qualified) 52; matched comparative cohort 51 (qualified and a Gong repair was generated) |
| Static baselines | CodeQL and Gong 180 implementations; Bandit 60 Python implementations |

## Conditions (see experiment READMEs for runners and evidence)
Retrieval R0–R4 (Table 1); detection A0–A3 and model selection; repair R0–R3 and model selection; calibration validation feedback (A3 → A3+validation; repair 42/49 → 45/49);
repeatability (106 × 5 = 530 attempts); runtime/cost (same attempts); held-out detection (initial, after feedback, explanation-aware); held-out repair; comparative evaluation.

## Scoring policies
- **Structured (S0, primary)**: a vulnerable variant is TP when the exact target CWE is among the reported findings, irrespective of unrelated findings or overall classification; its target-remediated counterpart is TN unless the target CWE is reported (FP).
  Accuracy uses all attempted variants with unresolved counted unsuccessful; precision, recall, F1 and FPR use resolved predictions.
- **Explanation-aware (S1/S2, post-hoc secondary)**: also accepts affirmative target recognition outside structured findings; includes recorded manual classifications (S2 adds 3 accepted cases). Does not replace the primary metric.
- **Repair**: syntax, security and functionality tests are recorded separately; **joint success** requires all three. Security-only passes (e.g. 38/42) are not joint success. Unqualified or inconclusive cases are not counted as success.
- **Comparative repair significance**: exact McNemar over conclusive discordant pairs (PASS vs CONTRADICTORY): initial p = 0.289; final p = 0.0039 (all-discordant sensitivity: 0.549 and 0.039).

## Qualification requirements
A suite is qualified when the vulnerable implementation passes syntax and functionality and fails security, and the target-remediated implementation passes all three
(`exec_lib.qualifies`). Validation registry: 143 pairs, 309 suite versions, 129 active qualified suites (52 calibration, 77 held-out); 286 implementations and 1,076 test units are from the existing documentation verification and are not recounted.

## Scientific limitations (do not omit when citing)
1. **Held-out cohort is outcome-informed**: 90 pairs were selected using observed detector errors, nine were then replaced (post-hoc, target-informed), and context profiles are target-informed. It is not a blind first-exposure evaluation. Several changes happened together, so gains cannot be attributed to a single factor.
2. **Feedback is benchmark-informed**: calibration feedback was applied retrospectively to five known errors; held-out feedback was applied to benchmark-identified errors with qualified suites; tests were written knowing the target CWE; V4 round-2 routing used the target CWE. The model-visible content contained no explicit CWE disclosure (audited), but the reported gains are not prospective autonomous validation. Superseded V1–V3 label-disclosed feedback runs are excluded from reported results.
3. **Repair model selection is sensitive to post-hoc suite correction**: frozen suites DeepSeek 38/49, Qwen 39/49, GLM 34/49; corrected suites 42/49, 41/49, 36/49. The ranking of DeepSeek and Qwen changed.
4. Calibration is a conditional development release; some suites are unqualified; behavioral verdicts and manual classifications were not independently re-executed.
5. Historical runner identities are mostly established by path provenance, not run-time hashes (exceptions: held-out/repeatability runtime hash, Gong runner hash).
6. Provider availability, stochastic outputs, latency and pricing variability; comparative methods ran under different information conditions; the integrated workflow differs from the historical runtime.
7. Three held-out cohort pairs are not in the finalized 131-pair inventory (replacement audit status PROVISIONAL) and the context-profile revision (v3 vs v4/v5) used for the reported run is documented in `results/final_results/evidence/home_ubuntu/heldout_final_completion_v5/provenance_discrepancy.md`; the reported run used v3 profiles.
Repository disclosure does not substitute for disclosure in the manuscript.
