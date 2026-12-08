#!/usr/bin/env python3
"""Problem lists of eight Taiwan national contests, read off the problem repos (2026-12-09).

taiwan-ncpc-2002 to 2005, 2008, 2009, 2014 and 2015: the repos' documents were read on 2026-12-09
and their status.yaml files now list the problems, with a label per programming division. This
copies the lists: divisions with their letters (or numbers), the titles as printed (Chinese ones
with the repo README's English rendering as a note), count, and statement held in full.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_taiwan_ncpc_problem_lists_2026_12_09.py
"""
import hashlib
import os
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import merge_problemsets as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", "~/GitHub/icpc-problem-archive")).expanduser()
FOUR = ["University group A", "University group B", "Junior-college group A", "Junior-college group B"]
TWO = ["Group A", "Group B"]
SETS = {"taiwan-ncpc-2002": FOUR, "taiwan-ncpc-2003": FOUR, "taiwan-ncpc-2004": TWO, "taiwan-ncpc-2005": TWO,
        "taiwan-ncpc-2008": TWO, "taiwan-ncpc-2009": TWO, "taiwan-ncpc-2014": None, "taiwan-ncpc-2015": None}
EXTRA = {"taiwan-ncpc-2002": "the university group A document has no problem G (it goes from F to H); which group the "
                             "first and the third document belong to is inferred from the order of the organisers' files",
         "taiwan-ncpc-2003": "which group the first and the third document belong to is inferred from the order of the "
                             "organisers' files"}

for sid, divs in SETS.items():
    path = ROOT / "problemsets" / f"{sid}.yaml"
    s = yaml.safe_load(path.read_text())
    if s.get("problems"):
        print(sid, "already has problems")
        continue
    status = yaml.safe_load((ARCHIVE / sid / "status.yaml").read_text())
    readme = (ARCHIVE / sid / "README.md").read_text()
    english = {m[1].strip(): m[2].strip() for m in re.finditer(r"^\| [^|]+ \| ([^|]+) \| [^|]+ \| ([^|]+) \|$", readme, re.M)}
    problems, maps = [], {d: {} for d in divs or []}
    letters = {}
    for p in status["problems"]:
        pid = "p-" + hashlib.sha1(f"{sid}|{p['label']}|{p['name']}".encode()).hexdigest()[:8]
        row = {"id": pid, "name": p["name"]}
        if p["name"] in english:
            row["notes"] = f"in English: {english[p['name']]} (our rendering)"
        problems.append(row)
        if divs:
            for d, L in zip(divs, p["label"].split("/")):
                if L != "–":
                    maps[d][L] = pid
        else:
            letters[p["label"]] = pid
    entry = next(e for e in s["contests"] if e["contest"] == sid)
    if divs:
        entry["divisions"] = {d: dict(sorted(m.items())) for d, m in maps.items()}
    else:
        entry["letters"] = letters
    s["problems"] = problems
    s["count"] = len(problems)
    s["statement"] = "full"
    if sid == "taiwan-ncpc-2002":
        s["complete"] = False
    else:
        s.pop("complete", None)
    line = (f"problems read off the documents in icpc-problem-archive/{sid} (its status.yaml and README, 2026-12-09): "
            + (f"{len(divs)} programming divisions, each with a problem set" if divs else "the programming final")
            + "; the application division's tasks are not problems and are not listed")
    if sid in EXTRA:
        line += "; " + EXTRA[sid]
    s["provenance"].append(line)
    path.write_text(M.dump_set(s))
    print(sid, len(problems), {d: len(m) for d, m in maps.items()} or len(letters))
