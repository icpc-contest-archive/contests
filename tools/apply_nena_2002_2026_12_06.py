#!/usr/bin/env python3
"""NENA 2002: the set we held is the Eastern Preliminary's, 2026-12-06.

The statement filed as nena-2002 is headed "Eastern Preliminary: Western New England College, Springfield, MA,
October 19, 2002": it is the set of nena-central-2002. The regional final's set is the document linked as
"Problem Set for finals" on cs.wsc.ma.edu/~larry/acm/problems.html (RIT_Contest_Questions_2002.pdf, written
13 November 2002): its problems 1-7 are the seven columns of the final scoreboard (Poly, Space, DNA, Roots,
Elect, City, Mugs). This moves the seven problems to a new set nena-central-2002, gives nena-2002 the final's
eight problems, and moves the preliminary's statement source to its own contest.

    python3 tools/apply_nena_2002_2026_12_06.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "tools/apply_nena_2002_2026_12_06.py"
PS = ROOT / "problemsets"
NOTE = "(nena-2002 fix 2026-12-06)"
WNEC = "http://icpc.baylor.edu/past/icpc2003/regionals/Reports/cs.wsc.ma.edu/_larry/acm/WNECACM02Problems.pdf"
RIT = "http://cs.wsc.ma.edu/~larry/acm/RIT_Contest_Questions_2002.pdf"
FINAL = ["Polynomials", "To Boldly Go", "Fragment Reassembly", "Primitive Roots", "Election Day",
         "Fighting City Hall", "Octoberfest in Outer Swabonia", "The Tower of Babble"]


def main() -> int:
    f = PS / "nena-2002.yaml"
    old = yaml.safe_load(f.read_text())
    if any(NOTE in p for p in old.get("provenance") or []):
        return 0
    # the preliminary's set: the seven problems keep their ids
    prelim = {"id": "nena-central-2002", "repo": "icpc-problem-archive/nena-central-2002", "count": old["count"],
              "statement": "full", "data": "none", "solutions": "none", "package": "none",
              "contests": [{"contest": "nena-central-2002", "letters": old["contests"][0]["letters"]}],
              "problems": old["problems"],
              "provenance": [p for p in old["provenance"] if "progress sheet" not in p] + [
                  "these problems were filed as nena-2002 until 2026-12-06; the statement is headed 'Eastern "
                  f"Preliminary: Western New England College, Springfield, MA, October 19, 2002' {NOTE}"]}
    (PS / "nena-central-2002.yaml").write_text(dump_set(prelim))
    probs = [{"id": "p-" + hashlib.sha1(f"nena-2002|{i}|{n}".encode()).hexdigest()[:8], "name": n}
             for i, n in enumerate(FINAL, 1)]
    final = {"id": "nena-2002", "repo": "icpc-problem-archive/statement-only", "count": len(probs),
             "statement": "full", "data": "none", "solutions": "none", "package": "none",
             "contests": [{"contest": "nena-2002", "letters": {str(i): p["id"] for i, p in enumerate(probs, 1)}}],
             "problems": probs,
             "provenance": ["ICPC Problem Archive progress sheet (2026-11-01)",
                            f"problems read from the regional final's statement {RIT} (Wayback 20031105062434), linked as "
                            "'Problem Set for finals'; problems 1-7 are the seven columns of the final scoreboard, problem 8 "
                            f"(The Tower of Babble) has no column there {NOTE}"]}
    f.write_text(dump_set(final))

    series = cat.load_series()
    nena = next(c for c in series["nena"]["contests"] if c["id"] == "nena-2002")
    src = next(s for s in nena["sources"] if s["url"] == WNEC)
    nena["sources"].remove(src)
    nena["sources"].append({"url": RIT, "roles": ["problemset"], "contains": ["statement"], "as_of": "20031105062434"})
    nena.setdefault("provenance", []).append(
        f"the statement {WNEC} is the Eastern Preliminary's and moved to nena-central-2002; the final's statement is {RIT} {NOTE}")
    cen = next(c for c in series["nena-central"]["contests"] if c["id"] == "nena-central-2002")
    cen.setdefault("sources", []).append(src)
    cen["problems"] = {"set": "nena-central-2002"}
    cen.setdefault("provenance", []).append(f"statement and problem set moved here from nena-2002 {NOTE}")
    cat.dump_series("nena", series["nena"], TOOL)
    cat.dump_series("nena-central", series["nena-central"], TOOL)
    print("nena-2002:", len(probs), "problems; nena-central-2002:", prelim["count"], "problems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
