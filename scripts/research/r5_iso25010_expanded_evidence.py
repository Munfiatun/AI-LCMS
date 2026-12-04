#!/usr/bin/env python3
"""Expanded ISO/IEC 25010:2023 technical EVIDENCE, not certification.

20 instrument TC rows, with explicit NOT TESTED/PARTIAL for properties which
cannot be inferred from a PHPUnit run. Builds on existing reproducible tests,
never real learner data. A same suite used twice counts only once in totals.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "artifacts/r5-iso25010-expanded"
if not (
    os.getenv("GITHUB_ACTIONS") == "true"
    and os.getenv("APP_ENV") == "testing"
    and os.getenv("DB_CONNECTION") == "sqlite"
    and os.getenv("DB_DATABASE") == ":memory:"
    and not os.getenv("DB_URL")
):
    sys.exit("BLOCKED: only GitHub Actions / synthetic isolated SQLite memory testing permitted.")

# status is always "PASS_SCOPED" or "PARTIAL" for confirmed tests, never "ISO PASSED".
# A mapped PHP suite supplies only a fraction of the instrument's operational indicator.
# Re-use of one suite is transparent and not counted twice as a unique test.
CASES = [
    ("TC01", "Functional Suitability", "R5PilotDemoReadinessTest", "PASS_SCOPED", "Role-specific fixtures; browser workflows still require E2E testing"),
    ("TC02", "Functional Suitability", "QuizEngineTest", "PASS_SCOPED", "Deterministic 2-question quiz; not every quiz item, timer or grade scenario"),
    ("TC03", "Functional Suitability", "ExperimentAssignmentRecommendationIsolationTest", "PASS_SCOPED", "Feature-level control/adaptive isolation; no field experiment"),
    ("TC04", "Performance Efficiency", "PerformanceStressTest", "PARTIAL", "Query-count budgets under synthetic history; p95 and 20 virtual-user HTTP load measured separately"),
    ("TC05", "Interaction Capability", None, "NOT_TESTED", "Recognition and learnability by first-time users requires user observation"),
    ("TC06", "Interaction Capability", "MobileAccessibilityTest", "PARTIAL", "Static keyboard/layout checks, not complete keyboard activation of workflows"),
    ("TC07", "Interaction Capability", "QuizWorkflowAndProgressTest", "PASS_SCOPED", "Draft/publish invalid-state guards and progress accounting, not all forms"),
    ("TC08", "Interaction Capability", "MobileAccessibilityTest", "PARTIAL", "Code-level accessibility affordances only; human assistive-tech use not observed"),
    ("TC09", "Interaction Capability", "UXWorkflowRefinementTest", "PARTIAL", "UI content/status checks, not measured comprehension by humans"),
    ("TC10", "Reliability", "RecoveryStabilizationTest", "PARTIAL", "Synthetic repeatable/idempotent demo features; not reliability failure-rate in production"),
    ("TC11", "Reliability", "AIQuizGenerationTest", "PASS_SCOPED", "Selected invalid-provider/timeouts and draft safety; other failure modes remain"),
    ("TC12", "Reliability", None, "NOT_TESTED", "Populated MySQL backup/restore is PR #38 supporting CI, not executed by this runner"),
    ("TC13", "Security", "PhaseZeroSecurityTest", "PASS_SCOPED", "Selected authorization and validation denial; not penetration testing"),
    ("TC14", "Security", "ResearchEventIdempotencyIntegrityTest", "PASS_SCOPED", "Event dedup and historic snapshot integrity on SQLite, not full DB attack assessment"),
    ("TC15", "Security", "ResearchInstrumentationTest", "PARTIAL", "Research event actors/snapshots verified; comprehensive action audit-log inventory absent"),
    ("TC16", "Security", "FoundationAuthAndRoleTest", "PASS_SCOPED", "Selected login and role flows; no MFA or attack resistance claim"),
    ("TC17", "Maintainability", "AIQuestionAuthoringQualityRecoveryTest", "PARTIAL", "Safe error presentation in quality gate; private log triage not fully tested"),
    ("TC18", "Maintainability", "ALL", "PASS_SCOPED", "Entire SQLite PHPUnit suite; MySQL-only skipped are separately covered by CI, not here"),
    ("TC19", "Flexibility", None, "NOT_TESTED", "Browser matrix has a separate real-browser CI job; result is not inferred from this runner"),
    ("TC20", "Flexibility", "R5PilotDemoReadinessTest", "PARTIAL", "Demo fixture checks plus CI install; reproducible deployment into every target not tested"),
]
ALIASES = {
    "ALL": [],
}
def test_path(short: str) -> str:
    return "tests/Feature/" + short + ".php" if short != "ALL" else "ALL"

def run_one(short: str) -> dict:
    if short != "ALL" and not (ROOT / test_path(short)).is_file():
        return {"state": "BLOCKED", "passed": 0, "skipped": 0, "assertions": 0, "summary": "Source test file absent", "exit_code": None}
    argv = ["php", "artisan", "test", "--compact", "--no-ansi"]
    if short != "ALL":
        argv.append(test_path(short))
    try:
        p = subprocess.run(argv, cwd=ROOT, text=True, capture_output=True, timeout=300, check=False)
    except subprocess.TimeoutExpired:
        return {"state": "FAIL", "passed": 0, "skipped": 0, "assertions": 0, "summary": "Timed out at 300s", "exit_code": 124}
    log = re.sub(r"\x1b\[[0-9;]*m", "", p.stdout + "\n" + p.stderr)
    lines = re.findall(r"Tests:\s*([^\r\n]+)", log)
    summary = lines[-1].strip() if lines else "Missing PHPUnit summary"
    def n(regex):
        m = re.search(regex, summary)
        return int(m.group(1)) if m else 0
    passed, skipped, assertions = n(r"(\d+)\s+passed"), n(r"(\d+)\s+skipped"), n(r"(\d+)\s+assertions")
    # Existing suite documents precisely three MySQL-only tests skipped by SQLite.
    allowed_skips = short == "ALL" and skipped == 3
    state = "PASS" if p.returncode == 0 and passed and (skipped == 0 or allowed_skips) else "FAIL"
    if p.returncode == 0 and not passed:
        state = "BLOCKED"
    if state != "PASS":
        print(f"DIAGNOSTIC {short}: {summary}\n{log[-2500:]}", flush=True)
    return {"state": state, "passed": passed, "skipped": skipped,
            "assertions": assertions, "summary": summary, "exit_code": p.returncode}

def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    runs = {}
    for code, char, suite, target, limit in CASES:
        if suite and suite not in runs:
            runs[suite] = run_one(suite)
            print(f"RUN {suite}: {runs[suite]['state']} | {runs[suite]['summary']}", flush=True)

    rows = []
    for code, characteristic, suite, planned, limit in CASES:
        evidence = runs.get(suite) if suite else None
        state = planned if evidence is None else (planned if evidence["state"] == "PASS" else evidence["state"])
        rows.append({
            "tc": code, "characteristic": characteristic, "evidence_suite": test_path(suite) if suite else "",
            "status": state, "tests_passed": evidence["passed"] if evidence else 0,
            "skipped": evidence["skipped"] if evidence else 0,
            "assertions": evidence["assertions"] if evidence else 0,
            "run_summary": evidence["summary"] if evidence else "no execution for this indicator",
            "limit": limit,
        })
    unique_total = {
        "suites_executed": len(runs),
        "executed_tests_excluding_full_suite": sum(v["passed"] for k, v in runs.items() if k != "ALL"),
        "assertions_excluding_full_suite": sum(v["assertions"] for k, v in runs.items() if k != "ALL"),
        "full_suite_passed": runs["ALL"]["passed"],
        "full_suite_skipped": runs["ALL"]["skipped"],
        "full_suite_assertions": runs["ALL"]["assertions"],
    }
    totals = {s: sum(r["status"] == s for r in rows) for s in ("PASS_SCOPED", "PARTIAL", "NOT_TESTED", "FAIL", "BLOCKED")}
    payload = {
        "standard": "ISO/IEC 25010:2023",
        "claim": "Partial automated product quality evidence, not compliance or certification",
        "iso_25019_2023": "NOT TESTED: no representative people, contexts, satisfaction or acceptance",
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "commit": os.getenv("GITHUB_SHA", "unknown"),
        "environment": "GitHub Actions isolated testing SQLite in-memory, PHP 8.4, synthetic fixtures",
        "rows": rows,
        "unique_execution": unique_total,
        "case_status_counts": totals,
    }
    (OUTPUT / "expanded_results.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (OUTPUT / "expanded_results.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = [
        "# ISO/IEC 25010:2023 — Expanded R5 test-to-indicator mapping",
        "",
        f"- UTC: {payload['utc']}",
        f"- Commit: \`{payload['commit']}\`",
        "- Dataset: **synthetic**; no teacher, student or external respondent involved",
        f"- **Rows:** {totals}",
        f"- **Unique PHPUnit suites:** {unique_total['suites_executed']}; repeated suite mappings are NOT double-counted",
        f"- **Full regression:** {unique_total['full_suite_passed']} passed / {unique_total['full_suite_assertions']} assertions, {unique_total['full_suite_skipped']} MySQL-only skipped in SQLite",
        "- **ISO/IEC 25019:2023 NOT TESTED**. ISO 25010 overall conformity **NOT ASSESSED**.",
        "",
        "| Case | Quality characteristic | Test suite | Verdict | PHP passed | Evidence limitation |",
        "| --- | --- | --- | --- | ---: | --- |",
    ]
    for r in rows:
        lines.append(f"| {r['tc']} | {r['characteristic']} | \`{r['evidence_suite'] or '—'}\` | **{r['status']}** | {r['tests_passed']} | {r['limit']} |")
    lines += ["", "**Interpretation:** PASS_SCOPED means only the named automated checks passed; PARTIAL means evidence supports a narrow subset but measurement is incomplete; NOT_TESTED means no direct evidence in this harness. A failed mapped suite is FAIL, never counted as passed.", "", "Performance load and browser matrix are measured in independent workflow jobs and require their own environment/metrics. Do not combine their results silently into this table.", ""]
    md = "\n".join(lines)
    (OUTPUT / "expanded_summary.md").write_text(md, encoding="utf-8")
    print(md, flush=True)
    return 1 if any(r["status"] in ("FAIL", "BLOCKED") for r in rows) else 0

if __name__ == "__main__":
    sys.exit(main())
