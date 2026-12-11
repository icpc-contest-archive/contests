#!/usr/bin/env python3
"""Fix the errors the text placement of 2026-12-11 turned up (Fredrik, 2026-12-11: "please fix all the errors you found").

The location tree:
  - the University of Delaware sat under Newark, New Jersey: it moves to a new city, Newark, Delaware;
  - Kansas State University sat under Manhattan, New York, twice (`us-manhattan-kansas`, `us-manhattan-kansas-u`):
    one node under a new city, Manhattan, Kansas;
  - Manhattan College had two nodes: the one under Manhattan goes, the one under The Bronx (its Riverdale campus) stays;
  - KAIST had two nodes: `kr-daejeon-kaist-taejon` ("KAIST-Taejon") goes into `kr-daejeon-kaist`.
Sites are re-pointed, the name of a merged node is kept as an alias of the surviving one, and a node no contest uses
any more is removed (ruling of 2026-12-10), Manhattan the city included.

Two contests:
  - seusa-1993 was on record at the University of North Florida. Its own scoreboard (news:2bv89p$7n6@suntan.eng.usf.edu,
    12 Nov 1993) is headed "1993 Southeast Regional / 18th Annual Scholastic Programming Contest / University of South
    Florida": the place becomes the University of South Florida, Tampa (the contest's own document wins, decision 26).
  - nena-atlantic-2011's location text still named Saint Mary's University, the CMS's leftover of the 2010 edition: the
    text becomes St. Francis Xavier University, where the site already is.
  - seusa-1996 was placed at the University of Central Florida on its text alone ('UCF', from the progress sheet). That
    sheet's hosts for this series ran a year late in 1993, 1994 and 1995, and nothing names the 1996 site: the placement
    is taken back out, the text stays (Fredrik, 2026-12-11), and the node, used by nothing else, leaves the tree.
Idempotent.

Usage: python3 tools/fix_places_2026_12_11.py [--write]
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_non_mainline, load_series  # noqa: E402

TOOL = "fix_places_2026_12_11.py"
DAY = "2026-12-11"
NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("us-newark-de", "Newark", "city", "us-de", 4143861, None),
    ("us-newark-de-delaware", "University of Delaware", "institution", "us-newark-de", None, None),
    ("us-manhattan-ks", "Manhattan", "city", "us-ks", 4274994, None),
    ("us-manhattan-ks-kansas-state", "Kansas State University", "institution", "us-manhattan-ks", None, None),
    ("us-tampa", "Tampa", "city", "us-fl", 4174757, None),
    ("us-tampa-usf", "University of South Florida", "institution", "us-tampa", None, ["Univ. of South Florida"]),
]
MERGE = {"us-newark-delaware": "us-newark-de-delaware", "us-manhattan-kansas": "us-manhattan-ks-kansas-state",
         "us-manhattan-kansas-u": "us-manhattan-ks-kansas-state", "us-manhattan-college": "us-the-bronx-manhattan",
         "kr-daejeon-kaist-taejon": "kr-daejeon-kaist"}
RETIRE = list(MERGE) + ["us-manhattan", "us-orlando-ucf"]          # removed once nothing uses them and nothing hangs under them
DROP_NAME = {"korea-2001": "Taejon", "korea-2002": "Taejon/ Asia"}   # a site label that says no more than the node's name
USF_OLD_NOTE = "; the site 'To Be Announced' there, so the University of North Florida on record may be carried over from 1992"
USF_LINE = ("location University of South Florida, Tampa (was 'Univ. of North Florida (UNF)', no source): the contest's own scoreboard "
            "(news:2bv89p$7n6@suntan.eng.usf.edu, 12 Nov 1993) is headed '1993 Southeast Regional, 18th Annual Scholastic Programming "
            f"Contest, University of South Florida' (tools/{TOOL}, {DAY}; decision 26: the contest's own document wins)")
UCF_PLACED = "site University of Central Florida: read from the catalogue's own location text 'UCF'"
UCF_LINE = ("site not placed: the location text 'UCF' is from the progress sheet, whose hosts for this series ran a year late in 1993, "
            "1994 and 1995, and no source names the 1996 site; the placement of 2026-12-11 was taken back out the same day "
            f"(tools/{TOOL}; Fredrik, {DAY})")
STFX_LINE = ("location text St. Francis Xavier University (was 'Administrative Site Location; Saint Mary's University', the CMS's "
             f"leftover of the 2010 edition): the place the site is already at (tools/{TOOL}, {DAY})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    ids = {n["id"] for n in L}
    added = []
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
        added.append(nid)
    nodes = {n["id"]: n for n in L}
    series = load_series()
    touched, moved, edits = set(), [], []
    for sid, sdoc in series.items():
        for c in sdoc["contests"]:
            for s in c.get("sites") or []:
                if s.get("location") in MERGE:
                    moved.append((c["id"], s["location"], MERGE[s["location"]]))
                    s["location"] = MERGE[s["location"]]
                    touched.add(sid)
                if DROP_NAME.get(c["id"]) and s.get("name") == DROP_NAME[c["id"]] and s.get("location") == "kr-daejeon-kaist":
                    del s["name"]
                    touched.add(sid)
                    edits.append(f"{c['id']}: site label '{DROP_NAME[c['id']]}' dropped")
            if c["id"] == "seusa-1993" and USF_LINE not in (c.get("provenance") or []):
                c["location"] = "University of South Florida, Tampa, FL"
                if not any(s.get("location") == "us-tampa-usf" for s in c.get("sites") or []):
                    c["sites"] = (c.get("sites") or []) + [{"location": "us-tampa-usf"}]
                if USF_OLD_NOTE in (c.get("notes") or ""):
                    c["notes"] = c["notes"].replace(USF_OLD_NOTE, "; the site 'To Be Announced' there")
                c.setdefault("provenance", []).append(USF_LINE)
                touched.add(sid)
                edits.append("seusa-1993: placed at the University of South Florida, Tampa")
            if c["id"] == "seusa-1996" and any(s.get("location") == "us-orlando-ucf" for s in c.get("sites") or []):
                c["sites"] = [s for s in c["sites"] if s.get("location") != "us-orlando-ucf"]
                if not c["sites"]:
                    del c["sites"]
                c["provenance"] = [x for x in c.get("provenance") or [] if not x.startswith(UCF_PLACED)] + [UCF_LINE]
                touched.add(sid)
                edits.append("seusa-1996: the placement at the University of Central Florida taken back out")
            if c["id"] == "nena-atlantic-2011" and STFX_LINE not in (c.get("provenance") or []):
                c["location"] = "St. Francis Xavier University"
                c.setdefault("provenance", []).append(STFX_LINE)
                touched.add(sid)
                edits.append("nena-atlantic-2011: location text corrected")
    for old, new in MERGE.items():   # the name of a merged node stays findable as an alias of the surviving one
        if old in nodes:
            for x in [nodes[old]["name"], *(nodes[old].get("aliases") or [])]:
                if x != nodes[new]["name"] and x not in (nodes[new].get("aliases") or []):
                    nodes[new].setdefault("aliases", []).append(x)
    used = collections.Counter(s.get("location") for sdoc in series.values() for c in sdoc["contests"] for s in c.get("sites") or [])
    used.update(s.get("location") for c in load_non_mainline() for s in c.get("sites") or [])
    removed = []
    while True:
        kids = collections.Counter(n.get("parent") for n in nodes.values())
        gone = [i for i in RETIRE if i in nodes and not used[i] and not kids[i]]
        if not gone:
            break
        for i in gone:
            removed.append(nodes.pop(i))
    print(f"{len(added)} nodes added: {', '.join(added) or '-'}")
    print(f"{len(moved)} sites moved:", ", ".join(f"{c} {o} -> {n}" for c, o, n in moved) or "-")
    print(f"{len(removed)} nodes removed:", ", ".join(f"{n['id']} ({n['name']})" for n in removed) or "-")
    print("contests:", "; ".join(edits) or "-")
    if not a.write:
        return 0
    doc["locations"] = [n for n in L if n["id"] in nodes]
    new_text = hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
    if new_text != text:
        p.write_text(new_text)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    if removed or moved:
        out = ROOT / "data" / "locations-removed-2026-12-10.json"   # the one record of nodes that left the tree
        old = json.loads(out.read_text()) if out.exists() else {"removed": [], "moved": []}
        old["removed"] += [n for n in removed if n["id"] not in {x["id"] for x in old["removed"]}]
        old["moved"] += [list(m) for m in moved]
        out.write_text(json.dumps(old, indent=1, ensure_ascii=False) + "\n")
    print("written:", ", ".join(sorted(touched)) or "no series", "and locations.yaml" if new_text != text else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
