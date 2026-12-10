#!/usr/bin/env python3
"""Five Gran Premio problems are problems the catalogue already has (2026-12-10).

Checked by statement and samples (QOJ's statement PDFs and sample files, read in a signed-in browser
2026-12-10; ruling of 2026-12-09: no matching by title alone):

  gran-premio-mexico-round-1-2018 D  Dividing Hexadecimal Numbers = gran-premio-mexico-round-2-2016 D (same author,
                                     same statement and sample)
  gran-premio-mexico-repechaje-2021 B Binary Clock = central-america-2008's Binary Clock (same statement and format;
                                     the 2021 sample has a third case). ncna-2008's Binary Clock is another problem.
  gran-premio-mexico-repechaje-2021 E Egyptian Multiplication = central-america-2008's (same u/b input and output;
                                     statement lightly reworded, sample case 4 corrected). ncna-2008's is another.
  gran-premio-mexico-repechaje-2017 D Digital roots = gny-2000's Digital Roots (same statement and sample)
  gran-premio-mexico-round-3-2017 J  Anagrams by Stack = the 2001 version (nena-2001, acpc-2001: count first,
                                     4-letter words); ecna-1991's older version is a separate problem.

The Gran Premio row takes the existing problem's id (and UUID where it has one); its own new id is an alias, its
title stays as the round printed it, the other title is an other name. A second run changes nothing.

    python3 tools/apply_gran_premio_reuse_2026_12_10.py
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

PS = ROOT / "problemsets"
WHY = "same statement and samples, compared 2026-12-10 against QOJ's statement PDF and sample files"
# Gran Premio set, its title, the set holding the existing problem, its title, remark
MERGES = [
    ("gran-premio-mexico-round-1-2018", "Dividing Hexadecimal Numbers", "gran-premio-mexico-round-2-2016", "Dividing Hexadecimal Numbers", ""),
    ("gran-premio-mexico-repechaje-2021", "Binary Clock", "central-america-2008", "Binary Clock", "; the 2021 sample has a third case"),
    ("gran-premio-mexico-repechaje-2021", "Egyptian Multiplication", "central-america-2008", "Egyptian Multiplication",
     "; the 2021 statement is lightly reworded and corrects the output of sample case 4"),
    ("gran-premio-mexico-repechaje-2017", "Digital roots", "gny-2000", "Digital Roots", ""),
    ("gran-premio-mexico-round-3-2017", "Anagrams by Stack", "nena-2001", "Anagrams by Stack",
     "; the 2001 version (count first, 4-letter words), not ecna-1991's"),
]

docs = {}


def doc(s):
    if s not in docs:
        docs[s] = yaml.safe_load((PS / f"{s}.yaml").read_text())
    return docs[s]


changed = set()
for gs, gt, os_, ot, remark in MERGES:
    g, o = doc(gs), doc(os_)
    row = next(p for p in g["problems"] if p["name"] == gt)
    src = next(p for p in o["problems"] if p["name"] == ot)
    if row["id"] == src["id"]:
        continue
    old = row["id"]
    new = {"id": src["id"]}
    if src.get("uuid"):
        new["uuid"] = src["uuid"]
    new["aliases"] = sorted(set([old] + (row.get("aliases") or []) + (src.get("aliases") or [])))
    new["name"] = gt
    if src.get("short_name"):
        new["short_name"] = src["short_name"]
    elif row.get("short_name") and not src.get("uuid"):
        new["short_name"] = row["short_name"]
    others = [n for n in [ot] + (src.get("other_names") or []) if n != gt]
    if others:
        new["other_names"] = others
    new["judges"] = row.get("judges") or []
    g["problems"][g["problems"].index(row)] = new
    for m in g["contests"]:
        for lm in [m.get("letters")] + list((m.get("divisions") or {}).values()):
            if isinstance(lm, dict):
                for L, v in list(lm.items()):
                    if v == old:
                        lm[L] = src["id"]
    g["provenance"].append(f"{gt} is {os_}'s {ot} ({WHY}{remark}); it takes that problem's id, its own new id {old} is an alias")
    o["provenance"].append(f"{ot} was used again in {gs} as '{gt}' ({WHY}{remark})")
    changed |= {gs, os_}
# the rows of one problem agree on judges, short name and other titles (validate.py)
ids = {next(p for p in doc(os_)["problems"] if p["name"] == ot)["id"] for _, _, os_, ot, _ in MERGES}
holders = {}
for f in PS.glob("*.yaml"):
    s = f.stem
    d = docs.get(s) or yaml.safe_load(f.read_text())
    for p in d.get("problems") or []:
        if p["id"] in ids:
            docs.setdefault(s, d)
            holders.setdefault(p["id"], []).append((s, p))
for pid_, rows in holders.items():
    judges, titles, short = [], [], None
    for s, p in rows:
        for j in p.get("judges") or []:
            if not any(x["judge"] == j["judge"] and str(x["id"]) == str(j["id"]) for x in judges):
                judges.append(j)
        titles.append(p["name"])
        short = short or p.get("short_name")
    for s, p in rows:
        want_others = sorted(set(t for t in titles + (p.get("other_names") or []) if t != p["name"]))
        same = (len(p.get("judges") or []) == len(judges) and (p.get("other_names") or []) == want_others
                and (p.get("short_name") or short) == short and p.get("short_name") == short)
        if same:
            continue
        p["judges"] = list(judges)
        if want_others:
            p["other_names"] = want_others
        if short and not p.get("short_name"):
            items = list(p.items())
            p.clear()
            for k, v in items:
                p[k] = v
                if k == "name":
                    p["short_name"] = short
        changed.add(s)
for s in sorted(changed):
    (PS / f"{s}.yaml").write_text(dump_set(docs[s]))
print("changed:", sorted(changed) or "nothing")
