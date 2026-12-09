#!/usr/bin/env python3
"""South Division sets of 2020 and 2021 (Fredrik, 2026-12-10).

A set shared by the regionals of one North America division is named after the division, as
central-na-2026 already is:
  - scusa-seusa-2020 is renamed south-na-2020 (the old id stays as an alias);
  - scusa-2021 and seusa-2021, which list the same 17 problems, are one set, south-na-2021. Each
    contest keeps its own letter map (scusa-2021 letters A-L, seusa-2021 its two divisions). The row
    id kept is the one with a uuid, else scusa-2021's; the other becomes an alias. Holdings are the
    higher of the two.
The contests are relinked and DEFINITIONS.md gets the naming rule. Replaced set files are moved to
../_to_delete/problemsets-2026-12-10/ (the mount refuses unlink). A second run changes nothing.

    python3 tools/apply_south_na_2020_2021_2026_12_10.py [--dry-run]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series, load_sets  # noqa: E402
from merge_problemsets import dump_set, norm, unite_rows  # noqa: E402

TOOL = "apply_south_na_2020_2021_2026_12_10.py"
DAY = "2026-12-10"
RANK = {None: 0, "none": 0, "partial": 1, "full": 2}
RULE = "a set shared by the regionals of one North America division is named after the division"
OLD_DEF = ("otherwise the series of the contests using it joined in alphabetical order\n"
           "(`nordic-ukiepc-2013`, `scusa-seusa-2020`).")
NEW_DEF = ("a set shared by the regionals of one North America division is named after the division\n"
           "(`south-na-2020`, `central-na-2026`; ruling of 2026-12-10), otherwise the series of the contests using it\n"
           "joined in alphabetical order (`nordic-ukiepc-2013`).")


def main() -> int:
    dry = "--dry-run" in sys.argv
    sets, series = load_sets(), load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    write: dict[str, dict] = {}
    remove: list[str] = []
    relink: dict[str, str] = {}

    if "scusa-seusa-2020" in sets:
        old = sets["scusa-seusa-2020"]
        new = dict(old)
        new.update(id="south-na-2020", name="North America South Division 2020",
                   aliases=sorted(set(old.get("aliases") or []) | {"scusa-seusa-2020"}),
                   repo="icpc-problem-archive/south-na-2020")
        new = {k: new[k] for k in ["id", "name", "aliases", "repo"] + [k for k in old if k not in ("id", "name", "aliases", "repo")]}
        new["provenance"] = list(old.get("provenance") or []) + [f"{DAY}: renamed from scusa-seusa-2020: {RULE} (tools/{TOOL})"]
        write["south-na-2020"] = new
        remove.append("scusa-seusa-2020")
        for e in new["contests"]:
            relink[e["contest"]] = "south-na-2020"

    if "scusa-2021" in sets and "seusa-2021" in sets:
        a, b = sets["scusa-2021"], sets["seusa-2021"]
        na, nb = [norm(p["name"]) for p in a["problems"]], [norm(p["name"]) for p in b["problems"]]
        if sorted(na) != sorted(nb) or len(set(nb)) != len(nb):
            print("stopped: scusa-2021 and seusa-2021 do not list the same problems")
            return 1
        rows, idmap = [], {}
        for key in nb:
            cands = [("scusa-2021", p) for p in a["problems"] if norm(p["name"]) == key] + \
                    [("seusa-2021", p) for p in b["problems"] if norm(p["name"]) == key]
            row = unite_rows([p for _m, p in cands])
            rows.append(row)
            for m, p in cands:
                idmap[(m, p["id"])] = row["id"]
        (ca,), (cb,) = a["contests"], b["contests"]
        ea = {"contest": ca["contest"], "letters": {L: idmap[("scusa-2021", p)] for L, p in ca["letters"].items()}}
        eb = {"contest": cb["contest"], "divisions": {d: {L: idmap[("seusa-2021", p)] for L, p in m.items()}
                                                      for d, m in cb["divisions"].items()}}
        new = {"id": "south-na-2021", "name": "North America South Division 2021", "aliases": ["scusa-2021", "seusa-2021"],
               "repo": "icpc-problem-archive/south-na-2021", "count": 17}
        for k in ("statement", "data", "solutions", "package"):
            new[k] = max((a.get(k), b.get(k)), key=lambda v: RANK.get(v, 0))
        new["contests"] = [ea, eb]
        new["problems"] = rows
        prov = list(a.get("provenance") or [])
        prov += [x for x in b.get("provenance") or [] if x not in prov]
        new["provenance"] = prov + [f"{DAY}: merged from scusa-2021 and seusa-2021, which list the same 17 problems; {RULE}; "
                                    f"holdings are the higher of the two (tools/{TOOL})"]
        write["south-na-2021"] = new
        remove += ["scusa-2021", "seusa-2021"]
        relink.update({"scusa-2021": "south-na-2021", "seusa-2021": "south-na-2021"})

    # A row whose kept id differs from an id another set still uses for the same problem (a problem
    # shared with a third set, e.g. Who Goes There? with mcpc-2021): that set's row takes the kept id,
    # with the old ids as aliases, and its letter map follows.
    current = {**sets, **write}
    for tid in ("south-na-2020", "south-na-2021"):
        for row in (current.get(tid) or {}).get("problems") or []:
            for other_id, other in current.items():
                if other_id in (tid, *remove):
                    continue
                for i, q in enumerate(other.get("problems") or []):
                    if q["id"] in (row.get("aliases") or []) and norm(q["name"]) == norm(row["name"]):
                        old_id = q["id"]
                        nq = {"id": row["id"]}
                        if row.get("uuid"):
                            nq["uuid"] = row["uuid"]
                        nq["aliases"] = sorted((set(q.get("aliases") or []) | {old_id}) - {row["id"]})
                        nq.update({k: v for k, v in q.items() if k not in ("id", "uuid", "aliases")})
                        other["problems"][i] = nq
                        for e in other.get("contests") or []:
                            for maps in [e.get("letters") or {}] + list((e.get("divisions") or {}).values()):
                                for L, pid in maps.items():
                                    if pid == old_id:
                                        maps[L] = row["id"]
                        line = f"{DAY}: {q['name']} takes the id it has in {tid}, {row['id']} (tools/{TOOL})"
                        other["provenance"] = [x for x in other.get("provenance") or [] if x != line] + [line]
                        write[other_id] = other

    touched = set()
    for cid, sid in relink.items():
        ssid, c = where[cid]
        if (c.get("problems") or {}).get("set") != sid:
            c.setdefault("problems", {})["set"] = sid
            touched.add(ssid)
    d = ROOT / "DEFINITIONS.md"
    dtext = d.read_text()
    def_change = OLD_DEF in dtext
    print(f"write {sorted(write)}, remove {remove}, relink {relink}, series {sorted(touched)}, DEFINITIONS {'amended' if def_change else 'unchanged'}")
    if dry:
        return 0
    for sid, doc in write.items():
        (ROOT / "problemsets" / f"{sid}.yaml").write_text(dump_set(doc))
    trash = ROOT.parent / "_to_delete" / f"problemsets-{DAY}"
    trash.mkdir(parents=True, exist_ok=True)
    for sid in remove:  # the mount refuses unlink; replaced files go to _to_delete/
        (ROOT / "problemsets" / f"{sid}.yaml").rename(trash / f"{sid}.yaml")
    for ssid in sorted(touched):
        dump_series(ssid, series[ssid], TOOL)
    if def_change:
        d.write_text(dtext.replace(OLD_DEF, NEW_DEF, 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
