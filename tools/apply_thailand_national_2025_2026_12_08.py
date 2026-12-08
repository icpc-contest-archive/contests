#!/usr/bin/env python3
"""thailand-national-2025: the eight problems the catalogue lacked, 2026-12-08.

The set's list came from Codeforces gym 106069, which is marked "(Partial)" and holds six problems (D, E, F, G,
H, L). The gym's attachment has the contest's fourteen statements, A-N, each headed "ICPC Thailand National
Contest 2025, September 7, 2025 @ KMITL" (the catalogue's contest: KMITL, 7 September 2025). The other eight
are added from the problem repo's status.yaml, which was written from those statements.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_thailand_national_2025_2026_12_08.py
"""
from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set, norm  # noqa: E402

SID = "thailand-national-2025"
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
NOTE = "(thailand-national-2025 statements 2026-12-08)"


def main() -> int:
    f = ROOT / "problemsets" / f"{SID}.yaml"
    s = yaml.safe_load(f.read_text())
    if any(NOTE in p for p in s.get("provenance") or []):
        return 0
    status = yaml.safe_load((ARCHIVE / SID / "status.yaml").read_text())
    letters = s["contests"][0]["letters"]
    by_id = {p["id"]: p for p in s["problems"]}
    out, added = [], []
    for e in sorted(status["problems"], key=lambda e: str(e["label"])):
        lab, name = str(e["label"]), str(e["name"])
        if lab in letters:
            p = by_id[letters[lab]]
            if norm(p["name"]) != norm(name):
                sys.exit(f"{lab}: catalogue has {p['name']!r}, repo has {name!r}")
        else:
            p = {"id": "p-" + hashlib.sha1(f"{SID}|{lab}|{name}".encode()).hexdigest()[:8], "name": name}
            letters[lab] = p["id"]
            added.append(f"{lab} {name}")
        out.append(p)
    s["contests"][0]["letters"] = dict(sorted(letters.items()))
    s["problems"] = out
    s["count"] = len(out)
    s.pop("complete", None)
    s["repo"] = f"icpc-problem-archive/{SID}"
    s["statement"] = "full"
    s.setdefault("provenance", []).append(
        "problems " + ", ".join(a.split(" ")[0] for a in added) + " added from the contest's own per-problem statements "
        "(attachment of Codeforces gym 106069, headed 'ICPC Thailand National Contest 2025, September 7, 2025 @ KMITL'), "
        f"held in the problem repo; the gym itself holds only six of the fourteen {NOTE}")
    f.write_text(dump_set(s))
    print(len(out), "problems; added:", added)
    return 0


if __name__ == "__main__":
    sys.exit(main())
