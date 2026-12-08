#!/usr/bin/env python3
"""Three small records of 2026-12-08.

- ctuo-2021: https://contest.felk.cvut.cz/21prg/solved.html is headed "CTU Open Contest, 2020". Fredrik: an
  oversight when the page was set up; the 2020 contest was cancelled (covid). The source says so.
- croatia-2026 and rmc-2013: the two problem archives over the 30 MB capture limit are held in the problem
  archive (`held_in`). croatia-2026's test data was fetched there on 2026-12-06; every file of rmc-2013's
  problems.zip is in its repo (compared file by file on 2026-12-08: only the .exe build products and the
  one-word `id` and `name` files are not, as the repo rules have it).
Idempotent.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_notes_2026_12_08.py"
CTUO = "https://contest.felk.cvut.cz/21prg/solved.html"
CTUO_NOTE = (" The page's heading says \"CTU Open Contest, 2020\": an oversight; the 2020 contest was cancelled "
             "and this is the 2021 contest's page (Fredrik, 2026-12-08).")
HELD = {"croatia-2026": ("https://hsin.hr/studenti2026/zadaci/test_podaci.zip", "icpc-problem-archive/croatia-2026"),
        "rmc-2013": ("https://org.coloradomesa.edu/~wmacevoy/rmrc/2013/problems.zip", "icpc-problem-archive/rmc-2013")}


def main() -> int:
    series = cat.load_series()
    touched = set()
    for sid, doc in series.items():
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                if c["id"] == "ctuo-2021" and s["url"] == CTUO and "oversight" not in (s.get("note") or ""):
                    s["note"] = (s.get("note") or "").rstrip() + CTUO_NOTE
                    touched.add(sid)
                h = HELD.get(c["id"])
                if h and s["url"] == h[0] and s.get("held_in") != h[1]:
                    s["held_in"] = h[1]
                    touched.add(sid)
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], TOOL)
    print("series written:", sorted(touched))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
