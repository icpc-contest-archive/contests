#!/usr/bin/env python3
"""Information sheets and time-limit sheets are reports, not problem sets (Fredrik 2026-12-11, after the
Team Instructions ruling of 2026-12-10: "definitely not problem set"). Every source whose only role is
problemset and whose scope is one of the sheet scopes becomes role report (scope kept, `contains` dropped);
seerc-2013's "Time Limits.pdf" (problemset, contains data, no scope) too, with scope "time limits".
Idempotent. Usage: python3 tools/info_sheets_to_report_2026_12_11.py"""
import collections, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "info_sheets_to_report_2026_12_11.py"
SCOPES = {"information sheet", "information sheet of the practice session", "time limits",
          "time limits of the practice session", "general information on the problem set"}
EXTRA = {("seerc-2013", "https://seerc.icpc.global/2013/prob/probleme/Time%20Limits.pdf"): "time limits"}
n = collections.Counter()
for sid, doc in cat.load_series().items():
    hit = False
    for c in doc["contests"]:
        for s in cat.sources(c):
            extra = EXTRA.get((c["id"], s.get("url")))
            if s.get("roles") != ["problemset"] or not (s.get("scope") in SCOPES or extra):
                continue
            s["roles"] = ["report"]
            s.pop("contains", None)
            if extra and not s.get("scope"):
                s["scope"] = extra
            n[s["scope"]] += 1; hit = True
    if hit:
        cat.dump_series(sid, doc, TOOL)
print(dict(n), sum(n.values()))
