#!/usr/bin/env python3
"""Allegheny 1986 and Capital 1988 (Fredrik, 2026-12-12: "we are fairly certain that they happened, we just don't
have any data from it").

Both were left out as known "only by a plaque or a director's name". They are entered as contests that ran, with no
date, host or results.

Idempotent. Usage: python3 tools/apply_followups_2026_12_12h.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import reorder  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

TOOL = "apply_followups_2026_12_12h.py"
WHY = ("entered 2026-12-12 (Fredrik: 'we are fairly certain that they happened, we just don't have any data from "
       f"it'); no date, host or result is known ({TOOL})")
NEW = {
    "allegheny": ({"id": "allegheny-1986", "season": 1987, "cms_ids": [], "parent": "wf-1987",
                   "next": "allegheny-1987",
                   "provenance": [
                       "ran: a plaque in Swarthmore College's computer science trophy case reads '1986 ACM Regional "
                       "Programming Contest' (Finkelstein, Greenberg, Schwartz), found 2026-12-10 "
                       "(reports/allegheny-capital-hong-kong-nena-2026-12-10.md; the page's address was not kept). "
                       "The plaque does not name the region: Swarthmore lies in ACM's Allegheny region as the 1977 "
                       "chapter guide draws it, and was an Allegheny finalist in 1989", WHY]}, None),
    "capital": ({"id": "capital-1988", "season": 1989, "cms_ids": [], "parent": "wf-1989", "next": "capital-1989",
                 "provenance": [
                     "ran: ACM's call for the regional contests of fall 1988 in Communications of the ACM, September "
                     "1988, names Annette Drummond (University of Maryland Baltimore County) as director of the "
                     "Capital region's contest, as read by the ICPC history project "
                     "(contest-inventory/appendix-region-reconstructions/region-na.md); the call itself was not "
                     "re-read", WHY]}, "capital-1987"),
}


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    log = []
    for sid, (c, prev) in NEW.items():
        doc = series[sid]
        ids = [x["id"] for x in doc["contests"]]
        if c["id"] in ids:
            continue
        at = next(i for i, x in enumerate(doc["contests"]) if x["id"] == c["next"])
        doc["contests"].insert(at, reorder(c))
        if prev:
            p = next(x for x in doc["contests"] if x["id"] == prev)
            p["next"] = c["id"]
        log.append(c["id"])
        if write:
            dump_series(sid, doc, TOOL)
    print(len(log), "entered:", ", ".join(log))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
