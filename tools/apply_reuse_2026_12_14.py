#!/usr/bin/env python3
"""Problems reused from earlier contests (ruling of 2026-12-14).

A contest that took a problem from an earlier contest uses that problem: the row in its set gets the earlier problem's
id (the old id becomes an alias, as for shared problems) and `reused_from: {set: <earlier set>}`. A problem whose earliest
known appearance is on an online judge only keeps its id and gets `reused_from: {judge, id}` (and the judge link). A set
with no problems of its own gets `reused: true`. The list comes from the text comparison in _hunt/reuse-2026-12-14
(reuse-final.json): the 250 words after a problem's title in the later set against the same in an earlier set with a
problem of the same title, or against the UVa statement of the same title; >= 0.8 of the word 5-grams found.
The earlier set must have an earlier first contest date. Rows of one id are then made to agree (judge links, other
titles, aliases), as tools/unify_shared_problems.py does. A second run changes nothing.

  python3 tools/apply_reuse_2026_12_14.py [--dry-run]
"""
from __future__ import annotations
import json, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import merge_problemsets as M  # noqa: E402
from catalogue import load_series, load_sets  # noqa: E402

LIST = ROOT.parent / "_hunt" / "reuse-2026-12-14" / "reuse-final.json"
UVA = json.load(open(ROOT.parent / "_hunt" / "uva-2026-12-12" / "crawl.json"))["problems"]
REUSED_SETS = ["hungary-2009", "hungary-2011", "hungary-2012", "hungary-2013", "hungary-2014", "hungary-2016"]
NOTE = ("problems taken from earlier contests and from UVa found by comparing the statements' text (ruling of 2026-12-14; "
        "tools/apply_reuse_2026_12_14.py)")
SET_NOTE = ("the contest had no problem set of its own: its statements are other contests' and UVa's problems, many with their "
            "labels and setters (ruling of 2026-12-14)")


def main() -> int:
    dry = "--dry-run" in sys.argv
    sets = load_sets()
    contests = {c["id"]: c for d in load_series().values() for c in d["contests"]}

    def first_date(sid: str) -> str:
        ds = [str(contests[e["contest"]].get("date") or "") for e in sets[sid].get("contests") or [] if e["contest"] in contests]
        ds = [d for d in ds if d]
        return min(ds) if ds else sid.rsplit("-", 1)[-1] + "-99"

    uva_rows = defaultdict(list)
    for sid, d in sets.items():
        for p in d.get("problems") or []:
            for j in p.get("judges") or []:
                if j["judge"] == "uva":
                    uva_rows[str(j["id"])].append((sid, p))
    changed, touched_ids, log = set(), set(), []
    for e in json.load(open(LIST)):
        sid = e["set"]
        row = next((p for p in sets[sid].get("problems") or [] if p["id"] == e["pid"] or e["pid"] in (p.get("aliases") or [])), None)
        if row is None:
            log.append(f"{sid} {e['name']}: row not found"); continue
        o = e["origin"]
        if "judge" in o:  # an earlier contest of that UVa problem, by date, if the catalogue has one
            early = sorted((first_date(s2), s2, p2) for s2, p2 in uva_rows[o["id"]] if s2 != sid and first_date(s2) < first_date(sid))
            if early:
                o = {"set": early[0][1]}; e["origin_pid"] = early[0][2]["id"]
        if "set" in o:
            if first_date(o["set"]) >= first_date(sid):
                log.append(f"{sid} {e['name']}: {o['set']} is not earlier; left alone"); continue
            new, old = e["origin_pid"], row["id"]
            if new != old:
                for s2, d2 in sets.items():
                    hit = False
                    for p in d2.get("problems") or []:
                        if p["id"] == old:
                            p["id"] = new; p["aliases"] = sorted(set(p.get("aliases") or []) | {old}); hit = True
                    if hit:
                        for c in d2.get("contests") or []:
                            for lm in [c.get("letters")] + list((c.get("divisions") or {}).values()):
                                if isinstance(lm, dict):
                                    for L, v in lm.items():
                                        if v == old: lm[L] = new
                        changed.add(s2)
            want = {"set": o["set"]}
        else:
            if not any(j["judge"] == o["judge"] and str(j["id"]) == o["id"] for j in row.get("judges") or []):
                n = o["id"]
                row.setdefault("judges", []).append({"judge": "uva", "url": "https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&page=show_problem&problem=" + str(UVA[n]["id"]),
                                                     "id": n, "statement_url": f"https://onlinejudge.org/external/{int(n) // 100}/p{n}.pdf"})
            want = {"judge": o["judge"], "id": o["id"]}
        if row.get("reused_from") != want:
            row["reused_from"] = want; changed.add(sid)
        touched_ids.add(row["id"])
    # rows of one id agree
    rows_by_id = defaultdict(list)
    for sid, d in sets.items():
        for p in d.get("problems") or []:
            rows_by_id[p["id"]].append((sid, p))
    for pid in touched_ids:
        members = sorted(rows_by_id[pid], key=lambda m: (first_date(m[0]), m[0]))
        if len(members) < 2: continue
        judges = []
        for _s, p in members:
            for j in p.get("judges") or []:
                old = next((x for x in judges if (x["judge"], x["url"]) == (j["judge"], j["url"])), None)
                if old is None: judges.append(dict(j))
                else: old.update({k: v for k, v in j.items() if k not in old})
        aliases = sorted({a for _s, p in members for a in p.get("aliases") or []} - {pid})
        names = {p["name"] for _s, p in members} | {o for _s, p in members for o in p.get("other_names") or []}
        shorts = {p["short_name"] for _s, p in members if p.get("short_name")}
        uuids = {p["uuid"] for _s, p in members if p.get("uuid")}
        for sid, p in members:
            new = dict(p)
            if judges: new["judges"] = [dict(j) for j in judges]
            if aliases: new["aliases"] = aliases
            others = sorted(names - {p["name"]})
            if others: new["other_names"] = others
            if len(shorts) == 1: new["short_name"] = next(iter(shorts))
            if len(uuids) == 1: new["uuid"] = next(iter(uuids))
            if new != p:
                p.clear(); p.update(new); changed.add(sid)
    for sid in REUSED_SETS:
        if not sets[sid].get("reused"):
            sets[sid]["reused"] = True; changed.add(sid)
            prov = sets[sid].setdefault("provenance", [])
            if SET_NOTE not in prov: prov.append(SET_NOTE)
    for sid in changed:
        prov = sets[sid].setdefault("provenance", [])
        if any(p.get("reused_from") for p in sets[sid].get("problems") or []) and NOTE not in prov:
            prov.append(NOTE)
    print("\n".join(log))
    print(f"{len(touched_ids)} problems; {len(changed)} sets changed")
    if not dry:
        for sid in sorted(changed):
            (ROOT / "problemsets" / f"{sid}.yaml").write_text(M.dump_set(sets[sid]), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
