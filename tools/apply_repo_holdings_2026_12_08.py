#!/usr/bin/env python3
"""Catalogue catches up with the problem repos, 2026-12-08 (reports/catalogue-vs-problem-repos-scan-2026-12-08.md).

For every problem set:
  - a repo folder of the set's own id with a status.yaml: `repo:` is set to it and the four holdings are
    read off the status.yaml (a problem counts for statement, data, solutions when its list is not empty,
    for package when it is complete or verified; full when the number reaches the set's count); where the
    status.yaml lists no statement but statements/ holds the document for the whole set, statement is full.
A partial statement stays partial where the set's problem list is not complete (`complete: false`, as nkp-1994).
Data that is partial with no count stays so: somebody saw that not every test is held (the rest are generated
at judging time), and a count of the problems with any test would say more than we know.
Data that is partial by a count of problems becomes full when every problem has a package: a package holds its data.
Sets that keep per-problem `have` rows get the same additions there.
A holding the catalogue already records at a higher level is kept (a package known from the progress
sheet that is not in the repo yet). Nothing else is touched. A second run changes nothing.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_repo_holdings_2026_12_08.py [--dry-run]
"""
from __future__ import annotations

import os
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

PS = ROOT / "problemsets"
ARCHIVE = Path(os.environ.get("ICPC_PROBLEM_ARCHIVE", Path.home() / "GitHub" / "icpc-problem-archive"))
NOTE = "(repo scan 2026-12-08)"
KINDS = ("statement", "data", "solutions", "package")
RANK = {None: 0, "none": 0, "partial": 1, "full": 2}
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def main() -> int:
    dry = "--dry-run" in sys.argv
    tally: Counter = Counter()
    for f in sorted(PS.glob("*.yaml")):
        doc = yaml.load(f.read_text(), Loader=LOADER)
        sid = doc["id"]
        rid = sid if (ARCHIVE / sid).is_dir() else (doc.get("repo") or sid).split("/")[-1]   # tehran-first-round-2002's repo has another name
        sf = ARCHIVE / rid / "status.yaml"
        before = {x: doc.get(x) for x in ("repo", *KINDS, "counts")}
        setdoc = False
        rows_changed = False
        if sf.exists():
            probs = (yaml.load(sf.read_text(), Loader=LOADER) or {}).get("problems") or []
            cnt = doc.get("count")
            k = {"statement": sum(1 for e in probs if e.get("statement")), "data": sum(1 for e in probs if e.get("data")),
                 "solutions": sum(1 for e in probs if e.get("solutions")),
                 "package": sum(1 for e in probs if e.get("package") in ("complete", "verified"))}
            new = {"repo": f"icpc-problem-archive/{rid}"}
            counts = {}
            for kind, v in k.items():
                new[kind] = "full" if cnt and v >= cnt else ("none" if v == 0 else "partial")
                if new[kind] == "partial":
                    counts[kind] = v
            sd = ARCHIVE / rid / "statements"
            if k["statement"] == 0 and sd.is_dir() and any(q.name == sid or q.stem == sid for q in sd.iterdir()):
                new["statement"] = "full"   # the document for the whole set, no per-problem entries yet
                setdoc = True
            old_counts = doc.get("counts") or {}
            for kind in KINDS:
                old = doc.get(kind)
                if kind == "data" and old == "partial" and new[kind] == "full" and not (kind in old_counts and new["package"] == "full"):
                    new[kind] = old   # a problem with any test counts above; that not every input is held was checked by hand
                    if kind in old_counts:
                        counts[kind] = old_counts[kind]
                    continue
                if kind == "statement" and old == "partial" and new[kind] == "full" and doc.get("complete") is False:
                    new[kind] = old   # every listed problem is held, but the list itself lacks some
                    if kind in old_counts:
                        counts[kind] = old_counts[kind]
                    continue
                if kind == "data" and old == "partial" == new[kind] and kind not in old_counts:
                    counts.pop(kind, None)   # partial without a count was judged by hand
                    continue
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
            # per-problem `have` rows, where the set keeps them: add what the repo holds for the problem
            norm = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())  # noqa: E731
            by = {}
            for e in probs:
                for key in (e.get("short_name"), norm(e.get("name"))):
                    if key:
                        by.setdefault(key, e)
            rows = doc.get("problems") or []
            if rows and all("have" in r for r in rows):
                for r in rows:
                    e = by.get(r.get("short_name")) or by.get(norm(r.get("name")))
                    if not e:
                        continue
                    held = {"statement": bool(e.get("statement")), "data": bool(e.get("data")), "solutions": bool(e.get("solutions")),
                            "package": e.get("package") in ("complete", "verified")}
                    have = list(r.get("have") or [])
                    for kind in KINDS:
                        if held[kind] and kind not in have:
                            have.append(kind)
                            rows_changed = True
                    r["have"] = [x for x in ("statement", "data", "input_validator", "output_validator", "solutions", "package") if x in have]
            line = f"repo and holdings read off icpc-problem-archive/{rid}/status.yaml {NOTE}"
            if setdoc:
                line = f"repo set; the statement is the whole-set document in icpc-problem-archive/{rid}/statements {NOTE}"
            what = "own repo"
        else:
            continue
        after = {x: doc.get(x) for x in ("repo", *KINDS, "counts")}
        if before == after and not rows_changed:
            continue
        tally[what] += 1
        if before["repo"] != after["repo"]:
            tally[f"{what}: repo field {'set' if not before['repo'] else 'changed'}"] += 1
        for kind in KINDS:
            if RANK[after[kind]] > RANK[before[kind]]:
                tally[f"{kind} raised"] += 1
        p = doc.setdefault("provenance", [])
        if line not in p:
            p.append(line)
        if not dry:
            f.write_text(dump_set(doc))
    for key in sorted(tally):
        print(f"{tally[key]:5d}  {key}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
