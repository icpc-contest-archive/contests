#!/usr/bin/env python3
"""Three problems that online judges list under another title are problems the sets already have.

  seusa-2015   "Complexity" (Baekjoon 11608) is Simplicity and "Olympics" (Baekjoon 11602, Live Archive 7377)
               is Weightlifting: the same statements and samples under the titles the Pacific Northwest
               regional of 2015 gave them. The set has 17 problems, not 21 (the two divisions' documents).
  pacnw-2015   lists the two under its own titles; they are now the same problems as seusa-2015's
               (Kattis UUID and short name), with the other title as an other name.
  pacnw-2014   "Favorite Number" (Baekjoon 10570, filed as Division 2 N) is Majority, Division 2's N: the
               same sample. The set has 20 problems.
  gran-premio-mexico-repechaje-2023   the Brazilian first phase's booklet of 2 September 2023 names
               "Gran Premio de México 2023" among the contests using it: confirmed.

A second run changes nothing.

    python3 tools/apply_judge_titles_2026_12_09.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_judge_titles_2026_12_09.py"
PS = ROOT / "problemsets"
# set, title to drop, title to keep
MERGE = [("seusa-2015", "Complexity", "Simplicity"), ("seusa-2015", "Olympics", "Weightlifting"),
         ("pacnw-2014", "Favorite Number", "Majority")]
WHY = {
    "seusa-2015": "'Complexity' and 'Olympics' were listed from Baekjoon (11608, 11602) and the Live Archive (7377); they are "
                  "Simplicity and Weightlifting under the titles of the Pacific Northwest regional of 2015 (same statements and "
                  "samples, compared 2026-12-09), so the two rows are merged into them and the count is 17, the distinct problems "
                  "of the two divisions' documents; it was 21 on the progress sheet",
    "pacnw-2014": "'Favorite Number' was listed from Baekjoon 10570, which files it as Division 2 N; it is Majority, Division 2's N "
                  "(same sample, compared 2026-12-09), so the row is merged into Majority and the count is 20",
    "pacnw-2015": "'Complexity' and 'Olympics' are seusa-2015's Simplicity and Weightlifting (same statements and samples, compared "
                  "2026-12-09): the rows take those problems' ids, Kattis UUIDs and short names; the titles here stay as the "
                  "judges give them for this contest",
}


def add_unique(lst, items, key=lambda x: x):
    seen = {key(x) for x in lst}
    for x in items:
        if key(x) not in seen:
            lst.append(x)
            seen.add(key(x))


def main() -> int:
    changed = []
    docs = {s: yaml.safe_load((PS / f"{s}.yaml").read_text()) for s in ("seusa-2015", "pacnw-2014", "pacnw-2015")}
    kept = {}
    for sid, drop, keep in MERGE:
        doc = docs[sid]
        d = next((p for p in doc["problems"] if p["name"] == drop), None)
        k = next(p for p in doc["problems"] if p["name"] == keep)
        kept[drop] = k
        if d is None:
            continue
        add_unique(k.setdefault("judges", []), d.get("judges") or [], key=lambda j: (j["judge"], j["id"]))
        add_unique(k.setdefault("other_names", []), [drop])
        add_unique(k.setdefault("aliases", []), [d["id"]] + (d.get("aliases") or []))
        doc["problems"].remove(d)
        if sid not in changed:
            changed.append(sid)
    for sid in changed:
        doc = docs[sid]
        n = len(doc["problems"])
        doc["count"] = n
        doc.pop("complete", None)
        for kind, c in list((doc.get("counts") or {}).items()):
            if c >= n:
                doc[kind] = "full"
                doc["counts"].pop(kind)
        if not doc.get("counts"):
            doc.pop("counts", None)
        doc["provenance"].append(WHY[sid])
    doc = docs["pacnw-2015"]
    did = False
    for title in ("Complexity", "Olympics"):
        src = kept[title]
        row = next(p for p in doc["problems"] if p["name"] == title)
        if row["id"] == src["id"]:
            continue
        old = row["id"]
        new = {"id": src["id"]}
        if src.get("uuid"):
            new["uuid"] = src["uuid"]
        new["aliases"] = [old]
        new["name"] = title
        new["short_name"] = src["short_name"]
        new["other_names"] = [src["name"]]
        new["judges"] = list(row.get("judges") or [])
        add_unique(new["judges"], src.get("judges") or [], key=lambda j: (j["judge"], j["id"]))
        doc["problems"][doc["problems"].index(row)] = new
        for m in doc["contests"]:
            for lm in [m.get("letters")] + list((m.get("divisions") or {}).values()):
                if isinstance(lm, dict):
                    for L, v in lm.items():
                        if v == old:
                            lm[L] = src["id"]
        did = True
    if did:
        doc["provenance"].append(WHY["pacnw-2015"])
        changed.append("pacnw-2015")
    for sid in changed:
        (PS / f"{sid}.yaml").write_text(dump_set(docs[sid]))

    series = load_series()
    c = next(x for x in series["gran-premio-mexico-repechaje"]["contests"] if x["id"] == "gran-premio-mexico-repechaje-2023")
    line = ("the booklet of the Brazilian first phase of 2 September 2023 (Spanish and English editions, held in "
            "icpc-problem-archive/brazil-first-phase-2023) names 'Gran Premio de México 2023' and 'Gran Premio de Centroamérica "
            "2023' among the contests using the set on that day, so the repechaje used it (read 2026-12-09)")
    if line not in c["provenance"]:
        c["provenance"] = [p for p in c["provenance"] if "not confirmed" not in p] + [line]
        dump_series("gran-premio-mexico-repechaje", series["gran-premio-mexico-repechaje"], TOOL)
        changed.append("gran-premio-mexico-repechaje-2023")
    print("changed:", changed or "nothing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
