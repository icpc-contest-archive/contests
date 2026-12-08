#!/usr/bin/env python3
"""Match a judge's problem list to catalogue problem sets by title, one judge contest at a time.

    python3 tools/match_judge_groups.py <rows.json> <out-list.txt> [--report out.json]

<rows.json> is a list of {"id", "title", "group"}: the judge's problem id, its title, and the
judge's own grouping (the contest or source it files the problem under). For each group, every
problem set that holds at least 4 of the group's titles, covering at least 60% of the set, is a
match (the rule of the sweep of 2026-11-14); within it each problem whose title is in the group
gets that judge id. With --runs (for judges that file no source, like COJ) the grouping is made
here instead: for each set, the judge problems whose titles are in it are taken in id order, and the
longest stretch whose ids lie within twice the set's size of each other is the group. Titles are compared lower-cased with everything but letters and digits removed;
other_names count. Groups that hit a set with 2 or more titles but fall short are reported as
near misses. The list is in the format of tools/import_judge_links.py.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9Ѐ-ӿ一-鿿]", "", t.lower())


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("rows"); ap.add_argument("out"); ap.add_argument("--report"); ap.add_argument("--runs", action="store_true")
    a = ap.parse_args()
    rows = json.loads(Path(a.rows).read_text())
    sets, where = {}, collections.defaultdict(set)
    for f in sorted((ROOT / "problemsets").glob("*.yaml")):
        d = yaml.safe_load(f.read_text())
        probs = d.get("problems") or []
        if not probs:
            continue
        sets[d["id"]] = probs
        for p in probs:
            for n in [p.get("name"), *(p.get("other_names") or [])]:
                if n and len(norm(n)) >= 3:
                    where[norm(n)].add(d["id"])
    groups = collections.defaultdict(list)
    if a.runs:
        bytitle = collections.defaultdict(list)
        for r in rows:
            bytitle[norm(r["title"])].append(r)
        for sid, probs in sets.items():
            cand = sorted({int(r["id"]): r for p in probs for x in [p.get("name"), *(p.get("other_names") or [])] if x
                           for r in bytitle.get(norm(x), ())}.items())
            best, i = [], 0
            for j in range(len(cand)):
                while cand[j][0] - cand[i][0] > 2 * len(probs):
                    i += 1
                if j - i + 1 > len(best):
                    best = [r for _, r in cand[i:j + 1]]
            if len(best) >= 2:
                groups[f"run {best[0]['id']}-{best[-1]['id']} for {sid}"] = best
    else:
        for r in rows:
            groups[r["group"]].append(r)
    lines, report = {}, {"matched": [], "near": []}
    for g, rs in sorted(groups.items()):
        hits = collections.Counter(s for r in rs for s in where.get(norm(r["title"]), ()))
        for sid, n in hits.most_common():
            size = len(sets[sid])
            if n >= 4 and n >= 0.6 * size:
                byt = {}
                for r in rs:
                    byt.setdefault(norm(r["title"]), r)
                pairs = []
                for p in sets[sid]:
                    r = next((byt[norm(x)] for x in [p.get("name"), *(p.get("other_names") or [])] if x and norm(x) in byt), None)
                    if r:
                        pairs.append((str(r["id"]), p["id"][2:]))
                lines.setdefault(sid, {}).update(dict(pairs))
                report["matched"].append({"group": g, "set": sid, "titles": len(pairs), "set_size": size, "group_size": len(rs)})
            elif n >= 2:
                report["near"].append({"group": g, "set": sid, "titles": n, "set_size": size, "group_size": len(rs)})
    Path(a.out).write_text("".join(f"{sid}|" + ",".join(f"{k}={v}" for k, v in m.items()) + "\n" for sid, m in sorted(lines.items())))
    if a.report:
        Path(a.report).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(rows)} rows in {len(groups)} groups -> {sum(len(m) for m in lines.values())} links in {len(lines)} sets;"
          f" {len(report['near'])} near misses")
    return 0


if __name__ == "__main__":
    sys.exit(main())
