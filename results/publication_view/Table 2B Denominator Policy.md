# Table 2B denominator policy (documentation of recorded scoring; no value changed)

Source code: `experiments/03_repair_ablations/recovered/runners/execute_remaining_repair_ablations_v1.py` (`metrics()`, R0-R2) and `evaluate_validation_sensitivity_v2.py` (R3, DeepSeek). Records: `formal_repair_ablations_v1/remaining_information_ablations_v1/R*/per_variant_results.json` (field `corrected`) and `validation_sensitivity_v2/deepseek/per_variant_results.json`. Cohort: 49 pairs, of which 48 have a qualified suite (`suite_qualified`) and 1 (CWE-611-1) does not.

| Reported metric | Exact numerator | Denominator in the canonical table |
|---|---|---|
| Joint success % | `count(outcome == "SUCCESS")` (full-cohort) | 49 (`full_cohort_success_rate = SUCCESS/49`; a second rate `SUCCESS/48` is stored as `qualified_suite_success_rate`) |
| Security pass % | `sum(suite_qualified AND validation.security == "PASS")` - **qualified suites only** | 49 |
| Functionality pass % | `sum(validation.functionality == "PASS")` - **all 49 cases** | 49 |
| Syntactic validity % | `sum(validation.syntax == "PASS")` | 49 |

Consequence: the security numerator excludes the one unqualified-suite case while the functionality numerator includes it, both over 49. For CWE-611-1 the corrected security and functionality verdicts are both PASS in every condition but its overall outcome is INCONCLUSIVE, so it never counts toward joint success (joint successes equal the qualified-suite successes: 42, 40, 41, 42).

| Condition | Joint (of 49) | Security numerator (qualified only) | Security if all 49 counted | Functionality (all 49) |
|---|---|---|---|---|
| R0 | 42 (85.71%) | 44 (89.80%) | 45 (91.84%) | 44 (89.80%) |
| R1 | 40 (81.63%) | 45 (91.84%) | 46 (93.88%) | 43 (87.76%) |
| R2 | 41 (83.67%) | 43 (87.76%) | 44 (89.80%) | 43 (87.76%) |
| R3 | 42 (85.71%) | 45 (91.84%) | 46 (93.88%) | 45 (91.84%) |

The "if all 49 counted" column is arithmetic on the recorded per-case verdicts (qualified PASS + 1), shown only to expose the policy difference; it is not a reported value. Reproduced by `reproducibility/scripts/verify_offline.py` checks `T2B-R0` ... `T2B-R3`. Manuscript values and recorded results were not altered.
