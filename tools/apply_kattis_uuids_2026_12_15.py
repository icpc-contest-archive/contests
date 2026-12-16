#!/usr/bin/env python3
"""Kattis UUIDs for catalogue problems, and the practice problems of the problem repos (rulings of 2026-12-15).

data/kattis-uuids-2026-12-15.json lists, per problem, the Kattis uuid and how the problem was matched (its
Kattis link; title, contest and year). Where a problem had another uuid, Kattis's replaces it (ruling of
2026-12-14). `practice` in the same file is read off `practice-problems` in the repos' status.yaml.

Run from the contests repo root, then tools/unify_shared_problems.py: rows that now carry one uuid under two
ids become one problem. A second run changes nothing.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_sets  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402


def main() -> int:
    data = json.loads((ROOT / "data" / "kattis-uuids-2026-12-15.json").read_text(encoding="utf-8"))
    want = {r["id"]: r for r in data["uuids"]}
    sets, changed = load_sets(), set()
    added = replaced = practice = 0
    for sid, doc in sets.items():
        for sec in ("problems", "unused"):
            for k, p in enumerate(doc.get(sec) or []):
                r = want.get(p["id"])
                if not r or p.get("uuid") == r["uuid"]:
                    continue
                if p.get("uuid") != r.get("replaces"):
                    sys.exit(f"{sid} {p['id']}: uuid {p.get('uuid')}, expected {r.get('replaces')}")
                added, replaced = added + (not p.get("uuid")), replaced + bool(p.get("uuid"))
                doc[sec][k] = {"id": p["id"], "uuid": r["uuid"], **{a: b for a, b in p.items() if a not in ("id", "uuid")}}
                changed.add(sid)
    for r in data["practice"]:
        rows = sets[r["set"]].setdefault("practice", [])
        key = r.get("uuid") or f"{r['set']}|practice|{r['short_name']}"
        pid = "p-" + hashlib.sha1(key.encode()).hexdigest()[:8]
        if any(p["id"] == pid for p in rows):
            continue
        rows.append({"id": pid, **({"uuid": r["uuid"]} if r.get("uuid") else {}), "name": r["name"], "short_name": r["short_name"]})
        practice += 1
        changed.add(r["set"])
    for sid in sorted(changed):
        (ROOT / "problemsets" / f"{sid}.yaml").write_text(dump_set(sets[sid]), encoding="utf-8")
    print(f"{added} rows got a uuid, {replaced} rows changed theirs, {practice} practice problems added; {len(changed)} sets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
