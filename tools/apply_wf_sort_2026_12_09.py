#!/usr/bin/env python3
"""World Finals sort pass, 2026-12-09 (project doc reports/wf-sort-2026-12-09.md).

For each set id given: `repo:` points at the set's own repo and the four holdings are read off the repo's
status.yaml, by the rules of tools/apply_repo_holdings_2026_12_08.py (a holding the catalogue already
records at a higher level is kept). Letters the catalogue lacked are filled in from LETTERS below, which
were read from the statements. A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_wf_sort_2026_12_09.py [--dry-run] wf-2014 ...
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

PS = ROOT / "problemsets"
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
NOTE = "(World Finals sort pass 2026-12-09)"
KINDS = ("statement", "data", "solutions", "package")
RANK = {None: 0, "none": 0, "partial": 1, "full": 2}
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

# set -> {letter: short_name}, read from statements/<set>.pdf in the repo
LETTERS = {
    "wf-2012": {"C": "bustour", "D": "fibonacci", "F": "keys", "H": "roomservice", "I": "safebet", "J": "flightpath",
                "K": "stacking"},
    "wf-2013": {"D": "factors", "G": "maptiles", "H": "matryoshka", "J": "pollution"},
    "wf-2014": {"I": "sensor", "K": "surveillance"},
    "wf-2015": {"G": "pipe", "L": "weather"},
    "wf-2016": {"B": "branch", "G": "oil2"},
    "wf-2024": {"A": "billboards", "G": "kindergarten2", "L": "whereaminow"},
}


def main() -> int:
    dry = "--dry-run" in sys.argv
    for sid in [a for a in sys.argv[1:] if not a.startswith("--")]:
        f = PS / f"{sid}.yaml"
        doc = yaml.load(f.read_text(), Loader=LOADER)
        before = yaml.safe_dump(doc, sort_keys=False)
        probs = (yaml.load((ARCHIVE / sid / "status.yaml").read_text(), Loader=LOADER) or {}).get("problems") or []
        cnt = doc.get("count")
        k = {"statement": sum(1 for e in probs if e.get("statement")), "data": sum(1 for e in probs if e.get("data")),
             "solutions": sum(1 for e in probs if e.get("solutions")),
             "package": sum(1 for e in probs if e.get("package") in ("complete", "verified"))}
        new, counts = {"repo": f"icpc-problem-archive/{sid}"}, {}
        for kind, v in k.items():
            new[kind] = "full" if cnt and v >= cnt else ("none" if v == 0 else "partial")
            if new[kind] == "partial":
                counts[kind] = v
        old_counts = doc.get("counts") or {}
        for kind in KINDS:
            old = doc.get(kind)
            if RANK[old] > RANK[new[kind]] or (old == "partial" == new[kind] and old_counts.get(kind, 0) > counts[kind]):
                new[kind] = old
                counts.pop(kind, None)
                if old == "partial" and kind in old_counts:
                    counts[kind] = old_counts[kind]
        doc.update(new)
        if counts:
            doc["counts"] = counts
        else:
            doc.pop("counts", None)
        lines = [f"repo and holdings read off icpc-problem-archive/{sid}/status.yaml {NOTE}"]
        by_short = {p.get("short_name"): p["id"] for p in doc.get("problems") or []}
        added = []
        for c in doc.get("contests") or []:
            if c.get("contest") != sid or sid not in LETTERS:
                continue
            letters = dict(c.get("letters") or {})
            for letter, short in LETTERS[sid].items():
                if letter not in letters:
                    letters[letter] = by_short[short]
                    added.append(letter)
            c["letters"] = dict(sorted(letters.items()))
        if added:
            lines.append(f"letters {', '.join(added)} read from the statement in icpc-problem-archive/{sid} {NOTE}")
        if yaml.safe_dump(doc, sort_keys=False) == before:
            print(f"{sid}: no change")
            continue
        p = doc.setdefault("provenance", [])
        for line in lines:
            if line not in p:
                p.append(line)
        print(f"{sid}: repo {doc['repo']}, " + ", ".join(f"{x} {doc.get(x)}" for x in KINDS)
              + (f", letters added {added}" if added else ""))
        if not dry:
            f.write_text(dump_set(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
