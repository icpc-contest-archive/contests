#!/usr/bin/env python3
"""lethbridge-2013: Division 2's D (Channel Surfing) and E (Warmer or Colder) are problems of their own, not
Division 1's D and C (2026-12-14, Fredrik: "fix the lethbridge-2013 issue"). The two statements differ:
Channel Surfing in Division 2 has bounds of 100 and asks only whether channel y can be reached (Possible /
Impossible), Division 1 asks for the fewest button presses with bounds of a million; Warmer or Colder in
Division 2 gives y0 and has bounds of 10^5 instead of 10^15. The repo packages them as channelsurfingeasy and
warmerorcoldereasy. Count 7 -> 9. A second run changes nothing.

    python3 tools/apply_lethbridge_2013_division_2_2026_12_14.py
"""
import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

f = ROOT / "problemsets" / "lethbridge-2013.yaml"
doc = yaml.safe_load(f.read_text())
new = {"D": ("e365c9d5-7053-4b71-87d9-6a164c996ea7", "Channel Surfing (Division 2)", "channelsurfingeasy"),
       "E": ("9d70ad7e-3cdc-49b1-90e7-174f649dd42b", "Warmer or Colder (Division 2)", "warmerorcoldereasy")}
rows = doc["problems"]
div2 = doc["contests"][0]["divisions"]["Division 2"]
for letter, (u, name, sn) in new.items():
    pid = "p-" + hashlib.sha1(u.encode()).hexdigest()[:8]
    if not any(r["id"] == pid for r in rows):
        rows.append({"id": pid, "uuid": u, "name": name, "short_name": sn})
    div2[letter] = pid
doc["count"] = len(rows)
line = ("Division 2's D and E are their own problems, not Division 1's D and C: the statements differ in task "
        "and bounds (count 7 -> 9, 2026-12-14)")
if line not in doc["provenance"]:
    doc["provenance"].append(line)
f.write_text(dump_set(doc))
