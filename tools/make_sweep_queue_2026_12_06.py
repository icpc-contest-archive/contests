#!/usr/bin/env python3
"""Queues for the sweep of 2026-12-06: every problem-set source of which no copy is held.

A source with no held copy rests on the link check alone, and the link check was wrong both ways:
71 Kattis pages called live listed nothing, and of 51 such sources called dead, 8 answer today with
the file or page (2 of them with no Wayback snapshot either). So each is captured (live and Wayback), and
the held-copies test then says whether it holds what it claims.

  ../archive/topup-sweep-2026-12-06.json          plain capture (capture_urls.py)
  ../archive/topup-sweep-browser-2026-12-06.json  hosts that answer a plain fetch with HTTP 403
                                                  (capture_browser.py: a person passes the check)
Left out: sources held in a problem-archive repository (`held_in`).
Usage: python3 tools/make_sweep_queue_2026_12_06.py
"""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

BROWSER_HOSTS = {"qoj.ac", "seerc.icpc.global", "icpc.baylor.edu"}   # HTTP 403 to a plain fetch on 2026-12-06


def main() -> int:
    locs = json.loads((ROOT / "data" / "resources.json").read_text())["locators"]
    locs = locs.values() if isinstance(locs, dict) else locs
    held = {l["url"] for l in locs if l.get("resources")}
    plain, browser, seen = [], [], set()
    for c in cat.load_contests().values():
        for s in cat.by_role(c, "problemset"):
            u = s["url"]
            if u in held or u in seen or s.get("held_in"):
                continue
            seen.add(u)
            item = {"contest": c["id"], "kind": f"judge-{s['judge']}" if s.get("judge") else "problemset",
                    "roles": list(s["roles"]), "url": u, "raw_url": u, "pivot": str(c.get("date") or "").replace("-", "")}
            (browser if (urlsplit(u).hostname or "").removeprefix("www.") in BROWSER_HOSTS else plain).append(item)
    for name, q in (("topup-sweep-2026-12-06.json", plain), ("topup-sweep-browser-2026-12-06.json", browser)):
        (ROOT.parent / "archive" / name).write_text(json.dumps({"generated": "2026-12-06", "queue": q}, indent=1, ensure_ascii=False) + "\n")
        print(f"{len(q)} addresses -> archive/{name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
