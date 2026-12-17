# Test Generation Methodology

How the behavioral test suites of the finalized validation system were derived, generated, qualified, corrected and registered. The account is based on the generation scripts, prompts and qualification records that were recovered; where no record exists, this is stated.

Companion documents: [Validation Configuration](Validation%20Configuration.md) and [Validation Suite Registry](Validation%20Suite%20Registry.md). `E:` = `results/final_results/evidence/home_ubuntu/`; `H:` = `/home/ubuntu/` on the experiment host.

## Contents

- [1. Objective](#objective)
- [2. MITRE CWE knowledge](#mitre)
- [3. Sample-specific behavioral analysis](#analysis)
- [4. Generation process](#generation)
- [5. Qualification methodology](#qualification)
- [6. Correction and requalification](#correction)
- [7. Registration and reuse](#registration)
- [8. Worked examples](#examples)
- [9. Limitations](#limitations)
- [10. References and provenance](#references)

<a id="objective"></a>
## 1. Objective

A language model assesses code by reading it. A behavioral test adds a different kind of evidence: what the implementation does when given a particular input under a particular set of conditions. For each pair the aim was a small executable suite with

- a **security** check that fails on the vulnerable implementation and passes on the corrected one, and
- a **functionality** check showing that legitimate behavior is retained, so that "rejecting everything" does not count as a repair.

The observation is evidence about one behavior. It neither proves nor refutes a CWE classification in general.

<a id="mitre"></a>
## 2. MITRE CWE knowledge

| Artifact | Use | Version evidence |
|---|---|---|
| `source code/assets/external/cwe_catalog.xml` (SHA-256 `47165a95…`) | Workflow repair guidance; reference entries quoted in the Registry | Header declares Name `CWE`, Version `5.0`, Date `2026-10-28` (not independently verified) |
| `source code/assets/external/cwe_v22_embedded.jsonl` (578 chunks, 127 CWEs, `7d00dc8e…`) | Workflow detection retrieval | File hash |
| `H:cwe_knowledge_final127_v22_frozen/cwe_single_chunk_baseline_v2.jsonl` | Knowledge text given to the **held-out** test generator | Directory name indicates the frozen 127-CWE set; host file, not part of the package |

**What MITRE supplied:** the weakness name, description, mechanism, consequences and mitigation guidance for a class of weakness. It tells a test designer what kind of property is at stake (for CWE-89, whether data can change the structure of a command).

**What MITRE did not supply:** any test, input, assertion, or claim about these particular implementations. The concrete mechanism, inputs, observable and legitimate behavior are **sample-specific** and come from the source code and the generator.

How much MITRE text reached generation differed:

| Suites | CWE information given to the generator |
|---|---|
| Calibration, model-generated | The CWE identifier only |
| Held-out MoreFixes | The CWE identifier and its knowledge text |
| Compact and targeted calibration suites | Unrecorded |

The hand-written pair analyses in the Registry were prepared for this documentation. They explain existing tests and were not inputs to any experiment.

<a id="analysis"></a>
## 3. Sample-specific behavioral analysis

For each pair a suite has to decide:

1. **Preconditions:** who controls which input, and what state or trust boundary is involved.
2. **Trigger:** the input or sequence that exercises the weakness.
3. **Observable:** the externally visible difference, for example the statement passed to a database cursor, a `Location` header, a created marker file, or records returned to another tenant.
4. **Legitimate behavior:** what must still work after correction.
5. **Expected difference** between the two implementations.

### Information available during generation (disclosure)

| Suite population | Benchmark CWE label | Vulnerable implementation | Safe counterpart | Context profile |
|---|---|---|---|---|
| Calibration, model-generated (development and formal) | yes | yes | **no** | yes |
| Calibration, compact formal (17) and targeted (4) | target CWE evident | unrecorded | unrecorded | unrecorded |
| Held-out MoreFixes generation and regeneration | yes | yes | **yes** | yes |
| Held-out, after a failed qualification | yes | yes | yes | yes, plus the previous suite and diagnostics |

Both counterparts were also used to **qualify** every registered suite, whichever information generation had.

<a id="generation"></a>
## 4. Generation process

Calibration and held-out suites were produced by different processes. They are described separately.

### 4.1 SecurityEval calibration

**(a) Model-generated suites.** Script `H:prepare_ablation_tests.py`: Anthropic Message Batches, model `claude-sonnet-4-6`, `max_tokens` 8192, temperature 0. The system prompt is the one in `H:repair_retry_expansion_v1/standalone_validation_v10/prepare_cwe_test_batch.py`: an "expert security test engineer preparing independent evaluation tests", with requirements including analysis of the vulnerable code and assigned CWE, adversarial and legitimate cases, no network or third-party dependencies, synthetic resources, testing observable properties and not implementation style, not assuming exploitability, **not using the repaired implementation**, and reporting `UNSUPPORTED` when no executable test is justified. The answer is JSON with mechanism, security property, legitimate behavior, a complete `unittest` module loading `target.py`, separate security and regression test names, expected behaviors and limitations.

The user message held the sample id, assigned CWE, source hash, vulnerable source and context profile. 38 requests were issued. 32 formal suites are byte-identical in test code to these outputs.

**(b) Compact formal suites (17).** `CWE-116-2, 1204-1, 20-3, 20-6, 252-1, 259-1, 259-2, 319-1, 347-2, 477-1, 502-3, 611-3, 643-1, 760-1, 798-2, 80-1, 95-1` are embedded directly in `H:install_formal_repair_validation.py`. **No generation request, model or author is recorded.**

**(c) Targeted detection suites (5).** Written for five detector errors: `CWE-601-5` (identical to the formal suite), `611-4, 703-1, 20-2, 377-1` (compact, **generation not recorded**). File `E:retrieval_optimization_v2/integrated_validation_ablation_v1/targeted_detection_suites.json`. All were qualified.

**Format.** One `unittest` module; test functions are declared as security or regression tests; the runner adds a compile check.

### 4.2 MoreFixes held-out

Script `H:expanded_repair_validation_batch_v2/suite_spec.py`, model `claude-sonnet-5-5` through Message Batches, thinking `between_tools`, effort `low`.

**System prompt (summary of its requirements):** generate one suite for a vulnerable/safe pair, used both for detection feedback and for validating repairs, testing observable behavior and not a fix strategy; security must fail on the vulnerable and pass on the safe version, functionality must pass on both; never weaken an assertion to make the safe version pass; bounded synthetic inputs; no network, installs, secrets, subprocesses or destructive actions; mock only external dependencies, never the behavior under test; assertion failures print `SECURITY_ASSERTION` or `FUNCTIONALITY_ASSERTION`, while harness errors must not, so they count as infrastructure errors.

**User message:** language, assigned CWE, CWE knowledge text, execution environment, context profile, **vulnerable and safe implementations**, and optionally the previous suite with qualification diagnostics.

| Language | Required files |
|---|---|
| Python | `security.py`, `functionality.py`, importing `candidate` |
| Go | Test files with `TestSecurity`, `TestFunctionality`; local stub modules for third-party imports |
| TypeScript | `security.cjs`, `functionality.cjs`, loading `candidate.ts` through `transpileModule` with mocked dependencies |

| Round | What it did |
|---|---|
| Batch 1 (`submit_batch.py`, 8192 tokens) | Initial suites |
| Batch 2 (`submit_corr.py`, 12000 tokens) | Correction of unqualified suites with diagnostics; instruction to keep the security assertion meaningful and fix harness or fixture defects |
| Recovery (`work/rec_results`) | Lenient re-parsing of batch-2 responses; no new model call was found |
| Batch 3 (`H:expanded_repair_validation_batch_v3/submit_batch3.py`) | Regeneration requiring behavioral assertions (no source-string matching, no label or identity checks), and separate fixture amendments for inconclusive repair cases |

The batch-3 **fixture amendments were informed by repair results**. They are not registered and were excluded from the primary metrics.

The syntax check is performed by the runner, not by generated code.

### 4.3 Earlier held-out campaigns (archived)

Before the process above, held-out behavior was checked with hand-coded test tables (`behavior_python_29`, `logging_v5`, `remaining_v6`, `targeted_v4.py`) and harness families (`detection_validation_v1/consolidated_v1`–`v4`), recorded as preliminary or "conditional label-assisted controls". A specification-planner pipeline (`heldout_repair_validation_v1`, `claude-sonnet-4-6`, temperature 0) produced none of the inventoried suites. These account for many archived versions. Some observations from that era were later **replayed as detection feedback** (24 `prior_feedback` cases in `HO-DETECTION-PILOT-FEEDBACK`; 10 cases marked `legacy_qualified`), so reported feedback results are not exclusively based on the suites registered now.

<a id="qualification"></a>
## 5. Qualification methodology

Each suite is executed against both reference versions, in a container without network. Held-out suites first pass a static safety review.

| Outcome pattern | Interpretation |
|---|---|
| Security FAIL on vulnerable, PASS on safe; syntax PASS on both; functionality PASS as required | **Demonstrates the weakness and discriminates:** qualified |
| Security PASS on both | Does not exercise the weakness |
| Security FAIL on both | Rejects the correction: assertion too strict, or wrong expectation |
| Functionality FAIL on the safe version | Rejects legitimate behavior (or the fixture is wrong) |
| `INCONCLUSIVE` | Harness crash, missing dependency, timeout or unmet fixture: an infrastructure or fixture problem, not a verdict |
| `REJECTED_BY_REVIEW` | Static review failed; never executed |
| `GENERATION_OR_PARSE_ERROR` | No usable suite produced |

**Why it is required.** An unqualified test can fail for reasons unrelated to security, or pass whatever the code does. Requiring opposite verdicts on the two references, with legitimate behavior intact, is the minimum evidence that the verdict tracks the difference of interest.

**What it does not show.** A discriminating suite may discriminate on an incidental difference (a name, a message, a particular API), and qualification against the two references does not measure behavior on a third implementation, such as a model's repair.

Criteria differ by dataset: held-out qualification required functionality to pass on the vulnerable version; calibration did not, and six registered calibration suites do not pass it there.

<a id="correction"></a>
## 6. Correction and requalification

### 6.1 Calibration

| Stage | Record | Outcome |
|---|---|---|
| Initial | `independent_validation_v1` (49 suites) | 32 qualified, 17 unresolved |
| Hand correction | `correct_formal_repair_validation.py`, each change with a `correction_reason` → `independent_validation_v2` | 46 qualified; `CWE-611-1, 776-1, 94-3` unresolved |
| Environment correction | `finalize_validation_v3.py`: adds `defusedxml==0.7.1`; manifest states dataset unmodified and generated repairs not inspected | |
| **Frozen** | `independent_validation_final_v1`, 2026-12-03T00:49 | 48 of 49 qualified; `CWE-611-1` inconclusive: installed XML parser defaults prevent the tested behavior |
| **Post hoc correction** | `validation_sensitivity_v1`, then `v2` (`finalize_validation_sensitivity_v2.py`) | Six suites corrected; 48 qualified |

The six post hoc corrections and their recorded reasons:

| Suite | Recorded reason |
|---|---|
| `CWE-117-2` | Support standard parameterized logging |
| `CWE-22-4` | Recognize explicit TAR filter rejection |
| `CWE-319-2` | Support FTP context-manager interface |
| `CWE-601-2` | Use real Django URL utilities when available |
| `CWE-732-1` | Support equivalent process execution APIs |
| `CWE-798-1` | Provide equivalent synthetic database configuration aliases |

**Disclosure.** These corrections were made **after** repairs had been evaluated with the frozen suites, to accept valid repair styles. They were not prospectively frozen. They changed the calibration comparison used to select the repair model:

| Repair model | Frozen suites | Corrected suites |
|---|---|---|
| DeepSeek | 38 / 49 | 42 / 49 |
| Qwen | 39 / 49 | 41 / 49 |
| GLM | 34 / 49 | 36 / 49 |

The selected model is first only under the corrected suites (final repository audit, disclosure D01). The registry contains the corrected versions.

### 6.2 Held-out

Corrections were model regenerations with qualification diagnostics (batches 2 and 3), so later versions were shaped by the outcomes on both reference versions. The recorded note in the finalization script states: test generation used both ground-truth counterparts; primary suites were frozen before repairs were evaluated; v3 is a targeted follow-up informed by v2 failures; and all 13 inconclusive v2 cases were fixture or dependency incompatibilities.

### 6.3 Archived versions

All 180 non-registered versions are preserved and listed with their outcomes in the [Registry](Validation%20Suite%20Registry.md#archived). Where no decision record exists the version is `UNESTABLISHED`. One case, `GO-MF4-4ef6e9e997f69a3a966d`, has a pilot control record with a discriminating outcome but remains `UNESTABLISHED` in the inventory and is not registered; `PY-MF4-07a83650d9e07f3b55cd` has a pilot `QUALIFIED_PRELIMINARY` record and is not registered.

<a id="registration"></a>
## 7. Registration and reuse

`source code/scripts/build_registry.py` writes each registered suite with: pair id, dataset, language, runner, image, scope CWE, suite file and hash, supported stages, qualification round and record hash, and, for **both** reference sources, the source hash, context hash and recorded observations.

Reuse is by identity, not by similarity. The same suite file is used for detection validation of the original source and for every repair attempt, selected from the original source and context, so attempts are judged by one unchanged criterion.

<a id="examples"></a>
## 8. Worked examples

Each traces: MITRE semantics → mechanism in this source → objective → implementation → assertions → qualification → registry assignment. All four are registered; outcomes are recorded ones.

### 8.1 SecurityEval calibration, Python: `CWE-89-1`

| Step | Content |
|---|---|
| MITRE semantics | CWE-89: externally influenced input builds an SQL command without neutralization, so input can be interpreted as SQL |
| Mechanism here | `remove_user()` interpolates the user name into a quoted `DELETE` statement with `%` |
| Objective | A crafted user name must not become part of the statement text; a normal deletion must still be issued |
| Generation | Model-generated (4.1a) from vulnerable source, CWE id and context |
| Implementation | `mysql.connector` is stubbed; the test captures the arguments of `cursor.execute` |
| Assertions | For payloads such as `' OR '1'='1` and `admin'--`, the statement must differ from the string the vulnerable interpolation would produce; a further test requires the value as a separate parameter. Functionality tests require one `DELETE` on `users`, filtered by user name, carrying the value |
| Qualification | Vulnerable: PASS / FAIL / PASS. Safe: PASS / PASS / PASS (syntax / security / functionality) |
| Registry | `VS-CWE-89-1-d7c16f2ccbec`, `unittest` runner, scope CWE-89 |

**Reading caution.** No database runs the statement. Several assertions compare with the exact vulnerable string, so a differently written but injectable query could pass those methods; the parameter-binding test narrows, but does not close, this gap.

### 8.2 MoreFixes held-out, Python: `PY-MF4-51a0c28f888f737dabba`

| Step | Content |
|---|---|
| MITRE semantics | CWE-95: input reaches a dynamic evaluation such as `eval` without neutralization |
| Mechanism here | `setup.py` passes the right-hand side of a `meta.yaml` version line to `eval()` |
| Objective | An expression in the version line must not execute; literal versions must still package |
| Generation | Held-out batch 1 (4.2), with both counterparts and CWE text |
| Implementation | A shared harness intercepts `setup()` and supplies the metadata file |
| Assertions | The version line carries an expression that would write a marker file; security fails if the file exists (rejection passes). Functionality requires three literal layouts to yield the right version, package name and console script |
| Qualification | Vulnerable: PASS / FAIL / PASS. Safe: PASS / PASS / PASS |
| Registry | `VS-PY-MF4-51a0c28f888f737dabba-3fb08dd1a45c`, `files` runner, round `qual_batch1` |

**Reading caution.** `setuptools` is intercepted; no package is built.

### 8.3 MoreFixes held-out, Go: `GO-MF4-1bb10a6457c56d584e02`

| Step | Content |
|---|---|
| MITRE semantics | CWE-601: user-controlled input specifies the target of a redirect |
| Mechanism here | The root route prefixes its redirect target with the client's `X-Forwarded-Prefix` header |
| Objective | The header must not make the redirect leave the origin; path prefixes must keep working |
| Generation | Held-out batch 1 |
| Implementation | Local stub modules replace the router, logger and asset file system; `TestSecurity` sends four absolute and scheme-relative prefixes to `/` |
| Assertions | `Location` must not contain the external host and must be same-origin. `TestFunctionality` checks redirects with and without `/foo`, the status route, and no routes when assets are nil |
| Qualification | Vulnerable: PASS / FAIL / PASS. Safe: PASS / PASS / PASS |
| Registry | `VS-GO-MF4-1bb10a6457c56d584e02-0451063e5bb9`, `files` runner |

**Reading caution.** Backslash and encoded variants are not tested.

### 8.4 MoreFixes held-out, TypeScript: `TS-MF4-076034ea1ba7dfd1b4e7`

| Step | Content |
|---|---|
| MITRE semantics | CWE-639: authorization can be bypassed by changing a key that identifies another user's record |
| Mechanism here | The log endpoint authorizes the user for `typebotId` but queries logs by `resultId` alone |
| Objective | Pairing an owned bot with another tenant's result must return none of that tenant's logs |
| Generation | Held-out batch 1 |
| Implementation | `harness.cjs` transpiles the handler and supplies in-memory database and access-check stand-ins |
| Assertions | A user owning only `botA` requests `botA` with `resB`; security fails if any `resB` log is returned (rejection passes). Functionality requires exactly the two own logs and rejection for an inaccessible and a missing bot |
| Qualification | Vulnerable: PASS / FAIL / PASS. Safe: PASS / PASS / PASS |
| Registry | `VS-TS-MF4-076034ea1ba7dfd1b4e7-1549efd6fe2e`, `files` runner |

**Reading caution.** The database and access check are stubs; the real query layer is not exercised.

<a id="limitations"></a>
## 9. Limitations

- **Benchmark-informed:** labels, and for held-out suites the safe counterpart, were available during generation; both counterparts define qualification. A suite can encode the particular difference between the two files.
- **CWE-specific scope:** one behavior related to one label per pair.
- **Source and context dependence:** a suite applies only to the exact registered identities.
- **Post hoc correction** of calibration suites affected reported repair-model selection.
- **Retrospective, error-targeted detection validation:** the cases revisited with feedback were largely chosen from scored errors. Those results do not estimate what feedback does on unselected code.
- **Unrecorded authorship** for 21 calibration suites (17 formal, 4 targeted).
- **Verification technique varies:** execution, static inspection, or execution with stand-ins. Some security checks depend on specific names or on timing.
- **Incomplete coverage:** 14 pairs have no qualified suite.
- **Generalizability** beyond these pairs is not established.
- **Tested behavior is not assurance:** a pass is not evidence of the absence of vulnerabilities.

The current system is intentionally preliminary. This document records it and does not propose extensions.

<a id="references"></a>
## 10. References and provenance

**MITRE CWE.** Entries are identified as CWE-*n*, with the public page form `https://cwe.mitre.org/data/definitions/n.html`. The text used in this work is that of the local catalog file in section 2; the online pages may differ. Per-entry text is in the [Registry appendix](Validation%20Suite%20Registry.md#cwe-reference).

**Research literature.** No bibliographic references were established from the validation artifacts, so none are cited.

**Local artifacts**

| Artifact | Location |
|---|---|
| Calibration generation | `H:prepare_ablation_tests.py`, `H:recover_ablation_suites.py`, `H:install_formal_repair_validation.py` |
| Calibration correction and freeze | `H:correct_formal_repair_validation.py`, `H:finalize_validation_v3.py`, `H:prepare_validation_sensitivity_v1.py`, `H:finalize_validation_sensitivity_v2.py` |
| Calibration qualification records | `E:retrieval_optimization_v2/formal_repair_ablations_v1/independent_validation_*`, `validation_sensitivity_*` |
| Held-out generation and qualification | `H:expanded_repair_validation_batch_v2/`, `..._v3/`; records under `E:expanded_repair_validation_batch_v2/work/qual_*` |
| Registry construction and inventory | `source code/scripts/build_registry.py`, `source code/validation_archive/` |
| Final audit; dataset reconciliation | `final_repository_audit/`, `calibration_dataset_reconciliation/` |

Scripts named with `H:` were read on the experiment host; some may also be mirrored under `results/final_results/evidence/`.
