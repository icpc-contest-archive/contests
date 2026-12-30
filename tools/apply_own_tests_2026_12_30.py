#!/usr/bin/env python3
"""Sets whose test data was written for the packages, not by the judges (packages pulled 2026-12-29).

A complete package counts as data and solutions held (DEFINITIONS.md), so these sets read `data: full`. That the
judges' own tests are still missing is said in the set's provenance, and problem by problem in
data/tests-written-for-packages-2026-12-30.json (read off the READMEs and report.md files of the problem repos).
A second run changes nothing.

    python3 tools/apply_own_tests_2026_12_30.py [--write]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_sets  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

DATA = ROOT / "data" / "tests-written-for-packages-2026-12-30.json"

if __name__ == "__main__":
    sets, n = load_sets(), 0
    for sid, ids in json.loads(DATA.read_text())["sets"].items():
        doc = sets[sid]
        total = len(doc["problems"])
        part = "any problem" if len(ids) == total else f"{len(ids)} of the {total} problems"
        line = f"no official test data is held for {part}: the tests were written for the packages (repo README, 2026-12-29)"
        if line in doc.setdefault("provenance", []):
            continue
        doc["provenance"].append(line)
        n += 1
        if "--write" in sys.argv:
            (ROOT / "problemsets" / f"{sid}.yaml").write_text(dump_set(doc), encoding="utf-8")
    print(n, "sets changed")
