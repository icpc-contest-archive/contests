#!/usr/bin/env python3
"""Sources whose copy that counts is more than a year from the time they mean (2026-12-09).

Found by the site's own rule (build_site.copy_of_its_time / far_from_its_time; the run's list is
../_describe/far-2026-12-09/far.json, 51 sources). Three kinds:
- PIN_HELD: the copy we hold is the document of the contest's time and `as_of` named a later snapshot
  (wf-2006, wf-2017, south-pacific-2006, shanghai-2011; mausa-1996's Live Archive list, which does not
  change): `as_of` becomes that copy's time.
- PIN_LIVE: pages drawn by a script or served by a judge (board.xcpcio.com, scorelatam, CodeChef,
  Codeforces, Baekjoon, BAPS OJ, DOMjudge's scoreboard): a Wayback snapshot of them is an empty frame,
  our live copy is the document: `as_of` becomes that copy's time.
- the rest (static pages, mostly websites' front pages, whose crawl was taken in another year; and
  acm.ro's results page, which now shows a later edition): their snapshot at `as_of` is queued for
  capture (../archive/topup-far-2026-12-09.json, capture_urls.py --no-live), so that a copy of the
  source's own time exists.

Usage: python3 tools/apply_far_from_time_2026_12_09.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_far_from_time_2026_12_09.py"
DAY = "2026-12-09"
FAR = ROOT.parent / "_describe" / "far-2026-12-09" / "far.json"
PIN_HELD = {"shanghai-2011", "south-pacific-2006", "wf-2006", "wf-2017", "mausa-1996"}
APPS = re.compile(r"board\.xcpcio\.com|scorelatam\.naquadah\.com\.br|codechef\.com|codeforces\.com|acmicpc\.net|"
                  r"bapsoj\.org|domjudge\.org/scoreboard")
RESULTS = ("scoreboard", "standings", "rankings", "winners", "teams", "report", "editorial", "problemset", "web")


def ts14(t: str) -> str:
    return str(t).ljust(14, "0")[:14]


def main() -> int:
    far = json.loads(FAR.read_text())
    ser = cat.load_series()
    where = {c["id"]: (sid, c) for sid, d in ser.items() for c in d["contests"]}
    touched, queue, log = set(), [], []
    for r in far:
        sid, c = where[r["contest"]]
        s = cat.find_source(c, r["url"], r["as_of"]) or cat.find_source(c, r["url"])
        if s is None:
            continue
        held, live = r["contest"] in PIN_HELD, r["kind"] == "capture" and APPS.search(r["url"])
        if held or live:
            if r["ts"] == "unknown":
                continue
            s["as_of"] = ts14(r["ts"])
            if r.get("path") and r["path"] not in (s.get("archived") or []):
                s["archived"] = [r["path"]] + list(s.get("archived") or [])
            why = ("our copy of the contest's time" if held else
                   "our live copy: the page is drawn by a script or served by a judge, and a snapshot of it is an empty frame")
            s["note"] = (s.get("note") + "; " if s.get("note") else "") + f"as_of re-pinned {DAY} to {why}"
            touched.add(sid)
            log.append(("pin-held" if held else "pin-live", r["contest"], r["url"], r["as_of"], s["as_of"]))
        else:
            kind = next((x for x in RESULTS if x in s["roles"]), s["roles"][0])
            queue.append({"contest": r["contest"], "kind": kind, "roles": list(s["roles"]), "url": r["url"], "raw_url": r["url"],
                          "pinned_ts": ts14(r["as_of"]), "pivot": ts14(r["as_of"])[:8]})
            log.append(("queue", r["contest"], r["url"], r["as_of"], ""))
    for sid in sorted(touched):
        cat.dump_series(sid, ser[sid], TOOL)
    (ARCH / "topup-far-2026-12-09.json").write_text(json.dumps({"generated": DAY, "queue": queue}, indent=1) + "\n")
    for e in log:
        print(*e)
    print(f"{sum(1 for e in log if e[0] != 'queue')} re-pinned, {len(queue)} queued")
    return 0


if __name__ == "__main__":
    sys.exit(main())
