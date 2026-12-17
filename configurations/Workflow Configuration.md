# Workflow Configuration (frozen final integrated implementation)

Identity: `source code/` is byte-identical to the 706 tracked files of Git tag `final-langgraph-workflow-complete-validation-system`
(commit `dd67ec5383384acaa28044f61c60841f43df3f81`), verified during finalization (706/706 files identical; bundle `source code/langgraph_workflow.bundle`
verifies and records complete history). Behavior below was read from the source, not inferred from the manuscript figure.

The manuscript's Figure 1 (`results/paper_results/figures/Figure1_manuscript_extracted.png`) is a **conceptual** diagram (8 stages with two
decision diamonds). The implemented graph has the nodes below; differences are noted explicitly.

## Graph (LangGraph `StateGraph`, state `{data: dict}`)
Defined in `source code/workflow/multilingual_workflow.py:138-162` (`Runtime.graph`) and `source code/workflow/validation/nodes.py:12-105` (`wire`).
Every node is wrapped by `node()` (`multilingual_workflow.py:143-146`), which merges the returned dict into `data` and appends `{stage, seconds}` to `data['trace']`.

| # | Node | Responsibility | Source |
|---|---|---|---|
| 1 | `input` | Rejects empty source or non-dict profile (`ValueError`) | multilingual_workflow.py:147 |
| 2 | `preprocess` | Sanitizes and cleans the deployment context profile; builds the stage-1 (mechanism) request; asserts no CWE identifiers leak into the context | :148-150, `stage1_body` :95 |
| 3 | `mechanism_discovery` | Model call producing security mechanisms and up to retrieval queries; structurally validated | :151 |
| 4 | `retrieval` | Embeds ≤3 queries per mechanism, ranks CWE knowledge, selects ≤30 candidates (R1-K30) | :152-154, `rank` :102 |
| 5 | `detection` | Builds the A3 detector request (source, context, mechanisms, compact CWE evidence); model call; findings extracted from `supported` classifications with role `preferred`/`additional` | :155-157, `detector_body` :110, `findings` :114 |
| 6 | `detection_validation` | Looks up a qualified behavioral suite; executes it (or replays recorded observations); compares with findings in the suite's scope; sets `detection_status` | nodes.py:16-25 |
| 7 | `detection_feedback` | Sends the previous response and sanitized test observations back to the detection model; replaces `detection`/`findings` | nodes.py:27-39 |
| 8 | `repair` | Builds an R3 repair request (source, supported findings, context, exact CWE guidance) and calls the repair model | nodes.py:51-53, `repair_body` multilingual_workflow.py:121 |
| 9 | `repair_validation` | Runs the qualified suite on the repaired code; verdict PASS / CONTRADICTORY / INCONCLUSIVE / UNVALIDATED | nodes.py:55-60 |
| 10 | `repair_feedback` | Appends sanitized observations from all previous repair attempts and requests a new repair | nodes.py:62-70 |
| 11 | `output` | Builds `report` (detection and repair status, added/removed CWEs, requires_review) | nodes.py:72-95 |

## Routing
```
START → input → preprocess → mechanism_discovery → retrieval → detection → detection_validation
detection_validation: status == RETRY                      → detection_feedback
                      otherwise, findings non-empty         → repair
                      otherwise                             → output            (nodes.py:41-44)
detection_feedback:   detection_inference_error set         → repair if findings else output
                      otherwise                             → detection_validation (nodes.py:46-49)
repair → repair_validation
repair_validation:    repair_retry                          → repair_feedback; else → output (nodes.py:103)
repair_feedback:      repair_inference_error set            → output; else → repair_validation (nodes.py:104)
output → END
```
Consequences verified in the code:
- **Detection validation is reached even when the detector returns no findings** (the edge `detection → detection_validation` is unconditional;
  `evaluate_source` is called with an empty CWE list). A security-test failure with no in-scope finding yields `CONTRADICTORY` and triggers feedback.
- There is no graph path from repair back to detection, and no separate "repair approved?" node: the decision diamonds in Figure 1 are realized by
  the conditional edges above.
- A repair is generated whenever the final findings are non-empty, including after `RETRY_EXHAUSTED` or `INCONCLUSIVE` detection validation.

## Attempt limits
- `MAX_ADDITIONAL_ATTEMPTS = 2` (`validation/feedback_controller.py:6`).
- Detection: status is `RETRY` while the number of completed feedback rounds is < 2, then `RETRY_EXHAUSTED` — up to **2 additional** detection attempts (3 total). `should_retry` is true for `CONTRADICTORY`, `REFUTED`, `NEW_CANDIDATE`, and for `INCONCLUSIVE` only when `resolvable_by_inference` is true (an observed security assertion failure with nothing in scope reported).
- Repair: retry only when the verdict is `CONTRADICTORY` (any test FAIL) and `n <= 2` — up to **2 additional** repair attempts (3 total).
- Structural retries: repair calls are retried up to 3 times on schema validation failure (`run_workflow.py:15-23`). Mechanism, detection and detection-feedback calls use `transport.chat`, which has **no** structural retry; a failed assertion (provider not DeepInfra, finish reason ≠ stop, missing reasoning, invalid JSON/schema) raises.

## Failure handling
- Exceptions in `mechanism_discovery`, `retrieval`, `detection` and `repair` propagate and abort the run (no checkpointing).
- Exceptions in `detection_feedback` are caught: `detection_status = INFERENCE_ERROR`, previous findings are kept, and routing continues to repair/output.
- Exceptions in `repair_feedback` are caught: `repair_inference_error` set; the report status is `UNRESOLVED_INFERENCE_ERROR`.
- Transport (`run_a3_partitioned_v3.py:api`) freezes each request, reuses a saved `raw.json`, and refuses to resubmit if a prior `intent.json` exists without a response.

## Validation availability and outcomes
A suite applies only if language, exact source (SHA-256, CRLF-normalized) and exact deployment-context hash match a registry entry (`registry.py:35-46`);
otherwise detection validation is `NOT_AVAILABLE` (reported as `UNAVAILABLE` with a reason) and repair is `UNVALIDATED`.
Modes: `operational` (executes suites), `replay` (recorded observations for detection only; cannot validate new code), `off`.
Report repair statuses: `VALIDATED`, `NOT_GENERATED`, `UNVALIDATED_NO_APPLICABLE_SUITE`, `UNRESOLVED_INCONCLUSIVE`, `UNRESOLVED_FAILED_<TESTS>`, `UNRESOLVED_INFERENCE_ERROR`.
`requires_review` is true for unresolved detection (`RETRY_EXHAUSTED`, `INFERENCE_ERROR`, `INCONCLUSIVE`) or any repair status other than `VALIDATED`/`NOT_GENERATED`.

## How findings change (and do not)
- Feedback inference is performed by the **detection model** (DeepSeek V4.1 Flash) or **repair model**, not by code. Code never adds or removes CWE findings.
  Behavioral observations are evidence only; the prompt tells the model not to accept or reject a CWE solely from a pass/fail.
- A suite's scope CWE disputes only findings with exactly that CWE (`detection_status`, `registry.py:15-27`). Findings for other CWEs are preserved unchanged and
  recorded; unresolved outcomes are reported (`initial_cwes`, `final_cwes`, `added_cwes`, `removed_cwes`, `unresolved`).
- The scope CWE is recorded in the report but is never sent to a model (`registry.py:72`); only sanitized observations are (`validation/observations.py`, which also scrubs
  CWE identifiers, pair identifiers and label words).

## Historical benchmark-informed validation vs operational validation
Historical feedback experiments selected cases and (for V4 round 2) routed using benchmark labels, with tests written knowing the target CWE.
The integrated `operational` mode selects suites by source/context hash and decides retries from test outcomes only, but the **suites themselves are benchmark-informed**
and exist only for the 129 qualified benchmark sources. The integration is a proof of concept, not a validator for unseen code, and has not been evaluated for detection or repair effectiveness.

## Out of scope
The discontinued chain (multi-vulnerability) extension is not part of the supported architecture.
