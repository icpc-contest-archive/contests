#!/usr/bin/env python3
"""The rounds ruling of 2026-12-09 applied to the two other Ural Championships that ran in two rounds.

  urals-2002   6th Ural Championship: round 1 on 24 April and round 2 on 26 April 2002 (the championship's
               timetable, https://sp.urfu.ru/chu/2002/timetable.html), nine problems each. The rounds become
               urals-round-1-2002 and urals-round-2-2002 with their results pages and problem set documents;
               problems in data/urals-rounds-2026-12-09.yaml. The event's date becomes 2002-04-26, the day of
               the last round (it was 2002-04-22, the arrival day).
  urals-2004   8th Ural Championship: two rounds of ten problems (A-J each, read off the two days' standings).
               The rounds become urals-round-1-2004 and urals-round-2-2004 with their standings pages; no
               problem names and no dates are known. The 20-label set urals-2004 is retired: in the overall
               standings A-J are round 2's problems and K-T round 1's.

Built on tools/apply_rounds_2026_12_09.py. A second run changes nothing.

    python3 tools/apply_urals_rounds_2026_12_09.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rounds_2026_12_09 import PS, RULING, pid, retire, split  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_urals_rounds_2026_12_09.py"
NAME = "ICPC Ural Regional Contest"


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "urals-rounds-2026-12-09.yaml").read_text())
    series = load_series()
    touched = set()

    def k(n):
        return lambda s: any(x in s["url"] for x in (f"results{n}.html", f"problems{n}.pdf", f"standings-day{n}.html"))

    made = split(series, "urals", "urals-2002", [(1, "2002-04-24", "Round 1", k(1)), (2, "2002-04-26", "Round 2", k(2))],
                 NAME, "subregional", "Northern Eurasia")
    if made:
        touched |= {"urals", "urals-round-1", "urals-round-2"}
        base = next(c for c in series["urals"]["contests"] if c["id"] == "urals-2002")
        base["date"] = "2002-04-26"
        base["provenance"].append("date 2002-04-26: the day of the second and last round; 2002-04-22, filed before, is the arrival "
                                  "day in the championship's timetable (https://sp.urfu.ru/chu/2002/timetable.html, read 2026-12-09)")
        for n, cid in made.items():
            rows = data[cid]
            doc = {"id": cid, "count": len(rows), "contests": [{"contest": cid, "letters": {r["label"]: pid(r["uuid"]) for r in rows}}],
                   "problems": [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]} for r in rows],
                   "provenance": [f"titles and numbers read from the round's problem set document (problems{n}.pdf, held in the contest "
                                  f"archive under urals-2002); new UUIDs ({RULING})"]}
            (PS / f"{cid}.yaml").write_text(dump_set(doc))

    made = split(series, "urals", "urals-2004", [(1, None, "Round 1", k(1)), (2, None, "Round 2", k(2))],
                 NAME, "subregional", "Northern Eurasia")
    if made:
        touched |= {"urals", "urals-round-1", "urals-round-2"}
        for n, cid in made.items():
            c = next(c for c in series[f"urals-round-{n}"]["contests"] if c["id"] == cid)
            c.pop("date", None)
            doc = {"id": cid, "count": 10, "contests": [{"contest": cid, "labels": list("ABCDEFGHIJ")}],
                   "provenance": [f"ten problems A-J, read off the round's standings (VIII Ural Championship, round {n}); in the overall "
                                  f"standings these are columns {'K-T' if n == 1 else 'A-J'} ({RULING})"]}
            (PS / f"{cid}.yaml").write_text(dump_set(doc))
        retire("urals-2004")

    # the rounds of one series in order of year, linked by `next`
    for s in ("urals-round-1", "urals-round-2"):
        if s in touched:
            cs = sorted(series[s]["contests"], key=lambda c: c["id"])
            for a, b in zip(cs, cs[1:]):
                a["next"] = b["id"]
            series[s]["contests"] = cs
    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
