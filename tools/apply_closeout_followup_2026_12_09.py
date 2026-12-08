#!/usr/bin/env python3
"""Three follow-ups of 2026-12-09 (reports/problem-repo-closeout-2026-12-08.md, taiwan-ncpc-repos-2026-12-09.md).

- ethiopia-2019: the frozen scoreboard is held as the PDF itself (the copy of 2026-11-23 is GitHub's
  viewer page).
- taiwan-1999: both problem set addresses give the same file, cut at 11,387 of 74,390 bytes, in every
  Wayback snapshot; the sources say so.
- taiwan-ncpc-2006 and -2007: the repos hold only the application division's reference files.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import merge_problemsets as M  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TOOL = "apply_closeout_followup_2026_12_09.py"
series = load_series()

doc = series["ethiopia"]
c = next(c for c in doc["contests"] if c["id"] == "ethiopia-2019")
s = next(x for x in c["sources"] if x["url"].endswith("scoreboard_ethiopia.pdf"))
new = "ethiopia/ethiopia-2019/frozen_scoreboard/20261209-live-ef4a6ec4/scoreboard_ethiopia.pdf"
if new not in s["archived"]:
    s["archived"].append(new)
dump_series("ethiopia", doc, TOOL)

doc = series["taiwan"]
c = next(c for c in doc["contests"] if c["id"] == "taiwan-1999")
NOTE = ("the file is cut off: 11,387 of the 74,390 bytes its own header gives; every Wayback snapshot of this address "
        "and of the other problem set address has the same cut file (CDX digest AJGN2WDI…, checked 2026-12-09), so the "
        "statement is not held")
for x in c["sources"]:
    if x["url"].lower().endswith(("taipei.pdf", "taipei99/problems.pdf")):
        x["note"] = NOTE
dump_series("taiwan", doc, TOOL)

for y, n in (("2006", "95"), ("2007", "96")):
    path = ROOT / "problemsets" / f"taiwan-ncpc-{y}.yaml"
    d = yaml.safe_load(path.read_text())
    line = (f"the repo holds only the application division's reference files of {y}: the documents {n}A.pdf, {n}B.pdf and "
            f"{n}C.pdf on the organisers' site are the 2005 documents (the same bytes or text as 94A-C.pdf, also in the "
            f"Wayback copies of 2021) and were removed from the repo (2026-12-09)")
    if line not in d["provenance"]:
        d["provenance"].append(line)
    path.write_text(M.dump_set(d))
