#!/usr/bin/env python3
"""One short name per problem, unique over the catalogue, and one problem per reused problem (rulings of 2026-12-15/16).

data/short-names-2026-12-16.json lists, per problem, the ids that are one problem, the id that stays, its short name and
uuid. Where several ids become one, every row gets the same uuid, judge links and aliases, and a row of a later
season than the problem's first set gets `reused_from`. Run from the contests repo root; a second run changes nothing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_sets  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

SECTIONS = ("problems", "unused", "practice")


def main() -> int:
    data = json.loads((ROOT / "data" / "short-names-2026-12-16.json").read_text(encoding="utf-8"))["problems"]
    sets = load_sets()
    rows: dict[str, list] = {}
    for sid, d in sets.items():
        for sec in SECTIONS:
            for p in d.get(sec) or []:
                rows.setdefault(p["id"], []).append((sid, p))
    changed, now = set(), {}
    for r in data:
        mine = [x for i in r["ids"] for x in rows.get(i, [])]
        if not mine:
            sys.exit(f"{r['keep']}: no row")
        merged = len(r["ids"]) > 1
        judges: list[dict] = []
        for _s, p in mine:
            for j in p.get("judges") or []:
                if not any((x["judge"], x["url"]) == (j["judge"], j["url"]) for x in judges):
                    judges.append(dict(j))
        if r.get("kattis"):
            url = f"https://open.kattis.com/problems/{r['kattis']}"
            if not any(j["url"] == url for j in judges):
                judges.insert(0, {"judge": "kattis", "url": url, "id": r["kattis"]})
        aliases = sorted((set(r["ids"]) | {a for _s, p in mine for a in p.get("aliases") or []}) - {r["keep"]})
        titles = {t for _s, p in mine for t in (r.get("name") or p["name"], r.get("other_name"), *(p.get("other_names") or [])) if t}
        for sid, p in mine:
            new = dict(p, id=r["keep"], short_name=r["short_name"])
            if r.get("uuid"):
                new["uuid"] = r["uuid"]
            if r.get("name"):
                new["name"] = r["name"]
            if merged or r.get("name"):
                others = sorted(titles - {new["name"]})
                if others:
                    new["other_names"] = others
            if merged or r.get("kattis"):
                if judges:
                    new["judges"] = [dict(j) for j in judges]
            if aliases:
                new["aliases"] = aliases
            if merged and sid != r["origin"] and not new.get("reused_from") and sid[-4:] != r["origin"][-4:]:
                new["reused_from"] = {"set": r["origin"]}
            if new != p:
                p.clear()
                p.update(new)
                changed.add(sid)
        now.update({i: r["keep"] for i in r["ids"] if i != r["keep"]})
    for sid, d in sets.items():
        for e in d["contests"]:
            for lm in [e.get("letters"), *(e.get("divisions") or {}).values()]:
                for k, v in (lm or {}).items():
                    if v in now:
                        lm[k] = now[v]
                        changed.add(sid)
    for sid in sorted(changed):
        (ROOT / "problemsets" / f"{sid}.yaml").write_text(dump_set(sets[sid]), encoding="utf-8")
    print(f"{len(data)} problems, {len(now)} ids replaced, {len(changed)} sets changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
