#!/usr/bin/env python3
"""Place the contests whose document names an institution the tree lacks, in a city the tree lacks, or with no city
(Fredrik, 2026-12-10: "Please update the locations when we have proper data"; the 37 listed by
place_from_documents_2026_12_10.py, read one by one).

Each row below was read against the fact (data/describe/*/contest-facts.json, high confidence) and the contest's
sites. A new institution goes under the city it is in; a new city carries its GeoNames id where GeoNames has it.
  add  the document's places become sites (the contest has no venue on record, only administrative groups);
  set  the one venue on record, at city or country level (or at a node that is the contest's own name), becomes
       the institution the document names.
Not applied (in the report): contests already placed where the document says, and the ones a document does not
settle. Each placement adds a provenance line naming the document. Idempotent.

Usage: python3 tools/place_from_documents_2_2026_12_10.py [--write]
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "place_from_documents_2_2026_12_10.py"

NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("ch-zurich", "Zürich", "city", "ch", 2657896, ["Zurich"]),
    ("ch-zurich-eth", "ETH Zurich", "institution", "ch-zurich", None, ["ETH Zürich", "Swiss Federal Institute of Technology Zurich"]),
    ("cy-nicosia", "Nicosia", "city", "cy", 146268, None),
    ("cy-nicosia-university", "University of Cyprus", "institution", "cy-nicosia", None, ["UCY"]),
    ("bd-dhaka-green-university", "Green University of Bangladesh", "institution", "bd-dhaka", None, ["GUB"]),
    ("gb-swansea", "Swansea", "city", "gb", 2636432, None),
    ("gb-swansea-university", "Swansea University", "institution", "gb-swansea", None, ["University College Swansea"]),
    ("in-kolkata-gnit", "Guru Nanak Institute of Technology", "institution", "in-kolkata", None, ["GNIT", "GNIT Kolkata"]),
    ("kw-salmiya", "Salmiya", "city", "kw", 285704, ["As Salimiyah"]),
    ("kw-salmiya-auk", "American University of Kuwait", "institution", "kw-salmiya", None, ["AUK"]),
    ("mn-ulan-bator-num", "National University of Mongolia", "institution", "mn-ulan-bator", None, ["NUM", "МУИС"]),
    ("my-seri-iskandar", "Seri Iskandar", "city", "my", 11184859, None),
    ("my-seri-iskandar-utp", "Universiti Teknologi PETRONAS", "institution", "my-seri-iskandar", None, ["UTP"]),
    ("no-stavanger", "Stavanger", "city", "no", 3137115, None),
    ("no-stavanger-university", "University of Stavanger", "institution", "no-stavanger", None,
     ["UiS", "Stavanger University College", "Høgskolen i Stavanger", "Høyskolen i Stavanger"]),
    ("ph-naga-adnu", "Ateneo de Naga University", "institution", "ph-naga", None, ["AdNU"]),
    ("ph-pasig-holiday-inn", "Holiday Inn Ortigas", "institution", "ph-pasig", None, ["Holiday Inn Hotel, Ortigas"]),
    ("ps-hebron", "Hebron", "city", "ps", 285066, None),
    ("ps-hebron-ppu", "Palestine Polytechnic University", "institution", "ps-hebron", None, ["PPU"]),
    ("tm-ashgabat-iuhd", "International University for the Humanities and Development", "institution", "tm-ashgabat", None, ["IUHD"]),
    ("tw-taichung-asia-university", "Asia University", "institution", "tw-taichung", None, ["亞洲大學"]),
    ("tw-taoyuan-arena", "Taoyuan Arena", "institution", "tw-taoyuan", None, ["桃園市立綜合體育館"]),
    ("us-east-lansing", "East Lansing", "city", "us-mi", 4991640, None),
    ("us-east-lansing-msu", "Michigan State University", "institution", "us-east-lansing", None, ["MSU"]),
    ("us-gainesville", "Gainesville", "city", "us-fl", 4156404, None),
    ("us-gainesville-uf", "University of Florida", "institution", "us-gainesville", None, ["UF"]),
    ("us-new-london", "New London", "city", "us-ct", 4839416, None),
    ("us-new-london-uscga", "United States Coast Guard Academy", "institution", "us-new-london", None, ["Coast Guard Academy", "USCGA"]),
    ("us-notre-dame-university", "University of Notre Dame", "institution", "us-notre-dame", None, None),
]
ALIASES = {"pl-warsaw-university": ["University of Warsaw", "Uniwersytet Warszawski"]}

PLACE = [  # (contest, action, was (set) / None (add), [nodes])
    ("cerc-2010", "add", None, ["pl-wroc-aw-university"]),
    ("cyprus-2018", "set", "cy", ["cy-nicosia-university"]),
    ("dhaka-2022", "set", "bd-dhaka", ["bd-dhaka-green-university"]),
    ("ecna-1993", "add", None, ["ca-waterloo-university"]),
    ("ecna-1994", "add", None, ["ca-waterloo-university"]),
    ("ecna-1995", "add", None, ["us-east-lansing-msu"]),
    ("ecna-1996", "set", "us-notre-dame", ["us-notre-dame-university"]),
    ("ecna-1997", "set", "us-notre-dame", ["us-notre-dame-university"]),
    ("india-2016", "add", None, ["in-gwalior-abv-iiitm", "in-kolkata-gnit"]),
    ("kuwait-2025", "set", "kw", ["kw-salmiya-auk"]),
    ("malaysia-national-2014", "set", "my-tronoh-acm-icpc-malaysia-al-khawarizmi", ["my-seri-iskandar-utp"]),
    ("manila-2006", "set", "ph-pasig", ["ph-pasig-holiday-inn"]),
    ("mongolia-national-2016", "set", "mn-ulan-bator", ["mn-ulan-bator-num"]),
    ("mongolia-national-2018", "set", "mn", ["mn-ulan-bator-num"]),
    ("nena-1983", "set", "us-ct", ["us-new-london-uscga"]),
    ("norway-2000", "add", None, ["no-bergen-university", "no-oslo-university", "no-stavanger-university", "no-trondheim-ntnu"]),
    ("norway-2001", "add", None, ["no-molde-university-college", "no-stavanger-university", "no-trondheim-s-r-tr-ndelag",
                                  "no-trondheim-ntnu", "no-bergen-university", "no-oslo-university", "no-troms-uit-arctic-norway"]),
    ("palestine-2012", "set", "ps", ["ps-hebron-ppu"]),
    ("philippines-national-2014", "set", "ph-naga", ["ph-naga-adnu"]),
    ("poland-1999", "add", None, ["pl-warsaw-university"]),
    ("poland-2000", "add", None, ["pl-warsaw-university"]),
    ("poland-2024", "add", None, ["pl-warsaw-university"]),
    ("seusa-1998", "add", None, ["us-gainesville-uf"]),
    ("swerc-1995", "add", None, ["ch-zurich-eth"]),
    ("swerc-1996", "add", None, ["ch-zurich-eth"]),
    ("taiwan-2023", "set", "tw-taoyuan", ["tw-taoyuan-arena"]),
    ("taiwan-2024", "set", "tw-taichung", ["tw-taichung-asia-university"]),
    ("turkmenistan-2026", "set", "tm-ashgabat", ["tm-ashgabat-iuhd"]),
    ("werc-1993", "add", None, ["gb-swansea-university"]),
]
HELD = {
    "poland-2012": "already at the University of Warsaw", "poland-2013": "already at the University of Warsaw",
    "poland-2023": "already at the University of Warsaw", "poland-2025": "already at the University of Warsaw",
    "taiwan-ncpc-2026": "both sites already on record", "south-pacific-2024": "the final is already at UNSW Sydney",
    "taiwan-ncpc-2016": "the article is about the 1st 全國科技大專院校程式設計競賽 (national contest of the universities of "
                        "science and technology), not the NCPC: its source may belong to another contest",
    "tajikistan-2026": "two co-hosts (Russian Tajik Slavonic University and Freedom IT Hub); the document does not say which was the venue",
}


def disp(v):
    return re.sub(r"\s+,", ",", re.sub(r"\s+", " ", re.sub(r"\([^()]*\)", "", v).replace('"', ""))).strip(" ,")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    facts = {}
    for f in sorted(glob.glob(str(ROOT / "data" / "describe" / "*" / "contest-facts.json"))):
        run = Path(f).parent.name
        d = json.loads(Path(f).read_text())
        for r in (d if isinstance(d, list) else next(iter(d.values()))):
            if r.get("fact") == "location":
                facts[r["contest"]] = (run, r)
    LOC = load_locations()
    new_ids = {n[0] for n in NEW}
    for nid, _, _, parent, _, _ in NEW:
        assert parent in LOC or parent in new_ids, parent
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    done, touched = [], set()
    for cid, act, was, nodes in PLACE:
        run, r = facts[cid]
        assert r.get("confidence") == "high", cid
        for n in nodes:
            assert n in LOC or n in new_ids, n
        sid, c = where[cid]
        sites = c.setdefault("sites", [])
        phys = [s for s in sites if not s.get("type")]
        have = {s.get("location") for s in phys}
        if act == "add":
            todo = [n for n in nodes if n not in have]
            assert not (have - set(nodes)), (cid, have)
            if not todo:
                continue
            sites.extend({"location": n} for n in todo)
        else:
            if nodes[0] in have:
                continue
            hit = [s for s in phys if s.get("location") == was]
            assert len(hit) == 1, (cid, was, have)
            hit[0]["location"] = nodes[0]
            todo = nodes
        loc_str = c.get("location") or ""
        if not loc_str:
            c["location"] = disp(r["value"])
        day = re.search(r"\d{4}-\d{2}-\d{2}", run)
        line = (f"location {disp(r['value'])} read from {r.get('from') or 'a document we hold'} "
                f"(description round {day.group(0) if day else run}; placed 2026-12-10)")
        if line not in (c.get("provenance") or []):
            c.setdefault("provenance", []).append(line)
        touched.add(sid)
        done.append({"contest": cid, "action": act, "was": was, "nodes": todo, "value": r["value"], "from": r.get("from"),
                     "run": run, "location": [loc_str, c["location"]] if not loc_str else None})
    print(len(done), "placed;", len(HELD), "held;", f"{len(touched)} series files")
    if not a.write:
        for x in done:
            print(" ", x["contest"], x["action"], x["was"] or "", "->", ", ".join(x["nodes"]))
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    ids = {n["id"] for n in L}
    for nid, name, typ, parent, gid, aliases in NEW:   # tree order: before the first later sibling, else after the parent's subtree
        if nid in ids:
            continue
        node = {"id": nid, "name": name, "type": typ, "parent": parent}
        if gid:
            node["geonameid"] = gid
        if aliases:
            node["aliases"] = aliases
        par = {n["id"]: n.get("parent") for n in L}

        def under(x, top):
            while x:
                if x == top:
                    return True
                x = par.get(x)
            return False
        pi = next(i for i, n in enumerate(L) if n["id"] == parent)
        end = pi + 1
        while end < len(L) and under(L[end]["id"], parent):
            end += 1
        at = next((i for i in range(pi + 1, end) if L[i].get("parent") == parent and L[i]["id"] > nid), end)
        L.insert(at, node)
        ids.add(nid)
    for nid, extra in ALIASES.items():
        n = next(n for n in L if n["id"] == nid)
        n["aliases"] = (n.get("aliases") or []) + [x for x in extra if x not in (n.get("aliases") or [])]
    p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    out = ROOT / "data" / "locations-from-documents-2-2026-12-10.json"
    held = [{"contest": k, "value": facts[k][1]["value"], "why": v} for k, v in HELD.items()]
    out.write_text(json.dumps({"applied": done, "held": held}, indent=1, ensure_ascii=False) + "\n")
    print(f"written: locations.yaml, {len(touched)} series files, {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
