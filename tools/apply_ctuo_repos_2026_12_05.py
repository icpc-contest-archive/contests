#!/usr/bin/env python3
"""CTU Open problem repos, 2026-12-05.

The material linked from contest.felk.cvut.cz/<YY>prg/ (statements, in/out files, solutions, archives)
was fetched into icpc-problem-archive/ctuo-<year> and sorted. This sets `repo:` and the four holdings
on every ctuo set whose repo exists, read off the repo's status.yaml. A holding the catalogue already
records at a higher level (a package known from the progress sheet that is not in the repo yet) is kept.

    ICPC_PROBLEM_ARCHIVE=~/GitHub/icpc-problem-archive python3 tools/apply_ctuo_repos_2026_12_05.py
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
NOTE = "(CTU Open repos 2026-12-05)"


def main() -> int:
    n = 0
    for f in sorted(PS.glob("ctuo-*.yaml")):
        doc = yaml.safe_load(f.read_text())
        repo = doc["id"]
        sf = ARCHIVE / repo / "status.yaml"
        if not sf.exists():
            continue
        st = yaml.safe_load(sf.read_text()) or {}
        probs = st.get("problems") or []
        cnt = doc.get("count")
        k = {"statement": sum(1 for e in probs if e.get("statement")), "data": sum(1 for e in probs if e.get("data")),
             "solutions": sum(1 for e in probs if e.get("solutions")),
             "package": sum(1 for e in probs if e.get("package") in ("complete", "verified"))}
        new = {"repo": f"icpc-problem-archive/{repo}"}
        counts = {}
        for kind, v in k.items():
            new[kind] = "full" if cnt and v >= cnt else ("none" if v == 0 else "partial")
            if new[kind] == "partial":
                counts[kind] = v
        before = {x: doc.get(x) for x in (*new, "counts")}
        rank = {None: 0, "none": 0, "partial": 1, "full": 2}
        old_counts = doc.get("counts") or {}
        for kind in k:
            old = doc.get(kind)
            if rank[old] > rank[new[kind]] or (old == "partial" == new[kind] and old_counts.get(kind, 0) > counts[kind]):
                new[kind] = old
                counts.pop(kind, None)
                if old == "partial" and kind in old_counts:
                    counts[kind] = old_counts[kind]
        doc.update(new)
        if counts:
            doc["counts"] = counts
        else:
            doc.pop("counts", None)
        if before != {x: doc.get(x) for x in (*new, "counts")}:
            p = doc.setdefault("provenance", [])
            line = f"repo and holdings read off icpc-problem-archive/{repo}/status.yaml {NOTE}"
            if line not in p:
                p.append(line)
            f.write_text(dump_set(doc))
            n += 1
            print(repo, {x: doc.get(x) for x in ("statement", "data", "solutions", "package")}, counts or "")
    print(f"repo and holdings set on {n} sets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
