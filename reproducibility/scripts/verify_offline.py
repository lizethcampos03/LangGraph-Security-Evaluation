#!/usr/bin/env python3
"""MODE 1 - offline historical result verification.

Recomputes manuscript metrics from preserved per-case records. It never contacts a model provider,
never generates embeddings, never runs tests or scanners, and never modifies evidence.
Run with --help for options. Exit status 1 if any check FAILs, 2 on configuration errors.
Statuses: PASS (recomputed value equals checkpoint), FAIL (differs), PARTIAL (only recorded aggregates or
derived classifications available), BLOCKED (inputs missing)."""
import argparse, csv, json, math, sys, time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
EV_REL = "results/final_results/evidence/home_ubuntu"

def conf(counts, resolved_only=True):
    tp, tn, fp, fn = (counts.get(k, 0) for k in ("TP", "TN", "FP", "FN"))
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return dict(TP=tp, TN=tn, FP=fp, FN=fn, unresolved=counts.get("UNRES", counts.get("UNRESOLVED", 0)),
                precision=p, recall=r, f1=f1, accuracy=(tp + tn) / (tp + tn + fp + fn) if tp + tn + fp + fn else 0.0)

def mcnemar_exact(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)

class Report:
    def __init__(self): self.rows = []
    def add(self, cid, section, description, computed, expected, status=None, note="", basis=""):
        if status is None:
            status = "PASS" if computed == expected else "FAIL"
        self.rows.append(dict(id=cid, section=section, description=description, computed=computed,
                              checkpoint=expected, status=status, basis=basis, note=note))

def rd(p):
    with open(p, newline="") as f: return list(csv.DictReader(f))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo-root", default=str(ROOT), help="repository root (default: inferred from this script)")
    ap.add_argument("--out", help="output directory (default: reproducibility/outputs/run_<timestamp>)")
    ap.add_argument("--config", action="store_true", help="print resolved configuration and exit")
    ap.add_argument("--dry-run", action="store_true", help="check that inputs exist, compute nothing")
    a = ap.parse_args()
    root = Path(a.repo_root).resolve(); ev = root / EV_REL
    out = Path(a.out) if a.out else root / "reproducibility/outputs" / ("run_" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
    inputs = {
        "retrieval": ev / "retrieval_optimization_v2/formal_retrieval_ablations_v1/offline_ablation_results_v1/per_variant_results.csv",
        "table1": root / "results/final_results/manuscript_tables/table1_retrieval.csv",
        "classif": ev / "final_explanation_aware_analysis_v1/classifications_all.csv",
        "heldout": ev / "heldout_final_completion_v5/final/final_detection_case_results.csv",
        "heldout_repair": ev / "heldout_final_completion_v5/final/final_repair_case_results.csv",
        "matched": ev / "gong_executable_repair_comparison_v1/matched_repair_results.csv",
        "matched_metrics": ev / "gong_executable_repair_comparison_v1/comparison_metrics.json",
        "repeat": ev / "retrieval_optimization_v2/formal_workflow_repeatability_v2/formal_analysis_finalization_v1/per_execution_results.json",
        "repeat_metrics": ev / "retrieval_optimization_v2/formal_workflow_repeatability_v2/formal_analysis_finalization_v1/final_repeatability_metrics.json",
        "registry": root / "reproducibility/configurations/evaluation_registry.json",
        "repair_frozen": ev / "retrieval_optimization_v2/formal_repair_ablations_v1/final_repair_model_selection_v1/frozen_repair_model_selection.json",
        "repair_corrected": ev / "retrieval_optimization_v2/formal_repair_ablations_v1/validation_sensitivity_v2/final_comparison.json",
    }
    if a.config:
        print(json.dumps({"repo_root": str(root), "output": str(out), "inputs": {k: str(v) for k, v in inputs.items()}}, indent=1)); return 0
    missing = {k: str(v) for k, v in inputs.items() if not v.exists()}
    if a.dry_run:
        print(json.dumps({"inputs_present": len(inputs) - len(missing), "missing": missing, "would_write": str(out)}, indent=1))
        return 2 if missing else 0
    if missing:
        print("Missing inputs (is this the full repository?):", json.dumps(missing, indent=1), file=sys.stderr); return 2
    R = Report()

    # --- Table 1: retrieval (per-implementation target ranks, exact CWE label)
    rows = rd(inputs["retrieval"]); t1 = rd(inputs["table1"])
    canon = {}
    for r in t1:
        try: canon[r["metric"]] = float(r["verified_value"])
        except ValueError: pass
    prefix = {"R0": "Source-conditioned", "R1": "MG+Mean", "R2": "MG+Mean+BS", "R3": "MG+RRF", "R4": "MG+RRF+BS"}
    for cfg in sorted({r["configuration"] for r in rows}):
        rs = [r for r in rows if r["configuration"] == cfg]; n = len(rs)
        vals = {
            "R@5": 100 * sum(r["hit_at5"] == "True" for r in rs) / n, "R@10": 100 * sum(r["hit_at10"] == "True" for r in rs) / n,
            "R@20": 100 * sum(r["hit_at20"] == "True" for r in rs) / n, "R@30": 100 * sum(r["hit_at30"] == "True" for r in rs) / n,
            "MRR@20": sum(float(r["reciprocal_rank_at20"]) for r in rs) / n}
        for m, v in vals.items():
            key = f"{prefix.get(cfg, cfg)} {m}"
            if key in canon:
                tol = 0.0006 if m == "MRR@20" else 0.0051
                ok = abs(round(v, 3 if m == "MRR@20" else 2) - canon[key]) <= tol or abs(v - canon[key]) < 0.0051
                R.add(f"T1-{cfg}-{m}", "5.1 / Table 1", f"{cfg} {m} (n={n})", round(v, 4), canon[key], "PASS" if ok else "FAIL",
                      basis="recomputed from per-implementation hit flags and reciprocal ranks")
            else:
                R.add(f"T1-{cfg}-{m}", "5.1 / Table 1", f"{cfg} {m} (n={n})", round(v, 4), None, "PARTIAL", note="no canonical row with this label mapping")
    # selected R1-K30 checkpoints against the manuscript text
    r1 = [r for r in rows if r["configuration"] == "R1"]
    for m, col, exp in (("R@5", "hit_at5", 74.53), ("R@10", "hit_at10", 88.68), ("R@20", "hit_at20", 95.28), ("R@30", "hit_at30", 100.0)):
        v = 100 * sum(r[col] == "True" for r in r1) / len(r1)
        R.add(f"T1-R1K30-{m}-manuscript", "5.1", f"selected R1-K30 {m} vs manuscript", round(v, 2), exp)
    R.add("T1-R1K30-MRR20-manuscript", "5.1", "selected R1-K30 MRR@20 vs manuscript", round(sum(float(r["reciprocal_rank_at20"]) for r in r1) / len(r1), 3), 0.537)

    # --- Detection: calibration A0-A3 (+ validation) from per-case classifications
    cl = rd(inputs["classif"])
    cal_expect = {"A0": (39, 51, 2, 14, 82.98), "A1": (47, 52, 1, 6, 93.07), "A2": (40, 52, 1, 13, 85.11), "A3": (49, 52, 1, 4, 95.15), "A3+validation": (52, 53, 0, 1, 99.05)}
    for cond, (tp, tn, fp, fn, f1) in cal_expect.items():
        c = conf(Counter(r["S0"] for r in cl if r["cohort"] == "calibration" and r["condition"] == cond))
        R.add(f"DET-CAL-{cond}-counts", "5.2/5.4", f"{cond} strict (S0) TP/TN/FP/FN", [c["TP"], c["TN"], c["FP"], c["FN"]], [tp, tn, fp, fn],
              basis="per-case S0 classifications (derived from parsed responses by the original analysis; not re-derived here)")
        R.add(f"DET-CAL-{cond}-F1", "5.2/5.4", f"{cond} F1 %", round(100 * c["f1"], 2), f1)
    # --- Held-out detection
    ho = rd(inputs["heldout"])
    for label, col, exp in (("initial", "historical", (57, 72, 15, 32, 4, 70.81)), ("final", "final", (61, 72, 15, 28, 4, 73.94))):
        c = conf(Counter(r[col] for r in ho))
        R.add(f"DET-HO-{label}", "5.7", f"held-out structured {label} TP/TN/FP/FN/unresolved", [c["TP"], c["TN"], c["FP"], c["FN"], c["unresolved"]], list(exp[:5]),
              basis="final_detection_case_results.csv")
        R.add(f"DET-HO-{label}-F1", "5.7", f"held-out structured {label} F1 %", round(100 * c["f1"], 2), exp[5],
              note="precision=TP/(TP+FP), recall=TP/(TP+FN) over resolved cases; unresolved excluded from these two ratios")
    for label, cond, exp in (("initial", "autonomous", (58, 72, 15, 31, 4, 71.60)), ("final", "V5", (62, 72, 15, 27, 4, 74.70))):
        c = conf(Counter(r["S2"] for r in cl if r["cohort"] == "heldout" and r["condition"] == cond))
        R.add(f"DET-HO-EXPL-{label}", "5.7", f"held-out explanation-aware (S2) {label} counts", [c["TP"], c["TN"], c["FP"], c["FN"], c["unresolved"]], list(exp[:5]),
              basis="per-case S2 classifications incl. recorded manual adjudication (not re-adjudicated)", note="post-hoc secondary scoring")
        R.add(f"DET-HO-EXPL-{label}-F1", "5.7", f"held-out explanation-aware {label} F1 %", round(100 * c["f1"], 2), exp[5])
    # --- Repeatability
    per = json.load(open(inputs["repeat"])); rm = json.load(open(inputs["repeat_metrics"]))
    comp = [r for r in per if r["execution_status"] == "COMPLETE"]
    cn = Counter(r["outcome"] for r in per if r.get("detection_resolved"))
    R.add("RPT-attempts", "5.5", "attempted / completed", [len(per), len(comp)], [530, 528])
    R.add("RPT-counts", "5.5", "TP/TN/FP/FN over resolved attempts", [cn["TP"], cn["TN"], cn["FP"], cn["FN"]], [242, 257, 8, 21])
    R.add("RPT-latency", "5.6", "mean elapsed seconds, completed attempts", round(sum(r["elapsed_seconds"] for r in comp) / len(comp), 2), 184.78)
    R.add("RPT-recorded-aggregates", "5.5", "recorded aggregate counts equal per-case recomputation",
          [rm["detection"][k] for k in ("TP", "TN", "FP", "FN")], [cn["TP"], cn["TN"], cn["FP"], cn["FN"]])
    exe = inputs["repeat"].parents[1] / "production_execution_v1/executions"
    tot = rep = 0.0; nruns = 0
    for d in sorted(exe.iterdir()):
        nruns += 1
        for f in d.glob("**/raw.json"):
            c = (json.load(open(f)).get("usage") or {}).get("cost") or 0
            tot += c; rep += c if f.parent.name.startswith("repair") else 0
    R.add("RPT-cost", "5.6", "total LLM cost over 530 attempt directories (provider-reported usage.cost; excludes embeddings)", round(tot, 4), 4.8372)
    R.add("RPT-cost-per-attempt", "5.6", "mean LLM cost per attempt", round(tot / nruns, 5), 0.00913)
    R.add("RPT-repair-cost", "5.6", "repair LLM cost", round(rep, 4), 0.6907)
    # --- Held-out repair + matched comparison
    hr = rd(inputs["heldout_repair"]); n_pass = sum(r["final_repair_verdict"] == "PASS" for r in hr)
    R.add("REP-HO-operational", "5.8", "operational cohort size / successful repairs", [len(hr), n_pass], [61, 41])
    m = [r for r in rd(inputs["matched"]) if r["qualified"] == "True" and r["gong_outcome"] != "NO_REPAIR_GENERATED"]
    R.add("REP-HO-matched-n", "5.8/Table 6", "matched comparative cohort", len(m), 51)
    qual = [r for r in rd(inputs["matched"]) if r["qualified"] == "True"]
    R.add("REP-HO-qualified", "5.8", "qualified cohort / final successes", [len(qual), sum(r["lg_final_outcome"] == "PASS" for r in qual)], [52, 41])
    g = sum(r["gong_outcome"] == "PASS" for r in m); i = sum(r["lg_first_outcome"] == "PASS" for r in m); f = sum(r["lg_final_outcome"] == "PASS" for r in m)
    R.add("REP-T6-joint", "Table 6", "joint success Gong/initial/final", [g, i, f], [32, 35, 40])
    R.add("REP-T6-gong-tests", "Table 6", "Gong syntax/security/functionality passes", [sum(r[c] == "PASS" for r in m) for c in ("gong_syntax", "gong_security", "gong_functionality")], [48, 35, 40])
    # LangGraph per-test counts from per-attempt test records. Precedence V4 > V3 > V2 for the first attempt: the V3 records are the
    # superseded label-disclosed attempts; the stale aggregate (comparison_metrics.json / publication_summary.md) used V2 > V3 > V4 and gives 37/41.
    evd = inputs["matched"].parent.parent
    cohort = {r["id"]: r for r in json.load(open(inputs["matched"].parent / "cohort.json"))}
    V2, V3, V4 = (evd / "expanded_repair_validation_batch_v2/work/repair_val", evd / "expanded_repair_validation_batch_v3/work/repair_val3", evd / "expanded_repair_validation_batch_v4/work/repair_v4")
    def tests(i, final, order):
        r = cohort[i]; seq = [x for x in r["langgraph_attempt_verdicts"].split(";") if x]
        allpass = [dict(test=t, status="PASS") for t in ("syntax", "security", "functionality")]
        def tl(p):
            x = json.load(open(p)); return x if isinstance(x, list) else x.get("tests")
        if not seq: return None
        if final and len(seq) > 1:
            if r["langgraph_final"] == "PASS": return allpass
            q = V2 / i / "second.json"; return tl(q) if q.exists() else None
        for base, fn in order:
            q = base / i / fn
            if q.exists(): return tl(q)
        return allpass if seq[0] == "PASS" else None
    ids = [r["implementation_id"] for r in m]
    def count(order, final):
        c = Counter()
        for i in ids:
            t = tests(i, final, order)
            if t:
                for x in t:
                    if x["status"] == "PASS": c[x["test"]] += 1
        return [c["syntax"], c["security"], c["functionality"]]
    v4o = [(V4, "attempt1_tests.json"), (V3, "attempt1_tests.json"), (V2, "first.json")]; oldo = [(V2, "first.json"), (V3, "attempt1_tests.json"), (V4, "attempt1_tests.json")]
    R.add("REP-T6-LG-initial-tests", "Table 6", "initial LangGraph syntax/security/functionality passes (V4 > V3 > V2 per-attempt records)", count(v4o, False), [50, 38, 37],
          basis="per-case attempt test records in expanded_repair_validation_batch_v2/v3/v4; V4 records are the reported repairs", note="security-only passes; not joint success")
    R.add("REP-T6-LG-final-tests", "Table 6", "final LangGraph syntax/security/functionality passes (V4 > V3 > V2)", count(v4o, True), [50, 42, 41], basis="same")
    R.add("REP-T6-LG-stale-aggregate", "Table 6", "stale aggregate precedence V2 > V3 > V4 (initial; final) - documents the superseded 37/41", [count(oldo, False)[1], count(oldo, True)[1]], [37, 41],
          basis="reproduces comparison_metrics.json / publication_summary.md; superseded by V4 records", note="expected to differ from the manuscript; informational")
    for name, col, exp in (("initial", "lg_first_outcome", 0.2891), ("final", "lg_final_outcome", 0.0039)):
        # recorded policy: exact McNemar over conclusive discordant pairs (PASS vs CONTRADICTORY); INCONCLUSIVE/NO_REPAIR excluded
        b = sum(1 for r in m if r["gong_outcome"] == "CONTRADICTORY" and r[col] == "PASS")
        c = sum(1 for r in m if r["gong_outcome"] == "PASS" and r[col] == "CONTRADICTORY")
        p = mcnemar_exact(b, c)
        R.add(f"REP-T6-mcnemar-{name}", "5.8", f"exact McNemar {name} LangGraph vs Gong, conclusive discordant pairs ({b} LangGraph-only / {c} Gong-only)", round(p, 4), exp,
              "PASS" if abs(p - exp) < 0.0006 else "FAIL", basis="matches the recorded policy in comparison_metrics.json (conclusive_discordant)")
        b2 = sum(1 for r in m if r["gong_outcome"] != "PASS" and r[col] == "PASS"); c2 = sum(1 for r in m if r["gong_outcome"] == "PASS" and r[col] != "PASS")
        R.add(f"REP-T6-mcnemar-{name}-all", "5.8", f"sensitivity: McNemar over all discordant pairs ({b2}/{c2}); not the manuscript policy", round(mcnemar_exact(b2, c2), 4),
              0.5488 if name == "initial" else 0.0386, "PASS" if abs(mcnemar_exact(b2, c2) - (0.5488 if name == "initial" else 0.0386)) < 0.0006 else "FAIL", basis="recorded mcnemar_exact_p_all_discordant (matched cohort)")
    # --- Repair model selection
    fr = json.load(open(inputs["repair_frozen"]))["primary_results"]; co = json.load(open(inputs["repair_corrected"]))["models"]
    R.add("REP-SEL-frozen", "5.3", "frozen-suite validated successes DeepSeek/Qwen/GLM", [fr[k]["validated_successes"] for k in ("deepseek", "qwen", "glm")], [38, 39, 34])
    R.add("REP-SEL-corrected", "5.3", "corrected-suite validated successes DeepSeek/Qwen/GLM", [co[k]["validated_successes"] for k in ("deepseek", "qwen", "glm")], [42, 41, 36])
    # --- Table 2B per-case (corrected suites; R3 from the sensitivity re-evaluation)
    rb = inputs["repair_frozen"].parents[1]
    exp2b = {"R0": (42, 44, 44), "R1": (40, 45, 43), "R2": (41, 43, 43), "R3": (42, 45, 45)}
    for k, pth, fld in (("R0", "remaining_information_ablations_v1/R0", "corrected"), ("R1", "remaining_information_ablations_v1/R1", "corrected"), ("R2", "remaining_information_ablations_v1/R2", "corrected"), ("R3", "validation_sensitivity_v2/deepseek", None)):
        dd = json.load(open(rb / pth / "per_variant_results.json")); g = (lambda y: (y[fld] if fld else y) or {})
        joint = sum(g(y).get("outcome") == "SUCCESS" for y in dd)
        sec_q = sum(1 for y in dd if y["suite_qualified"] and g(y).get("validation", {}).get("security") == "PASS")
        func = sum(1 for y in dd if g(y).get("validation", {}).get("functionality") == "PASS")
        R.add(f"T2B-{k}", "5.3 / Table 2B", f"{k} corrected-suite joint / security (qualified suites only) / functionality (all 49)", [joint, sec_q, func], list(exp2b[k]),
              basis="per_variant_results.json", note="canonical table counts security over the 48 qualified suites but functionality over all 49 while using denominator 49 for both (mixed policy, disclosed)")
    # --- Registry
    reg = json.load(open(inputs["registry"]))["suites"]
    R.add("REG-active", "4.4", "active suites total / SecurityEval / MoreFixes", [len(reg), sum(s["dataset"] == "SecurityEval" for s in reg), sum(s["dataset"] == "MoreFixes" for s in reg)], [129, 52, 77])
    rcsv = root / "configurations/validation system configuration/Validation Suite Registry.csv"
    if rcsv.exists():
        rr = rd(rcsv); act = [x for x in rr if x["state"] == "ACTIVE"]
        R.add("REG-csv-counts", "4.4", "documented registry: pairs / implementations (2 per pair) / suite versions / ACTIVE", [len({x["pair_id"] for x in rr}), 2 * len({x["pair_id"] for x in rr}), len(rr), len(act)], [143, 286, 309, 129],
              basis="Validation Suite Registry.csv (recorded documentation, recounted)")
        R.add("REG-cal-no-vuln-functionality-pass", "4.4", "ACTIVE SecurityEval suites whose vulnerable-side functionality is not PASS", sum(1 for x in act if x["dataset"] == "SecurityEval" and x["vulnerable_functionality"] != "PASS"), 6)
    for cid, desc in (("REG-test-units", "1,076 documented individual test units (from Documentation Verification.json; not recounted from suite files)"),
                      ("DET-FEEDBACK-routing", "benchmark-informed feedback routing (cannot be recomputed; design property)")):
        R.add(cid, "-", desc, None, None, "PARTIAL" if cid != "DET-FEEDBACK-routing" else "NOT_APPLICABLE",
              note="see reproducibility/Reproducibility Limitations.md; recorded verification files exist, recomputation not implemented here")
    cnt = Counter(r["status"] for r in R.rows)
    if not a.dry_run:
        out.mkdir(parents=True, exist_ok=False)
        json.dump(dict(generated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), repo_root="<repository root>", summary=dict(cnt), checks=R.rows), open(out / "offline_verification.json", "w"), indent=1)
        with open(out / "offline_verification.md", "w") as f:
            f.write("# Offline verification (Mode 1)\n\nNo model, embedding, test or scanner was executed.\n\n" + ", ".join(f"{k}: {v}" for k, v in sorted(cnt.items())) + "\n\n| id | status | computed | checkpoint | note |\n|---|---|---|---|---|\n")
            for r in R.rows: f.write(f"| {r['id']} | {r['status']} | {json.dumps(r['computed'])} | {json.dumps(r['checkpoint'])} | {r['note'] or r['basis']} |\n")
    print(dict(cnt), "->", out)
    for r in R.rows:
        if r["status"] == "FAIL": print("FAIL", r["id"], r["computed"], r["checkpoint"])
    return 1 if cnt.get("FAIL") else 0

if __name__ == "__main__":
    sys.exit(main())
