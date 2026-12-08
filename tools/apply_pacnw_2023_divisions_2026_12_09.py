#!/usr/bin/env python3
"""pacnw-2023: both divisions read off the problem sets (2026-12-09).

The set listed Division 1's 13 problems and a count of 26. The two problem sets (held as
icpc-problem-archive/statement-only/pacnw-2023-division-1.pdf and -division-2.pdf) have 13
problems each, seven of them in both: 19 distinct problems.
"""
import hashlib
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import merge_problemsets as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
D2 = ["A Cappella Recording", "Champernowne Verification", "Four Die Rolls", "Ordered Problem Set", "Training",
      "Triple Sevens", "ABC String", "Acceptable Seating Arrangements", "Balanced Tree Path", "Candy Factory",
      "Item Selection", "Magic Cube", "Sequence Guessing"]
LINES = [
    "Division 2 read off its problem set http://acmicpc-pacnw.org/ProblemSet/2023/problems-D2_all.pdf (Wayback "
    "20240603153804): 13 problems, seven of them also in Division 1; count 26 → 19, distinct problems (2026-12-09)",
    "the set's statements are held as icpc-problem-archive/statement-only/pacnw-2023-division-1.pdf and "
    "pacnw-2023-division-2.pdf (2026-12-09)",
]

path = ROOT / "problemsets" / "pacnw-2023.yaml"
s = yaml.safe_load(path.read_text())
entry = s["contests"][0]
if "divisions" in entry:
    sys.exit("already done")
d1 = entry.pop("letters")
by_name = {M.norm(p["name"]): p["id"] for p in s["problems"]}
d2 = {}
for letter, name in zip("ABCDEFGHIJKLM", D2):
    pid = by_name.get(M.norm(name))
    if pid is None:
        pid = "p-" + hashlib.sha1(f"pacnw-2023|Division 2 {letter}|{name}".encode()).hexdigest()[:8]
        s["problems"].append({"id": pid, "name": name})
    d2[letter] = pid
entry["divisions"] = {"Division 1": d1, "Division 2": d2}
assert len(s["problems"]) == 19
s["count"] = 19
s.pop("complete", None)
s["repo"] = "icpc-problem-archive/statement-only"
s["statement"] = "full"
s["provenance"] += LINES
path.write_text(M.dump_set(s))
