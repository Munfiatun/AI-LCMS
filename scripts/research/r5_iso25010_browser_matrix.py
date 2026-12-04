#!/usr/bin/env python3
"""TC06/TC08/TC19 Chromium/Firefox/WebKit automated *partial* accessibility evidence.

Local CI demo only. Axe checks discover automated violations, never certify
WCAG conformance, inclusive use, or human task success.
"""
from __future__ import annotations
import datetime as dt
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

if not (os.getenv("GITHUB_ACTIONS") == "true"
        and os.getenv("APP_ENV") == "local"
        and os.getenv("AI_PROVIDER") == "mock"
        and os.getenv("DB_CONNECTION") == "sqlite"
        and os.getenv("DB_DATABASE", "").endswith("r5-iso-smoke.sqlite")):
    sys.exit("BLOCKED: run only in ephemeral GitHub Actions demo without real users.")

BASE = "http://127.0.0.1:8000"
PASS = os.getenv("DEMO_USER_PASSWORD", "")
AXE = Path("node_modules/axe-core/axe.min.js")
OUT = Path("artifacts/r5-iso25010-expanded")
if len(PASS) < 12 or not AXE.is_file():
    sys.exit("BLOCKED: ephemeral credentials or pinned axe library unavailable.")

results=[]
with sync_playwright() as pw:
    for engine_name in ("chromium", "firefox", "webkit"):
        browser=None
        try:
            browser=getattr(pw,engine_name).launch(headless=True)
            for width in (375,768,1280):
                record={"browser":engine_name,"viewport_width":width,"status":"NOT_RUN"}
                ctx=None
                try:
                    ctx=browser.new_context(viewport={"width":width,"height":812},device_scale_factor=1)
                    page=ctx.new_page()
                    r=page.goto(BASE+"/login",wait_until="domcontentloaded",timeout=30000)
                    assert r and r.status==200, "Login page did not load"
                    # Actual keyboard navigation rather than only presence of focus CSS.
                    page.locator("#email").focus()
                    assert page.evaluate("document.activeElement && document.activeElement.id")=="email", "Email cannot receive focus"
                    page.keyboard.press("Tab")
                    next_focus=page.evaluate("document.activeElement && document.activeElement.id")
                    assert next_focus!="email", "Tab did not move focus"
                    page.locator("#email").fill("adaptive-demo@example.com")
                    page.locator("#password").fill(PASS)
                    page.get_by_role("button",name="Masuk ke Platform").click()
                    page.wait_for_url("**/student/dashboard",timeout=25000)
                    scans=[]
                    for path in ("/student/courses","/student/adaptive-recommendations"):
                        response=page.goto(BASE+path,wait_until="domcontentloaded",timeout=30000)
                        assert response and response.status==200, f"{path} not HTTP 200"
                        if path.endswith("adaptive-recommendations"):
                            assert "Alur HTTP Request dan Response" in page.locator("main").inner_text(), "Demo recommendation not displayed"
                        overflow=page.evaluate("document.documentElement.scrollWidth-window.innerWidth")
                        page.add_script_tag(path=str(AXE))
                        axe=page.evaluate("async ()=> await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                        violations=[{"rule":v.get("id"),"impact":v.get("impact"),"nodes":len(v.get("nodes",[]))}
                                    for v in axe.get("violations",[])]
                        scans.append({"path":path,"horizontal_overflow_px":overflow,"automated_warnings":violations,
                                      "serious_or_critical":sum(v["impact"] in ("serious","critical") for v in violations)})
                    critical=sum(s["serious_or_critical"] for s in scans)
                    overflowing=any(s["horizontal_overflow_px"]>12 for s in scans)
                    record.update(
                      status="ISSUES_DETECTED" if critical or overflowing else "NO_AUTOMATED_BLOCKER",
                      keyboard_tab_to=next_focus,
                      serious_or_critical_rule_count=critical,
                      overflow_on_screen=overflowing, pages=scans,
                    )
                except Exception as e:
                    record.update(status="EXECUTION_ERROR",error_type=type(e).__name__,error_message=str(e)[:400])
                finally:
                    if ctx: ctx.close()
                results.append(record)
                print(f"{engine_name} {width}px {record['status']}",flush=True)
        except Exception as e:
            for width in (375,768,1280):
                results.append({"browser":engine_name,"viewport_width":width,"status":"EXECUTION_ERROR",
                                "error_type":type(e).__name__,"error_message":str(e)[:300]})
            print(f"{engine_name}: launch error {type(e).__name__}",flush=True)
        finally:
            if browser: browser.close()

OUT.mkdir(parents=True, exist_ok=True)
counts={s:sum(r["status"]==s for r in results) for s in ("NO_AUTOMATED_BLOCKER","ISSUES_DETECTED","EXECUTION_ERROR")}
data={
  "utc":dt.datetime.now(dt.timezone.utc).isoformat(),
  "cases":["TC06","TC08","TC19"],
  "context":"CI Linux with demo accounts and WebKit/Firefox/Chromium, no human users or assistive tech",
  "axe_version":"4.10.3",
  "browser_viewports":9, "scanned_pages_per_viewport":2,
  "counts":counts,
  "interpretation":"Automated exploratory evidence only; keyboard, WCAG and accessibility user testing remain PARTIAL",
  "results":results
}
(OUT/"tc06_08_19_browser_matrix.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
lines=["# TC06 / TC08 / TC19 — browser and automated accessibility matrix", "",
       f"UTC: {data['utc']}",f"axe-core: {data['axe_version']}",
       "This is not evidence of complete accessibility or user quality-in-use.", "",
       "| Browser | Viewport | Outcome | Serious/critical axe rules |",
       "|---|---:|---|---:|"]
for r in results:
    lines.append(f"| {r['browser']} | {r['viewport_width']}px | {r['status']} | {r.get('serious_or_critical_rule_count','—')} |")
lines+=["","Findings and execution errors are detailed in the JSON artifact. Automated warnings require manual verification and remediation.",""]
(OUT/"tc06_08_19_browser_matrix.md").write_text("\n".join(lines),encoding="utf-8")
print("\n".join(lines),flush=True)
# CI step passes if measured; negative product findings are preserved in outcome JSON.
sys.exit(0 if counts["EXECUTION_ERROR"]<9 else 1)
