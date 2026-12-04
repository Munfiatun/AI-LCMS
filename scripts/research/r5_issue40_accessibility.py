#!/usr/bin/env python3
"""Issue #40: reproducible student accessibility smoke on synthetic CI demo data.

WCAG axe A/AA scans complement, but never replace, human accessibility
assessment. A nonzero exit here means automated serious/critical findings.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

if not (
    os.getenv("GITHUB_ACTIONS") == "true"
    and os.getenv("APP_ENV") == "local"
    and os.getenv("AI_PROVIDER") == "mock"
    and os.getenv("DB_CONNECTION") == "sqlite"
    and os.getenv("DB_DATABASE", "").endswith("r5-a11y-smoke.sqlite")
):
    sys.exit("BLOCKED: only run with the ephemeral GitHub Actions SQLite demo.")

BASE = "http://127.0.0.1:8000"
PASSWORD = os.getenv("DEMO_USER_PASSWORD", "")
AXE = Path("node_modules/axe-core/axe.min.js")
OUTPUT = Path("artifacts/r5-accessibility")
if len(PASSWORD) < 12 or not AXE.is_file():
    sys.exit("BLOCKED: missing disposable demo password or pinned axe-core script.")

results = []
with sync_playwright() as playwright:
    for engine in ("chromium", "firefox", "webkit"):
        browser = None
        try:
            browser = getattr(playwright, engine).launch(headless=True)
            for width in (375, 768, 1280):
                outcome = {"browser": engine, "viewport_width": width, "status": "NOT_RUN"}
                context = None
                try:
                    context = browser.new_context(viewport={"width": width, "height": 812})
                    page = context.new_page()
                    response = page.goto(BASE + "/login", wait_until="domcontentloaded", timeout=30000)
                    assert response and response.status == 200
                    page.locator("#email").focus()
                    page.keyboard.press("Tab")
                    assert page.evaluate("document.activeElement && document.activeElement.id") == "password"

                    page.locator("#email").fill("adaptive-demo@example.com")
                    page.locator("#password").fill(PASSWORD)
                    page.get_by_role("button", name="Masuk ke Platform").click()
                    page.wait_for_url("**/student/dashboard", timeout=25000)

                    pages = []
                    for route in ("/student/courses", "/student/adaptive-recommendations"):
                        response = page.goto(BASE + route, wait_until="domcontentloaded", timeout=30000)
                        assert response and response.status == 200
                        assert page.locator("body.student-workspace").count() == 1
                        overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                        if route == "/student/courses":
                            assert page.get_by_role("progressbar").count() > 0, "No demo progress bar available"
                            assert all(
                                bar.get_attribute("aria-label") and bar.get_attribute("aria-valuetext")
                                for bar in page.get_by_role("progressbar").all()
                            ), "Unlabeled course progress bar"

                        page.add_script_tag(path=str(AXE))
                        axe_result = page.evaluate(
                            "async () => await axe.run(document, "
                            "{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})"
                        )
                        warnings = []
                        for violation in axe_result.get("violations", []):
                            warnings.append({
                                "id": violation.get("id"),
                                "impact": violation.get("impact"),
                                "count": len(violation.get("nodes", [])),
                                # Selectors only, not visible text, credentials or user details.
                                "targets": [n.get("target", [])[:3] for n in violation.get("nodes", [])[:10]],
                            })
                        pages.append({"path": route, "horizontal_overflow_px": overflow,
                                      "warnings": warnings})
                    blockers = [
                        warning for page_data in pages for warning in page_data["warnings"]
                        if warning["impact"] in ("serious", "critical")
                    ]
                    outcome.update(
                        status="ISSUES_DETECTED" if blockers or any(p["horizontal_overflow_px"] > 12 for p in pages)
                        else "NO_AUTOMATED_BLOCKER",
                        pages=pages,
                    )
                except Exception as exc:
                    outcome.update(status="EXECUTION_ERROR",
                                   error_type=type(exc).__name__,
                                   error_message=str(exc)[:400])
                finally:
                    if context is not None:
                        context.close()
                results.append(outcome)
                print(f"{engine} {width}px: {outcome['status']}", flush=True)
        except Exception as exc:
            print(f"{engine}: {type(exc).__name__}: {str(exc)[:150]}", flush=True)
            for width in (375, 768, 1280):
                if not any(x["browser"] == engine and x["viewport_width"] == width for x in results):
                    results.append({"browser": engine, "viewport_width": width,
                                    "status": "EXECUTION_ERROR", "error_type": type(exc).__name__})
        finally:
            if browser is not None:
                browser.close()

counts = {status: sum(r["status"] == status for r in results)
          for status in ("NO_AUTOMATED_BLOCKER", "ISSUES_DETECTED", "EXECUTION_ERROR")}
OUTPUT.mkdir(parents=True, exist_ok=True)
result = {
    "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
    "issue": 40,
    "axe_version": "4.10.3",
    "environment": "synthetic CI only, Linux Chromium/Firefox/WebKit",
    "counts": counts,
    "results": results,
    "disclaimer": "No automated blocker is not proof of full WCAG or ISO conformity.",
}
(OUTPUT / "matrix.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

summary = [
    "# R5 Issue #40 — browser accessibility regression", "",
    f"UTC: {result['utc']}", "Chromium, Firefox and WebKit × 375/768/1280px.",
    "Synthetic data only; manual screen-reader and keyboard review remain pending.", "",
    "| Browser | Width | Outcome |", "|---|---:|---|"
]
for row in results:
    summary.append(f"| {row['browser']} | {row['viewport_width']}px | {row['status']} |")
summary += ["", "Workflow fails if any serious/critical axe rule, overflow, or execution error is detected.",
            "See matrix.json for failing selectors; previous findings are preserved in Issue #40.", ""]
(OUTPUT / "summary.md").write_text("\n".join(summary), encoding="utf-8")
print("\n".join(summary), flush=True)
sys.exit(0 if counts["NO_AUTOMATED_BLOCKER"] == 9 else 1)
