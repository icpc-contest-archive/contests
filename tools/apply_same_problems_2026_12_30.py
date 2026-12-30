#!/usr/bin/env python3
"""Problems used in several sets, found with the packages pulled on 2026-12-29 (data/possible-same-problems-2026-12-30.json).

By the rulings of 2026-12-25 the same problem sat on one day, or used again in a practice session, is one problem:
14 pairs get one id, as tools/apply_same_problems_2026_12_25.py does it. Kinfolk is not merged (the two regionals ask for
other words in the output). Pairs that need a ruling (`WAIT`) are left alone. A second run changes nothing.

    python3 tools/apply_same_problems_2026_12_30.py [--write]
"""
import json
import sys

import apply_same_problems_2026_12_25 as A

LIST = A.ROOT / "data" / "possible-same-problems-2026-12-30.json"
WAIT = {"anagramsbystack", "nineknights", "perfectcubes", "trainswapping"}

if __name__ == "__main__":
    doc = json.loads(LIST.read_text())
    rest = [q for q in doc["pairs"] if q["short_name"] in WAIT and not q.get("ruling")]
    keep = [q for q in doc["pairs"] if str(q.get("ruling") or "").startswith("separate")]
    A.DIFFERENT = {q["short_name"]: q["ruling"] for q in keep}
    A.NOTE = "the same problem in several sets has one id (rulings of 2026-12-25; tools/apply_same_problems_2026_12_30.py)"

    class Todo:   # the pairs that are ruled on; the others go back into the file untouched
        def read_text(self):
            return json.dumps({**doc, "pairs": [q for q in doc["pairs"] if q not in rest]})

        def write_text(self, t):
            done = json.loads(t)
            done["pairs"] = sorted(done["pairs"] + rest, key=lambda q: q["short_name"])
            LIST.write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n")

    A.LIST = Todo()
    sys.exit(A.main())
