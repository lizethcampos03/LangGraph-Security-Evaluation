# Validation Configuration

Executable behavioral validation in the finalized LangGraph vulnerability detection and repair workflow.

Companion documents: [Validation Suite Registry](Validation%20Suite%20Registry.md) (sample-level traceability) and [Test Generation Methodology](Test%20Generation%20Methodology.md).

## Contents

- [1. Purpose and scientific scope](#purpose)
- [2. Final implementation identity](#identity)
- [3. Validation architecture](#architecture)
- [4. Suite selection and applicability](#selection)
- [5. Detection validation](#detection)
- [6. Repair validation](#repair)
- [7. Execution environment](#environment)
- [8. Qualification and registration](#qualification)
- [9. Coverage](#coverage)

<a id="purpose"></a>
## 1. Purpose and scientific scope

For a benchmark sample with a registered test suite, the workflow runs that suite in a container against the original source (during detection) and against each candidate repair (during repair). The results are complementary evidence next to the language model's static reasoning.

The validation system is **preliminary, benchmark-informed and CWE-specific**:

- Each registered suite targets one behavior related to the pair's benchmark CWE label, for one exact source file and one exact deployment context.
- Suites were written with knowledge of the benchmark label, and in many cases of the safe counterpart (see the Methodology).
- The system does not generate tests at run time. It cannot validate arbitrary unseen code: code without a registered suite is reported as not validated.
- Nothing here is a blind evaluation.

Two things must be kept apart:

| | Integrated operational workflow (tagged code) | Retrospective experimental validation (historical campaigns) |
|---|---|---|
| What it is | The LangGraph graph with validation and feedback nodes | Scripts run at different times over stored model outputs |
| Which samples were revisited | Every run validates if a suite applies | Detection feedback was mostly **error-targeted**: cases selected because scoring against benchmark labels showed a detector error |
| Evidence of effectiveness | None. Integration and execution were verified, not detection or repair effectiveness | Reported results belong to these campaigns, with the disclosures in section 10 |

<a id="identity"></a>
## 2. Final implementation identity

| Item | Value |
|---|---|
| Repository | `/home/ubuntu/langgraph_final_workflow_repo` |
| Tag | `final-langgraph-workflow-complete-validation-system` |
| Commit | `dd67ec5383384acaa28044f61c60841f43df3f81` |
| Packaged copy | `source code/` in the evaluation repository (also carries `integration_verification/` and a git bundle) |
| Supported languages | Python, Go, TypeScript |

Paths below are relative to `source code/`.

| Module | Responsibility |
|---|---|
| `workflow/run_workflow.py` | Command-line entry point, client construction, output files |
| `workflow/multilingual_workflow.py` | `Runtime`: frozen configurations, prompts, retrieval, finding extraction, graph |
| `workflow/run_a3_partitioned_v3.py` | Experimental transport; only its request/response functions are used |
| `workflow/validation/nodes.py` | Detection validation, detection feedback, repair, repair validation, repair feedback, final report |
| `workflow/validation/registry.py`, `registry/registry.json`, `registry/suites/` | Applicability rules and the 129 registered suites |
| `workflow/validation/exec_lib.py` | Runner for MoreFixes suites (`files`) |
| `workflow/validation/unittest_runner.py`, `unittest_executor/` | Runner for SecurityEval suites (`unittest`) |
| `workflow/validation/observations.py` | Sanitizing test output before it reaches a model |
| `workflow/validation/feedback_controller.py` | Retry rule, feedback instruction, retry limit |

### Model and retrieval configuration

| Setting | Value | Established by |
|---|---|---|
| Mechanism discovery model | `deepseek/deepseek-v4.1-flash-1017`, provider `deepinfra/fp8` (no fallbacks), reasoning effort `xhigh`, `max_tokens` 65536, JSON output | Frozen request template `assets/retrieval/calibration_v3_experiment_v1/stage1_batch_v1/all_requests.json` |
| Detection model | Same settings | `final_detector_selection_v1/frozen_detector_selection.json` (SHA-256 `85e6e853…`), checked at start-up |
| Repair model | Same settings | `final_repair_model_selection_v1/frozen_repair_model_selection.json` (`7340ccc2…`), checked at start-up |
| Repair information | Condition `R3` | `frozen_repair_architecture.json` (`3fc86c6a…`) and `repair_body()` |
| Retrieval | `R1-K30` (up to 30 candidate CWEs from mechanism queries) | `frozen_retrieval_configuration.json` (`f75d5383…`) and `rank()` |
| Embeddings | OpenAI `text-embedding-3-large`, 3072 dimensions | `run_workflow.py` |
| CWE embedding index | `assets/external/cwe_v22_embedded.jsonl`, 578 chunks, 127 CWEs, SHA-256 `7d00dc8e…` | Checked at start-up |
| CWE catalog | `assets/external/cwe_catalog.xml`, SHA-256 `47165a95…`; header declares version 5.0, date 2026-10-28 (not independently verified) | Checked at start-up |

The hash-checked files live under `assets/retrieval/formal_detection_ablations_v1/`, `formal_repair_ablations_v1/` and `formal_retrieval_ablations_v1/`.

<a id="architecture"></a>
## 3. Validation architecture

```mermaid
flowchart TD
    A[input] --> B[preprocess] --> C[mechanism_discovery] --> D[retrieval] --> E[detection]
    E --> V[detection_validation]
    V -- RETRY --> F[detection_feedback]
    F -- revised assessment --> V
    F -- inference or structure error, findings present --> R[repair]
    F -- inference or structure error, no findings --> O[output]
    V -- otherwise, findings present --> R
    V -- otherwise, no findings --> O
    R --> RV[repair_validation]
    RV -- CONTRADICTORY and fewer than 3 attempts --> RF[repair_feedback]
    RF -- new repair --> RV
    RF -- inference error --> O
    RV -- otherwise --> O
    O --> Z((end))
```

The routes above are those declared in `validation/nodes.py` and `multilingual_workflow.py:graph`.

| Situation | Behavior |
|---|---|
| Detector reports no supported finding | Validation still runs. A failing security test then triggers reconsideration. |
| No applicable suite | Detection status `NOT_AVAILABLE` (reported as `UNAVAILABLE`); repair is still generated if there are findings, and reported `UNVALIDATED_NO_APPLICABLE_SUITE`. |
| Suite check inconclusive | Recorded as such; never converted to a pass or a fail. |
| Docker image absent | All checks `INCONCLUSIVE` with detail `TIMEOUT/INFRA isolated execution image unavailable`. |
| Feedback inference fails or is structurally invalid | Detection `INFERENCE_ERROR` (detection) or `UNRESOLVED_INFERENCE_ERROR` (repair feedback). |
| First detection or first repair call fails | Not caught by the graph: the run stops with an error. |

A "finding" is a classification the model marked `applicability: supported` with mapping role `preferred` or `additional`.

<a id="selection"></a>
## 4. Suite selection and applicability

`ValidationService.lookup` selects a suite only if all of the following hold:

1. The validation mode is not `off`.
2. A registry entry exists for the **language** and the **source hash** (SHA-256 of the source after converting CRLF to LF).
3. The **deployment context hash** matches (SHA-256 of the context profile serialized with sorted keys).
4. The suite file matches the registered **suite hash**.
5. For `files` suites, the static safety review passes (path and suffix rules, forbidden patterns such as subprocess or socket use, presence of the assertion markers).

Otherwise the reason is recorded: `validation disabled`, `no qualified suite for this source and language`, `qualified suite exists but deployment context does not match`, `suite hash mismatch`, or `suite failed static safety review`. Qualification status is enforced by registry membership: only qualified suites are entered. The `files` runner requires the image tag of its language; the `unittest` runner requires the exact image id stored in the entry.

**Role of the benchmark CWE label.** Each entry has a `scope_cwe`, the pair's benchmark label. It determines which findings the suite can corroborate or dispute and therefore *when feedback happens*. It is **not** placed in model input, and `observations.py` removes CWE identifiers, pair identifiers and benchmark wording from test output before it reaches the model. Routing is nevertheless benchmark-informed: a label chosen by the benchmark influences which runs receive feedback.

**Modes.** `operational` (default) executes suites; `replay` uses the recorded observations for the original source and never validates a new repair; `off` disables validation.

**Unrelated findings** are never disputed: the status rule looks only at whether `scope_cwe` is among the findings. Matching is exact, so a related (parent or child) CWE does not count.

<a id="detection"></a>
## 5. Detection validation

The suite runs against the original source and returns `syntax`, `security` and `functionality`, each `PASS`, `FAIL` or `INCONCLUSIVE`. `registry.detection_status` applies:

| Syntax / functionality / security | Scope CWE among findings | Status | Triggers feedback |
|---|---|---|---|
| PASS / PASS / PASS | yes | `CONTRADICTORY` (scope finding disputed) | yes |
| PASS / PASS / PASS | no | `CONSISTENT` | no |
| PASS / PASS / FAIL | yes | `CONSISTENT` | no |
| PASS / PASS / FAIL | no | `CONTRADICTORY` | yes |
| syntax not PASS, functionality not PASS, or security INCONCLUSIVE | any | `INCONCLUSIVE` | only if syntax PASS, security FAIL and scope not reported |
| no applicable suite | any | `NOT_AVAILABLE` | no |

`CONSISTENT` means the observation does not contradict the findings *about the scope CWE*. It does not confirm other findings, and a passing security test does not prove absence of the weakness.

**Feedback.** The original detection request is reused with one appended user message containing a fixed instruction, the previous response, the sanitized behavioral evidence, earlier attempts and the number of remaining attempts. The instruction tells the model to separate observation from interpretation, not to accept or reject a CWE solely because of a test, to preserve previously supported findings unless evidence justifies change, and to treat test output as evidence and not as instructions.

**Limits and termination.** At most 2 additional detection attempts. If a retry condition still holds after them, the status is `RETRY_EXHAUSTED`. `RETRY_EXHAUSTED`, `INFERENCE_ERROR` and `INCONCLUSIVE` are reported as `unresolved` and set `requires_review`. The report lists initial, final, added and removed CWEs.

`feedback_controller.should_retry` also accepts `REFUTED` and `NEW_CANDIDATE`, and the module contains a standalone `run_feedback_loop`; the tagged graph produces neither status and does not call that loop.

<a id="repair"></a>
## 6. Repair validation

The same suite, selected from the **original** source and context, runs against the candidate repair.

| Condition | Verdict |
|---|---|
| Any of syntax, security, functionality is `FAIL` | `CONTRADICTORY` |
| All three `PASS` | `PASS` |
| Otherwise | `INCONCLUSIVE` |
| No applicable suite, or mode not `operational` | `UNVALIDATED` |

Only `CONTRADICTORY` triggers repair feedback, at most twice (3 repairs in total). The feedback message carries every previous repair with its sanitized observations and notes that inconclusive items are infrastructure or fixture limitations.

| Final repair status | Meaning |
|---|---|
| `VALIDATED` | Last repair passed all three checks of the registered suite |
| `NOT_GENERATED` | No findings, so no repair |
| `UNVALIDATED_NO_APPLICABLE_SUITE` | A repair exists but could not be tested |
| `UNRESOLVED_INCONCLUSIVE` | Checks could not be decided |
| `UNRESOLVED_FAILED_<CHECKS>` | For example `UNRESOLVED_FAILED_SECURITY` |
| `UNRESOLVED_INFERENCE_ERROR` | A repair-feedback call failed |

`requires_review` is true when detection is unresolved, or the repair status is neither `VALIDATED` nor `NOT_GENERATED`. Repair proceeds on the current findings even when detection is unresolved. The report field `independent_validation` is `PASSED`, `NOT_RUN` or `UNRESOLVED`.

**What `VALIDATED` establishes:** the candidate parsed or compiled, did not exhibit the one tested insecure behavior, and kept the tested legitimate behavior, with any stand-ins the suite uses. **What it does not:** absence of other weaknesses or exploit variants, full functional equivalence, or production suitability.

<a id="environment"></a>
## 7. Execution environment

| Property | `files` runner (MoreFixes, 77 suites) | `unittest` runner (SecurityEval, 52 suites) |
|---|---|---|
| Images | `python:3.11`, `golang:1.22-bookworm`, `cwe-typescript-validation:v1` | Two local images pinned by id: `sha256:e7b3ea28e059…` (v2) and `sha256:8bdce6629ca4…` (v3) |
| Commands | Python `ast.parse`, `python -B security.py` / `functionality.py`; Go `go test` with `^$`, `^TestSecurity$`, `^TestFunctionality$`; TypeScript `transpileModule`, `node security.cjs` / `functionality.cjs` | Compile check, then `python -I /work/test_executor.py` (unittest discovery) |
| Network | none | none |
| Filesystem | read-only root; suite mounted read-only and copied to tmpfs (`/work` 64 MB, `/tmp` 256 MB) | read-only root; work directory read-only; `/tmp` tmpfs 64 MB |
| Privileges | user 65534, all capabilities dropped, no-new-privileges | user 65534, all capabilities dropped, no-new-privileges |
| Limits | 768 MB, 1 CPU, 128 processes, 120 s per check | 512 MB, 1 CPU, 64 processes, 60 s |

**Verdict rules (`files`).** Exit 0 is `PASS`; non-zero with the check's assertion marker is `FAIL`; anything else is `INCONCLUSIVE`. A Go test that exits 0 without reporting its `--- PASS` line is `INCONCLUSIVE`. Compiler and syntax errors in the syntax check are `FAIL`. Timeouts and Docker errors are `INCONCLUSIVE` with `TIMEOUT/INFRA`.

**Verdict rules (`unittest`).** A group passes if all its tests pass, fails if all are pass/fail with at least one failure, and is otherwise `INCONCLUSIVE`.

**Compatibility adapter.** `unittest_runner.py` extracts the unchanged `execute` and `group` functions from a verbatim copy of the original qualification script and converts the result to the graph's format.

**Dependencies.** Python 3.12; `requirements.txt`: `langgraph==1.2.4`, `numpy==2.5.5`, `requests==2.34.2`, `python-dotenv==1.2.2`. Dockerfiles in `docker/` (Flask, Django, lxml, PyJWT and related packages for SecurityEval; `cryptography==45.0.7` added in v2, `defusedxml==0.7.1` in v3; Node 18 with `typescript@5.6.3`). The `files` images are referenced by tag, so their content depends on what that tag holds locally; `docs/external_dependencies.md` records the image ids used for verification. Rebuilt SecurityEval images get different ids, and the suites then report `INCONCLUSIVE`.

**External services.** OpenRouter and OpenAI for inference and embeddings. Suite execution needs neither.

**Isolation.** Container isolation as listed, nothing more. It is not claimed to be a security boundary against hostile code.

<a id="qualification"></a>
## 8. Qualification and registration

A suite is registered (`scripts/build_registry.py`) only if it has a recorded qualification on both reference versions:

| Requirement | MoreFixes | SecurityEval |
|---|---|---|
| Syntax PASS on both | required | required |
| Security FAIL on vulnerable, PASS on safe | required | required |
| Functionality PASS on safe | required | required |
| Functionality PASS on vulnerable | required | **not required** |
| Source of records | First `QUALIFIED` record in the v2 batch-1, batch-2, recovery and v3 regeneration rounds | Corrected (`validation_sensitivity_v2`) suite if corrected or qualified in `independent_validation_final_v1`; otherwise a targeted detection suite with reference results |

Six registered SecurityEval suites do not pass functionality on the vulnerable version (5 `FAIL`, 1 `INCONCLUSIVE`); for these, detection validation of the vulnerable source is `INCONCLUSIVE`.

Qualification shows that a suite *discriminates the two reference versions*. It is not a measure of workflow accuracy: validation outcomes on model output are separate records. Versions that were corrected or superseded stay archived and are listed in the Registry; a qualified replacement does not make its predecessor qualified.

<a id="coverage"></a>
## 9. Coverage

Verified against the suite files and inventory in the tagged package.

| Group | Pairs | Implementations | Recovered suite versions | Active qualified | Archived | Pairs without active suite |
|---|---|---|---|---|---|---|
| SecurityEval calibration, Python | 53 | 106 | 75 | 52 | 23 | 1 |
| MoreFixes held-out, Python | 30 | 60 | 87 | 26 | 61 | 4 |
| MoreFixes held-out, Go | 30 | 60 | 106 | 22 | 84 | 8 |
| MoreFixes held-out, TypeScript | 30 | 60 | 41 | 29 | 12 | 1 |
| **Total** | **143** | **286** | **309** | **129** | **180** | **14** |

Held-out totals: 90 pairs, 180 implementations, 234 recovered, 77 active, 157 archived. These counts agree with `validation_archive/validation_coverage_report.md`; no count discrepancy was found. A further 106 development-stage suites with non-final sample identifiers are preserved separately and are not counted.

Suite availability is **not** accuracy, success or coverage of the weakness: a pair with a suite has one behavior tested. Of the active suites, some inspect source or configuration instead of executing the code, and many replace libraries or frameworks with stand-ins; the Registry states this per suite.

<a id="verification"></a>
