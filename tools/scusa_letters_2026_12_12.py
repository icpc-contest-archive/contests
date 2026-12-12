#!/usr/bin/env python3
"""scusa-2010 and scusa-2016: the sets had labels but no letter map. The organisers' problems pages give the order:
2010 prints "A - Let's All Go to the Movies" to "H - The Most Used Primes"; 2016 numbers its problems 1 to 11
(Alley to The ABC Conjecture) and its scoreboard has columns A to K, with FizzBuzz (8) as H, solved in minutes, and
Baekjoon's copy of the contest (category 4080) has the same letters. Letters A-H and A-K follow the sets' problem
order. The repo scusa-2016 had X1 to X11; it is relabelled A to K. Idempotent. Usage: python3 tools/scusa_letters_2026_12_12.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
import merge_problemsets as mp  # noqa: E402
WHY = {"scusa-2010": "letters A-H from the organisers' problems page (ld2010.scusa.lsu.edu/problems-regional/), 2026-12-12",
       "scusa-2016": "letters A-K: the organisers' problems page numbers the problems 1-11 in this order and the scoreboard has columns A-K (FizzBuzz, 8, is H); Baekjoon's copy has the same letters (2026-12-12)"}
sets = cat.load_sets()
for sid, why in WHY.items():
    d = sets[sid]
    e = d["contests"][0]
    if e.get("letters"):
        continue
    labels = e.pop("labels")
    assert len(labels) == len(d["problems"])
    e["letters"] = {L: p["id"] for L, p in zip(labels, d["problems"])}
    d.setdefault("provenance", []).append(why)
    (ROOT / "problemsets" / f"{sid}.yaml").write_text(mp.dump_set(d))
    print(sid, e["letters"])
