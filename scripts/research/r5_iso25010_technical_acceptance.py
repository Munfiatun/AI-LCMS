#!/usr/bin/env python3
"""ISO/IEC 25010:2023 R5 traceable technical evidence, not ISO certification.

Runs existing Laravel feature tests against isolated CI SQLite in-memory DB.
The TC mapping is partial: a PASS confirms ONLY the named automated scenario,
not full acceptance of the characteristic or the user-facing ISO instrument.
No teacher, student, research participant, or production database is contacted.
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
OUTPUT = ROOT / "artifacts" / "r5-iso25010-technical"
CI = os.getenv("GITHUB_ACTIONS") == "true"
SAFE = (
    CI
    and os.getenv("APP_ENV") == "testing"
    and os.getenv("DB_CONNECTION") == "sqlite"
    and os.getenv("DB_DATABASE") == ":memory:"
    and os.getenv("DB_URL", "") == ""
)
if not SAFE:
    print(
        "REFUSED: ISO acceptance harness only runs in GitHub Actions testing "
        "with disposable SQLite in-memory database.",
        file=sys.stderr,
    )
    sys.exit(10)

# Links target the *exact* unit/feature tests inspected for this evaluation.
# A test suite may verify more than the narrow indicator stated here.
SCENARIOS = [
    {
        "tc": "TC01",
        "characteristic": "Functional Suitability",
        "subcharacteristic": "Functional completeness (selected role/demo paths only)",
        "indicator": "Synthetic instructor/adaptive/control demo users and core paths can be provisioned",
        "test": "tests/Feature/R5PilotDemoReadinessTest.php",
        "limit": "Seeder and role fixtures; full GUI flow is checked by separate Chromium CI",
    },
    {
        "tc": "TC02",
        "characteristic": "Functional Suitability",
        "subcharacteristic": "Functional correctness (quiz scoring sample)",
        "indicator": "Quiz with 1 correct + 1 wrong scores 10/20 and 50% by a known oracle",
        "test": "tests/Feature/QuizEngineTest.php",
        "limit": "A deterministic score oracle; not proof all item types/answer keys are valid",
    },
    {
        "tc": "TC03",
        "characteristic": "Functional Suitability / Security",
        "subcharacteristic": "Functional correctness (treatment segregation)",
        "indicator": "Non-adaptive assignment blocks active adaptive recommendation and direct workspace leakage",
        "test": "tests/Feature/ExperimentAssignmentRecommendationIsolationTest.php",
        "limit": "Feature-level simulated assignment changes, not an actual randomized field experiment",
    },
    {
        "tc": "TC13",
        "characteristic": "Security",
        "subcharacteristic": "Confidentiality (selected authorization paths)",
        "indicator": "Unauthorized cross-role and cross-course requests are rejected",
        "test": "tests/Feature/PhaseZeroSecurityTest.php",
        "limit": "Selected app endpoints; not a vulnerability assessment or penetration test",
    },
    {
        "tc": "TC14",
        "characteristic": "Security",
        "subcharacteristic": "Integrity (research event idempotency)",
        "indicator": "Event idempotency preserves historical assignment snapshots and prevents duplicate milestones",
        "test": "tests/Feature/ResearchEventIdempotencyIntegrityTest.php",
        "limit": "SQLite feature tests; separate MySQL backup/restore evidence exists in PR #38",
    },
    {
        "tc": "TC16",
        "characteristic": "Security",
        "subcharacteristic": "Authenticity (login and role checks)",
        "indicator": "Valid logins reach permitted dashboards and invalid/inactive login is refused",
        "test": "tests/Feature/FoundationAuthAndRoleTest.php",
        "limit": "Only tested login, route roles and inactive user scenarios; no MFA review",
    },
]

def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sha = os.getenv("GITHUB_SHA", "unknown")
    timestamp = dt.datetime.now(dt.timezone.utc).isoformat()
    rows = []
    for item in SCENARIOS:
        case = dict(item)
        test_path = ROOT / item["test"]
        if not test_path.is_file():
            case.update(status="BLOCKED", passed=0, skipped=0, exit_code=None,
                        output_summary="Test file missing")
        else:
            command = ["php", "artisan", "test", "--compact", "--no-ansi", item["test"]]
            try:
                p = subprocess.run(
                    command, cwd=ROOT, capture_output=True, text=True,
                    timeout=240, check=False,
                )
                output = re.sub(r"\x1b\[[0-9;]*m", "", p.stdout + "\n" + p.stderr)
                summaries = re.findall(r"Tests:\s*([^\r\n]+)", output)
                summary = summaries[-1].strip() if summaries else "No PHPUnit summary found"
                counts = re.search(r"(\d+)\s+passed", summary)
                skipped = re.search(r"(\d+)\s+skipped", summary)
                passed = int(counts.group(1)) if counts else 0
                skipped_count = int(skipped.group(1)) if skipped else 0
                if p.returncode != 0:
                    status = "FAIL"
                    # Synthetic CI fixtures only: print redacted tail of failing
                    # PHPUnit diagnostics so a reproducible failure is actionable.
                    sanitized = re.sub(r"(?i)(password|api_key|token|secret)(\\s*[=:]\\s*)[^\\s,]+", r"\\1\\2[REDACTED]", output)
                    print(f"DIAGNOSTIC {item['tc']} (synthetic CI only):\\n{sanitized[-10000:]}", flush=True)
                elif passed < 1 or skipped_count:
                    status = "BLOCKED"
                else:
                    status = "PASS"
                case.update(
                    status=status, passed=passed, skipped=skipped_count,
                    exit_code=p.returncode, output_summary=summary,
                )
            except subprocess.TimeoutExpired:
                case.update(status="FAIL", passed=0, skipped=0,
                            exit_code=124, output_summary="Timeout after 240 seconds")
        rows.append(case)
        print(f"{case['tc']} {case['status']}: {case['output_summary']}", flush=True)

    evidence = {
        "evaluation_kind": "PARTIAL AUTOMATED PRODUCT QUALITY EVIDENCE; NOT CERTIFICATION",
        "standard": "ISO/IEC 25010:2023",
        "iso_25019_status": "NOT TESTED: no human/context-of-use research",
        "date_utc": timestamp,
        "commit_sha": sha,
        "branch": os.getenv("GITHUB_HEAD_REF") or os.getenv("GITHUB_REF_NAME", "unknown"),
        "environment": "GitHub Actions Ubuntu; PHP 8.4; SQLite :memory: testing",
        "case_count": len(rows),
        "pass": sum(r["status"] == "PASS" for r in rows),
        "fail": sum(r["status"] == "FAIL" for r in rows),
        "blocked": sum(r["status"] == "BLOCKED" for r in rows),
        "cases": rows,
    }
    (OUTPUT / "results.json").write_text(
        json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )
    with (OUTPUT / "results.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "tc", "characteristic", "subcharacteristic", "indicator", "test",
            "status", "passed", "skipped", "exit_code", "output_summary", "limit",
        ])
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# ISO/IEC 25010:2023 — R5 technical evidence (partial)",
        "",
        f"- UTC: {timestamp}",
        f"- Commit: \`{sha}\`",
        "- Dataset: **synthetic test fixtures**; SQLite in-memory; no users/respondents",
        f"- Results: **{evidence['pass']} PASS, {evidence['fail']} FAIL, {evidence['blocked']} BLOCKED** among {len(rows)} *selected automated TC mappings*",
        "- **ISO/IEC 25019:2023: NOT TESTED** (no observed teacher/student context)",
        "- **ISO overall compliance: NOT ASSESSED**. One mapped test is not full construct coverage.",
        "",
        "| Instrument TC | Mapped technical test | Case-level result | Executed tests | Limitation |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['tc']} | \`{r['test']}\` | **{r['status']}** | {r['passed']} "
            f"| {r['limit']} |"
        )
    lines += [
        "",
        "## Additional cases still requiring separate execution",
        "",
        "TC04 performance (20 virtual users/p95), TC05 first-use learning, TC06 keyboard "
        "manual path, TC07 negative publish paths, TC08 assistive accessibility, "
        "TC09 empty-state comprehension, TC10 reliability repeatability, TC11 failure "
        "injection, TC12 database recovery, TC15 accountability logs, TC17 incident "
        "tracing, TC18 full regression, TC19 cross-browser viewport matrix, "
        "TC20 clean installability are **not fully evaluated by this focused harness**. "
        "Some have separate CI evidence, but no blanket PASS is assigned here.",
        "",
        "GitHub Actions browser, Quality Gate, MySQL and historical migration runs "
        "are independent supportive evidence and must be attributed to their exact "
        "commit/run and scope. No assessor, end user or ISO certified the product.",
        "",
    ]
    report = "\n".join(lines)
    (OUTPUT / "summary.md").write_text(report, encoding="utf-8")
    print(f"\n{report}", flush=True)

    # Every missing/failed case is an unsuccessful CI gate.
    return 0 if evidence["fail"] == 0 and evidence["blocked"] == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
