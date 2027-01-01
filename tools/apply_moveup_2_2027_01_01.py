#!/usr/bin/env python3
"""acm.bsu.by timed out for both clients on 2027-01-01 (Fredrik's Mac and the sandbox) after answering on 2026-12-21: one day's
timeout is no proof that an address is gone, so the four scoreboards read `unknown`, not `dead`. Our copies are the Wayback
Machine's, taken within a month of each contest. A second run changes nothing."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

sid, d, n = "west-neerc-qualification", None, 0
d = load_series()[sid]
for c in d["contests"]:
    for s in c.get("sources") or []:
        if s["url"].startswith("https://acm.bsu.by/") and s.get("url_state") == "dead" and s.get("url_checked") == "2027-01-01":
            s["url_state"] = "unknown"
            n += 1
if n:
    dump_series(sid, d, Path(__file__).name)
print(n, "addresses: dead -> unknown")
