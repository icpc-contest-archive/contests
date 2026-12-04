#!/usr/bin/env python3
"""Problem uuids from the scan of the icpc/* North America repos (2026-12-04).

data/na-repo-uuids-2026-12-04.json lists, per problem, the uuid and where it comes from:
  - the package's own uuid where it is a good one (mcpc-1993, mcpc-2015)
  - the Kattis export of 2026-11-01 for ecna-2019 (held back then over the problem count)
  - a new uuid where the package carried a template uuid shared by many problems
    (mcpc-1996 to -1999, mcpc-2003); the same uuid is written into the package in icpc/mcna
  - the package's uuid for the Mid-Central problems that are not on Kattis and so have no other
    (mcpc-1995, -2001, -2002, -2005 to -2007, -2010 to -2012)
  - Prime Powers of 2025 (Fredrik's word on which of two uuids is right)
  - ecna-2024: the uuids east-na-2024 has for the same problems; tools/unify_shared_problems.py
    then gives the two sets' rows one problem id each
  - the Kattis database (Fredrik's lookup of 2026-12-04) for ecna-2022, nena-2022, rmc-2022,
    Batter Up of mcpc-2017, mcpc-2026 and ncna-2026 (the packages of the last two carry the same)
  - a new uuid for the four problems only gny-2023 sat, which are not on Kattis

`new_problems` in the data file are problems the Mid-Central lists lacked (all of mcpc-1994, one or two
of mcpc-2002, -2005, -2006, -2010, -2012): the packages in icpc/mcna give title, uuid and letter.

A problem that already has a uuid is left alone. Run once from the contests repo root; validate afterwards.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

DATA = ROOT / "data" / "na-repo-uuids-2026-12-04.json"
NOTE = "uuids from the icpc/* North America repos (tools/apply_na_repo_uuids_2026_12_04.py, 2026-12-04)"

NOTE2 = "problems missing from the list added from the packages in icpc/mcna: titles, uuids, letters (tools/apply_na_repo_uuids_2026_12_04.py, 2026-12-04)"


def main() -> int:
    rows = json.loads(DATA.read_text())["rows"]
    by_id = {r["id"]: r["uuid"] for r in rows}
    n = kept = 0
    for f in sorted((ROOT / "problemsets").glob("*.yaml")):
        doc = yaml.safe_load(f.read_text())
        changed = False
        for p in doc.get("problems") or []:
            u = by_id.get(p["id"])
            if not u:
                continue
            if p.get("uuid"):
                kept += p["uuid"].lower() != u
                continue
            p["uuid"] = u
            changed = True
            n += 1
        if changed:
            prov = doc.setdefault("provenance", [])
            if NOTE not in prov:
                prov.append(NOTE)
            f.write_text(dump_set(doc))
    print(f"{n} uuids attached; {kept} problems kept another uuid")
    added = 0
    by_set: dict[str, list[dict]] = {}
    for r in json.loads(DATA.read_text()).get("new_problems", []):
        by_set.setdefault(r["set"], []).append(r)
    for sid, rs in sorted(by_set.items()):
        f = ROOT / "problemsets" / f"{sid}.yaml"
        doc = yaml.safe_load(f.read_text())
        probs = doc.setdefault("problems", [])
        entry = next(e for e in doc["contests"] if e["contest"] == sid)
        letters = entry.setdefault("letters", {})
        have = {p.get("uuid", "").lower() for p in probs}
        for r in rs:
            if r["uuid"] in have:
                continue
            assert r["letter"] not in letters, (sid, r["letter"])
            pid = "p-" + hashlib.sha1(r["uuid"].lower().encode()).hexdigest()[:8]
            probs.append({"id": pid, "uuid": r["uuid"], "name": r["name"]})
            letters[r["letter"]] = pid
            added += 1
        entry["letters"] = dict(sorted(letters.items()))
        order = {v: k for k, v in entry["letters"].items()}
        probs.sort(key=lambda p: order.get(p["id"], "~"))
        if len(probs) == doc.get("count"):
            doc.pop("complete", None)
        prov = doc.setdefault("provenance", [])
        if NOTE2 not in prov:
            prov.append(NOTE2)
        f.write_text(dump_set(doc))
    print(f"{added} problems added to the lists")
    return 0


if __name__ == "__main__":
    sys.exit(main())
