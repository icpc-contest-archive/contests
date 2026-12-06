#!/usr/bin/env python3
"""Unused problems, 2026-12-06.

A problem the judges prepared but that was not used in the contest is not one of the set's problems, yet it
is in the statement or among the packages. It goes in `unused:` on the set (same fields as a problem), so it
stays listed and linked without being counted. First cases: wf-1983 problems 7 and 8 (both sheets are marked
"Not used"; the cover says six problems) and vietnam-national-2018 "Cotton wedding" (in the Kattis export,
not in the contest).

    python3 tools/apply_unused_problems_2026_12_06.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

PS = ROOT / "problemsets"
NOTE = "(unused problems 2026-12-06)"
ADD = {"wf-1983": [{"id": "p-1b519c4a", "uuid": "a1fa782c-e618-46f7-884f-fc9836f50221", "name": "Polynomial Multiplication"},
                   {"id": "p-ae31f687", "uuid": "90173a4b-ed47-458f-a051-58a523f23806", "name": "Binary Game Trees"}]}
MOVE = {"vietnam-national-2018": ["Cotton wedding"]}
WHY = {"wf-1983": "problems 7 and 8 of the booklet, marked 'Not used' on the sheets, listed under unused",
       "vietnam-national-2018": "Cotton wedding was prepared but not used in the contest (it is not on the contest's problem page): moved to unused"}


def main() -> int:
    for sid in sorted(set(ADD) | set(MOVE)):
        f = PS / f"{sid}.yaml"
        s = yaml.safe_load(f.read_text())
        if any(NOTE in p for p in s.get("provenance") or []):
            continue
        unused = list(s.get("unused") or []) + ADD.get(sid, [])
        for name in MOVE.get(sid, []):
            hit = [p for p in s["problems"] if p["name"] == name]
            if len(hit) != 1:
                sys.exit(f"{sid}: {name} not found once")
            s["problems"].remove(hit[0])
            unused.append(hit[0])
            for c in s.get("contests") or []:
                if isinstance(c.get("letters"), dict):
                    c["letters"] = {k: v for k, v in c["letters"].items() if v != hit[0]["id"]}
            if isinstance(s.get("count"), int) and s["count"] == len(s["problems"]) + 1:
                s["count"] = len(s["problems"])
        s["unused"] = unused
        if s.get("complete") is False and len(s["problems"]) == s.get("count"):
            del s["complete"]
        s.setdefault("provenance", []).append(f"{WHY[sid]} {NOTE}")
        f.write_text(dump_set(s))
        print(sid, "unused:", [p["name"] for p in unused], "count", s.get("count"), "problems", len(s["problems"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
