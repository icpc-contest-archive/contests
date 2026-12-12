#!/usr/bin/env python3
"""The board.xcpcio.com boards, whole (2026-12-12).

32 boards were saved again with the window grown to the page (archive/tools/capture_browser.py 1.4,
archive/topup-boards-whole-browser-2026-12-12.json): every team's row is in the copy. Before, a copy held
the first 32 teams (the site draws a row when it is scrolled to): 17 such copies of 2026-11-23 were counted
as scoreboards and now carry a caveat (archive/tools/mark_cut_boards_2026_12_12.py); 15 boards had never
been tried in a browser, their address having been judged "replaced" from the empty frame a plain fetch gets.

For each of the 32 sources: `as_of` is the time of the whole copy (a Wayback snapshot of the page is an
empty frame), the copy leads `archived`, the address is live. The capture run's six "replaced" verdicts
compare the page with those empty frames and are not applied.

Reads ../Claude outputs/topup-2026-12-12/boards-whole.json (contest, url, path, fetched). Safe to run again.
Usage: python3 tools/apply_boards_2026_12_12.py [--write]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_boards_2026_12_12.py"
LIST = ROOT.parent / "Claude outputs" / "topup-2026-12-12" / "boards-whole.json"
MARK = "to our live copy of the whole board"


def main() -> int:
    write = "--write" in sys.argv
    ser = cat.load_series()
    where = {c["id"]: (sid, c) for sid, d in ser.items() for c in d["contests"]}
    touched, n = set(), 0
    for r in json.loads(LIST.read_text()):
        sid, c = where[r["contest"]]
        s = cat.find_source(c, r["url"])
        if s is None:
            print("no source:", r["contest"], r["url"])
            continue
        ts = re.sub(r"\D", "", r["fetched"])[:14]
        had = any("20261122-live" in p for p in s.get("archived") or [])   # a rendered copy of 2026-11-23, cut at 32 teams
        first = " (the copy of 2026-11-23 held the first 32)"
        if s.get("as_of") == ts and MARK in (s.get("note") or ""):
            if not had and first in s["note"]:   # said of a board that had never been rendered: corrected
                s["note"] = s["note"].replace(first, " (never fetched in a browser before)")
                touched.add(sid)
                n += 1
            continue
        s["as_of"] = ts
        s["archived"] = [r["path"]] + [p for p in s.get("archived") or [] if p != r["path"]]
        s["url_state"], s["url_checked"] = "live", "2026-12-12"
        why = (f"as_of re-pinned 2026-12-12 {MARK}, {r['teams']} teams"
               + (first if had else " (never fetched in a browser before)")
               + ": the page is drawn by a script, and a snapshot of it is an empty frame")
        s["note"] = (s["note"] + "; " if s.get("note") else "") + why
        touched.add(sid)
        n += 1
        print(r["contest"], ts, r["teams"], "teams")
    if write:
        for sid in sorted(touched):
            cat.dump_series(sid, ser[sid], TOOL)
    print(f"{n} sources in {len(touched)} series" + (" (written)" if write else " (dry run; --write to apply)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
