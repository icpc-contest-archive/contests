#!/usr/bin/env python3
"""Fredrik 2026-12-14 ("Agreed"): the Southeast judges' documents (serjudging.vanb.org booklets, category pages,
problem pages, editorials) of the shared South sets south-na-2020 to south-na-2026 go to every contest that used
the set (seusa, scusa, south-na and from 2022 mausa), as a shared set's documents do (ruling of 2026-12-10).
Copies each such source, with its state, to the contests of the set that lack it. Idempotent.
Usage: python3 tools/south_shared_documents_2026_12_14.py"""
import copy, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "south_shared_documents_2026_12_14.py"
ROLES = {"problemset", "problem", "editorial", "report"}


def main() -> int:
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    users = {}
    for c in byid.values():
        st = (c.get("problems") or {}).get("set")
        if st:
            users.setdefault(st, []).append(c["id"])
    touched, n = set(), 0
    for y in range(2020, 2027):
        cids = sorted(users.get(f"south-na-{y}", []))
        pool = []
        for cid in cids:
            for s in cat.sources(byid[cid]):
                if "serjudging.vanb.org" in s["url"] and ROLES & set(s.get("roles", [])) and s["url"] not in [p["url"] for p in pool]:
                    pool.append(s)
        for cid in cids:
            c = byid[cid]
            for s in pool:
                if cat.find_source(c, s["url"]):
                    continue
                t = {k: copy.deepcopy(v) for k, v in s.items() if k != "archived"}
                t["note"] = ((t.get("note") or "").rstrip() + f"; the Southeast judges' document of the shared set south-na-{y}, "
                             "cited by every contest that used it (ruling of 2026-12-14)").lstrip("; ")
                c.setdefault("sources", []).append(t)
                touched.add(where[cid]); n += 1
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], tool=TOOL)
    print(f"{n} sources copied to contests of the South sets 2020-2026, {len(touched)} series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
