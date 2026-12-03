#!/usr/bin/env python3
"""20-VU HTTP performance *smoke measurement* against loopback, seeded demo only.

NOT a production performance guarantee: default Laravel artisan serve has one
worker; the results apply only to this ephemeral GitHub Actions runner.
"""
from __future__ import annotations
import concurrent.futures as futures
import datetime as dt
import json
import math
import os
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if not (os.getenv("GITHUB_ACTIONS") == "true"
        and os.getenv("APP_ENV") == "local"
        and os.getenv("AI_PROVIDER") == "mock"
        and os.getenv("DB_CONNECTION") == "sqlite"
        and os.getenv("DB_DATABASE", "").endswith("r5-iso-smoke.sqlite")):
    sys.exit("BLOCKED: only ephemeral GitHub Actions demo database with mock AI is permitted.")
base = os.getenv("R5_PERF_BASE_URL", "http://127.0.0.1:8000")
u = urllib.parse.urlsplit(base)
if u.scheme != "http" or u.hostname not in ("127.0.0.1", "localhost") or u.port != 8000:
    sys.exit("BLOCKED: refusing non-loopback HTTP target.")
paths = ("/login", "/courses")
users = 20
repeats = 4  # 80 measured requests, plus warmup.
samples = []
def request(path, warmup=False):
    t0 = time.perf_counter()
    status = 0
    err = ""
    size = 0
    try:
        req = urllib.request.Request(base + path, method="GET", headers={"User-Agent": "R5-ISO-synthetic-CI"})
        with urllib.request.urlopen(req, timeout=25) as res:
            status = res.status
            size = len(res.read(512000))
    except urllib.error.HTTPError as e:
        status = e.code
        err = "HTTP error"
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        err = type(e).__name__
    return {"path": path, "elapsed_ms": round((time.perf_counter()-t0)*1000,3), "http_status": status,
            "failure": status < 200 or status >= 400, "response_bytes_capped": size, "error": err}

for p in paths:
    for _ in range(2):
        request(p, warmup=True)
with futures.ThreadPoolExecutor(max_workers=users) as pool:
    for repeat in range(repeats):
        jobs = [pool.submit(request, paths[i % len(paths)]) for i in range(users)]
        for job in futures.as_completed(jobs):
            samples.append(job.result())
values = sorted(s["elapsed_ms"] for s in samples)
p95 = values[math.ceil(len(values)*0.95)-1]
failed = sum(s["failure"] for s in samples)
five_xx = sum(s["http_status"] >= 500 or s["http_status"] == 0 for s in samples)
# Reviewer must approve thresholds before formal study; these are examples only.
metrics = {
  "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
  "context": "Ubuntu GitHub Actions, PHP artisan serve single development worker, Laravel 13",
  "test": "TC04 exploratory HTTP smoke, not production or controlled 20-user capacity",
  "virtual_users_concurrent": users, "repeats": repeats, "requests": len(samples),
  "paths": paths, "median_ms": round(statistics.median(values),3), "p95_ms": p95,
  "max_ms": max(values), "failures": failed, "http_5xx_or_transport_errors": five_xx,
  "error_rate_percent": round(100*failed/len(samples),3),
  "provisional_researcher_thresholds": {"p95_ms_max": 3000, "error_rate_percent_max_exclusive": 1.0},
  "threshold_status": "PASS_PROVISIONAL" if p95 <= 3000 and failed/len(samples) < 0.01 else "FAIL_PROVISIONAL",
  "iso_status": "PARTIAL (staging context not representative; verify with target hosting and data)",
  "measurement_only_no_personal_data": True
}
output=Path("artifacts/r5-iso25010-expanded")
output.mkdir(parents=True, exist_ok=True)
(output/"tc04_load_smoke.json").write_text(json.dumps(metrics,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
(output/"tc04_load_smoke.md").write_text(
    "# TC04 Exploratory 20-VU Load Smoke\n\n"
    + "\n".join(f"- {k}: **{v}**" for k,v in metrics.items() if k not in ("provisional_researcher_thresholds",))
    + "\n\n**Warning:** 20 simultaneous requests on single development worker, not 20 concurrent real classroom sessions. "
    "Thresholds are provisional researcher choices, not ISO-mandated. Runner status reflects test execution, not product compliance.\n", encoding="utf-8")
print(json.dumps(metrics,indent=2))
