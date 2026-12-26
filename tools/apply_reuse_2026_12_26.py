#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-25 (evening) on problems used in several sets. A second run changes nothing.

  - Classy is split again: rmc-2015 rewrote the input and output, so it keeps `classy` and Kattis's UUID; pacnw-2015 and
    seusa-2015 share `classy2` with the UUID of pacnw-2015's package;
  - Teleférico, a warm-up problem of the Brazilian first phase in 2017, 2019 and 2020 (same text, the same 49 tests), is one;
  - werc-1992 had no problems of its own: Permalex, Bridge Hands, Amazing and All Squares are nzpc-1992's, Caesar Cypher,
    Orchard Trees, Bandwidth and Student Grants nzpc-1991's (85-97% the same words); the set gets `reused: true`;
  - seerc-1994's PERMALEX has the text of seusa-1991's Permalex. nzpc-1992's Permalex is worded differently and stays apart.

    python3 tools/apply_reuse_2026_12_26.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import json  # noqa: E402

import merge_problemsets as M  # noqa: E402
from catalogue import load_sets  # noqa: E402

SECS = ("problems", "unused", "practice")
NOTE = "problems used in several sets, ruled on 2026-12-25 (tools/apply_reuse_2026_12_26.py)"
SET_NOTE = "the contest had no problems of its own: all eight are New Zealand's, from nzpc-1991 and nzpc-1992 (statements compared; ruling of 2026-12-25)"
RMC, PAC = "p-2be0ba18", "p-be1143e0"
PAC_UUID = "ce1497be-2d73-4a3c-8f7c-f7a38a037bb6"
# (origin set, title there, short name, [(later set, title there)])
MERGE = [
    ("brazil-first-phase-2017", "Teleférico", "teleferico", [("brazil-first-phase-2019", "Teleférico"), ("brazil-first-phase-2020", "Teleférico")]),
    ("seusa-1991", "Permalex", "permalex2", [("seerc-1994", "PERMALEX")]),
    ("nzpc-1992", "Permalex", "permalex", [("werc-1992", "Permalex")]),
    ("nzpc-1992", "Bridge Hands", "bridgehands", [("werc-1992", "Bridge Hands")]),
    ("nzpc-1992", "Amazing", "amazing2", [("werc-1992", "Amazing")]),
    ("nzpc-1992", "All Squares", "allsquares", [("werc-1992", "All Squares")]),
    ("nzpc-1991", "Caesar Cypher", "caesarcypher", [("werc-1992", "Caesar Cypher")]),
    ("nzpc-1991", "Orchard Trees", "orchardtrees", [("werc-1992", "Orchard Trees")]),
    ("nzpc-1991", "Bandwidth", "bandwidth3", [("werc-1992", "Bandwidth")]),
    ("nzpc-1991", "Student Grants", "studentgrants", [("werc-1992", "Student Grants")]),
]


def main() -> int:
    sets = load_sets()
    old = {s: json.dumps(d, sort_keys=True, default=str) for s, d in sets.items()}

    def letters(sid, a, b):
        for c in sets[sid]["contests"]:
            for lm in [c.get("letters")] + list((c.get("divisions") or {}).values()):
                if isinstance(lm, dict):
                    for k, v in lm.items():
                        if v == a:
                            lm[k] = b

    # Classy
    rows = {s: next(p for p in sets[s]["problems"] if p["id"] in (RMC, PAC) and "lassy" in p["name"]) for s in ("rmc-2015", "pacnw-2015", "seusa-2015")}
    if rows["pacnw-2015"]["id"] == RMC:
        for s, p in rows.items():
            own = [j for j in p.get("judges") or [] if (j["judge"] == "kattis") == (s == "rmc-2015")]
            p.pop("judges", None)
            if own:
                p["judges"] = own
            p["aliases"] = [a for a in p.get("aliases") or [] if a not in (PAC, "p-36a1aad2") or (s != "rmc-2015" and a != PAC)]
            if not p["aliases"]:
                del p["aliases"]
            if s != "rmc-2015":
                p.update(id=PAC, short_name="classy2", uuid=PAC_UUID)
                letters(s, RMC, PAC)
        for s, p in rows.items():
            names = {q["name"] for t, q in rows.items() if (t == "rmc-2015") == (s == "rmc-2015")} - {p["name"]}
            p.pop("other_names", None)
            if names:
                p["other_names"] = sorted(names)

    for oset, oname, short, later in MERGE:
        o = next(p for sec in SECS for p in sets[oset].get(sec) or [] if p["name"] == oname)
        lrows = [(s, next(p for sec in SECS for p in sets[s].get(sec) or [] if p["name"] == n)) for s, n in later]
        old_ids = {p["id"] for _s, p in lrows} - {o["id"]}
        every = [(s, p) for s, d in sets.items() for sec in SECS for p in d.get(sec) or [] if p["id"] in old_ids | {o["id"]}]
        judges = []
        for _s, p in [(oset, o)] + every:
            for j in p.get("judges") or []:
                x = next((y for y in judges if (y["judge"], y["url"]) == (j["judge"], j["url"])), None)
                if x is None:
                    judges.append(dict(j))
                else:
                    x.update({k: v for k, v in j.items() if k not in x})
        alias = sorted((old_ids | {a for _s, p in every for a in p.get("aliases") or []}) - {o["id"]})
        names = {p["name"] for _s, p in every} | {n for _s, p in every for n in p.get("other_names") or []}
        for s, p in every:
            if p["id"] != o["id"]:
                letters(s, p["id"], o["id"])
            p["id"], p["short_name"] = o["id"], short
            if o.get("uuid"):
                p["uuid"] = o["uuid"]
            if judges:
                p["judges"] = [dict(j) for j in judges]
            if alias:
                p["aliases"] = alias
            if names - {p["name"]}:
                p["other_names"] = sorted(names - {p["name"]})
            if s != oset:
                p.setdefault("reused_from", {"set": oset})
    sets["werc-1992"]["reused"] = True
    if SET_NOTE not in sets["werc-1992"]["provenance"]:
        sets["werc-1992"]["provenance"].append(SET_NOTE)
    changed = [s for s, d in sets.items() if json.dumps(d, sort_keys=True, default=str) != old[s]]
    for s in changed:
        if NOTE not in sets[s].setdefault("provenance", []):
            sets[s]["provenance"].append(NOTE)
    print(len(changed), "sets changed:", " ".join(changed))
    if "--write" in sys.argv:
        for s in changed:
            (ROOT / "problemsets" / f"{s}.yaml").write_text(M.dump_set(sets[s]), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
