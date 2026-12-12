#!/usr/bin/env python3
"""The Ural 2002 rounds' sets get their repos (tools/build_urals_2002_round_repos_2026_12_12.py): urals-round-1-2002
(no repo before) and urals-round-2-2002 (statement-only before). Both hold the statement and the judges' solutions
of all nine problems, no tests. Idempotent. Usage: python3 tools/apply_urals_2002_repos_2026_12_12.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
import merge_problemsets as mp  # noqa: E402
sets = cat.load_sets()
for r in (1, 2):
    sid = f"urals-round-{r}-2002"
    d = sets[sid]
    new = {}
    for k, v in d.items():
        if k in ("repo", "statement", "data", "solutions", "package"):
            continue
        new[k] = v
        if k == "id":
            new.update(repo=f"icpc-problem-archive/{sid}")
        if k == "count":
            new.update(statement="full", data="none", solutions="full", package="none")
    prov = [p for p in new.get("provenance", []) if "statement-only" not in p]
    line = (f"repo {sid} made 2026-12-12: the organisers' statement and solutions{r}.zip from https://sp.urfu.ru/chu/2002/ "
            "(the judges' solutions of all nine problems, checkers, the teams' sources; no tests)")
    if line not in prov:
        prov.append(line)
    new["provenance"] = prov
    (ROOT / "problemsets" / f"{sid}.yaml").write_text(mp.dump_set(new))
    print(sid, {k: new.get(k) for k in ("repo", "statement", "data", "solutions", "package")})
