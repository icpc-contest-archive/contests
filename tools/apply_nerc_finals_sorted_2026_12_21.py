#!/usr/bin/env python3
"""NERC finals: holdings after the jury archives were sorted in the problem repos (2026-12-21).

neerc-2016, nerc-2017, nerc-2019, nerc-2020, nerc-online-2020: every test with its answer, and the jury's solutions.
nerc-2021, nerc-2022, nerc-2024: the jury's solutions, but the archives hold only the hand-written tests; the
others are made by the generators. `data` is partial there, without a count: no problem's tests are complete.
A second run changes nothing.

    python3 tools/apply_nerc_finals_sorted_2026_12_21.py
"""
import re
from pathlib import Path

PS = Path(__file__).resolve().parent.parent / "problemsets"
FULL = ["neerc-2016", "nerc-2017", "nerc-2019", "nerc-2020", "nerc-online-2020"]
HAND = {"nerc-2021": "31 of 533", "nerc-2022": "55 of 832", "nerc-2024": "63 of 1436"}

for sid in [*FULL, *HAND]:
    f = PS / f"{sid}.yaml"
    old = t = f.read_text()
    data = "full" if sid in FULL else "partial"
    t = re.sub(r"^data: none$", f"data: {data}", t, count=1, flags=re.M)
    t = re.sub(r"^solutions: none$", "solutions: full", t, count=1, flags=re.M)
    line = f"- data and solutions sorted from the jury archive in icpc-problem-archive/{sid} (2026-12-21)"
    if sid in HAND:
        line = (f"- solutions sorted from the jury archive in icpc-problem-archive/{sid}; its tests are only the hand-written ones, "
                f"{HAND[sid]}, the rest come from the generators (2026-12-21)")
    if line not in t:
        assert re.search(r"^provenance:\n(?:- .*\n(?:  .*\n)*)+\Z", t, re.M), sid
        t += line + "\n"
    if t != old:
        f.write_text(t)
        print("changed", sid)
