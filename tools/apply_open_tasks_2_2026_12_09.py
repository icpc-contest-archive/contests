#!/usr/bin/env python3
"""Two small follow-ups of 2026-12-09. A second run changes nothing.

1. Dates for the two rounds of the 8th Ural Championship (2004), from the championship's timetable
   (https://sp.urfu.ru/chu/2004/timetable.html): round 1 on 13 April 2004, round 2 on 15 April 2004.
   The event urals-2004 gets the date of its last round.
2. seusa-1996: nine problems, in the order of the set's title page (icpc-problem-archive/seusa-1996,
   statements/seusa-1996-title.ps). The count was 10 on the progress sheet.

    python3 tools/apply_open_tasks_2_2026_12_09.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_open_tasks_2_2026_12_09.py"
TIMETABLE = "https://sp.urfu.ru/chu/2004/timetable.html"
DATES = {("urals-round-1", "urals-round-1-2004"): ("2004-04-13", "round 1 on 13 April 2004"),
         ("urals-round-2", "urals-round-2-2004"): ("2004-04-15", "round 2 on 15 April 2004"),
         ("urals", "urals-2004"): ("2004-04-15", "the last round, round 2, on 15 April 2004")}
ORDER = ["Don't Get Hives From This One!", "Cops and Robbers", "18,000 Seconds Remaining", "Approximate Matches",
         "Constitutional Computing", "Welfare Reform", "Cutting Up", "Halting Factor Replacement Systems",
         "Indexing Web Pages"]
NOTE = ("nine problems, in the order of the set's title page (icpc-problem-archive/seusa-1996, "
        "statements/seusa-1996-title.ps; the errata and the Live Archive numbers 5254-5262 follow the same order); "
        "the statements print no letters or numbers; the count was 10 on the progress sheet (2026-12-09)")


def with_date(c: dict, date: str) -> dict:
    out = {}
    for k, v in c.items():
        out[k] = v
        if k == "name":
            out["date"] = date
    return out


def main() -> int:
    series = load_series()
    changed = []
    for (sid, cid), (date, what) in DATES.items():
        cs = series[sid]["contests"]
        i = next(k for k, c in enumerate(cs) if c["id"] == cid)
        if cs[i].get("date") == date:
            continue
        c = with_date({k: v for k, v in cs[i].items() if k != "date"}, date)
        prov = c.pop("provenance", [])
        prov.append(f"date read from the championship's timetable {TIMETABLE}: {what} (2026-12-09)")
        probs = c.pop("problems", None)
        c["provenance"] = prov
        if probs is not None:
            c["problems"] = probs
        cs[i] = c
        dump_series(sid, series[sid], TOOL)
        changed.append(cid)
    f = ROOT / "problemsets" / "seusa-1996.yaml"
    doc = yaml.safe_load(f.read_text())
    names = [p["name"] for p in doc["problems"]]
    if names != ORDER or doc["count"] != 9:
        assert sorted(names) == sorted(ORDER), names
        doc["problems"].sort(key=lambda p: ORDER.index(p["name"]))
        doc["count"] = 9
        doc.pop("complete", None)
        doc["provenance"].append(NOTE)
        f.write_text(dump_set(doc))
        changed.append("seusa-1996")
    print("changed: " + ", ".join(changed) if changed else "nothing to do")
    return 0


if __name__ == "__main__":
    sys.exit(main())
