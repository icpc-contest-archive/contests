#!/usr/bin/env python3
"""Retire places of the location tree (Fredrik, 2026-12-10: a node is removed when it is not used).

  1. Duplicates: the contests at the second node of a pair move to the first, whose aliases gain the second's
     name and aliases (UNSW Sydney is the University of New South Wales; Tavryda V.I. Vernadsky National
     University is Taurida National University; GIKI, USP, AITU, Atyrau University twice each; "CTU Open" is the
     contest held at CTU). A node named with a CMS string gets the institution's name (the string stays an alias).
  2. Every node no contest's site points at and with no node under it is removed, repeatedly (a city whose
     last institution went goes too). The removed nodes are kept in data/locations-removed-2026-12-10.json.
Ids of removed nodes are not given out again. Idempotent.

Usage: python3 tools/retire_location_nodes_2026_12_10.py [--write]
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
from catalogue import Dumper, dump_series, load_series  # noqa: E402

TOOL = "retire_location_nodes_2026_12_10.py"
MERGE = {"au-sydney-unsw-sydney": "au-sydney-unsw", "ua-simferopol-tavryda-v-i-vernadsky": "ua-simferopol-taurida",
         # found by the multi-site placement of 2026-12-10: the same institution twice, or a node named after the contest
         "pk-topi-giki": "pk-topi-gik", "br-sao-paulo-usp": "br-sao-paulo-universidade-de-sao-paulo",
         "kz-astana-aitu": "kz-astana-it-university",
         "kz-atyrau-kh-dosmukhamedov-atyrau-university": "kz-atyrau-kh-dosmukhamedov",
         "cz-prague-ctu-open": "cz-prague-ctu"}
RENAME = {"in-coimbatore-amrita-tamil-nadu-india": "Amrita Vishwa Vidyapeetham, Coimbatore"}   # was a CMS string


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    nodes = {n["id"]: n for n in doc["locations"]}
    series = load_series()
    touched, moved = set(), []
    for sid, sdoc in series.items():
        for c in sdoc["contests"]:
            for s in c.get("sites") or []:
                if s.get("location") in MERGE:
                    moved.append((c["id"], s["location"], MERGE[s["location"]]))
                    s["location"] = MERGE[s["location"]]
                    touched.add(sid)
    for old, new in MERGE.items():
        if old in nodes:
            al = nodes[new].setdefault("aliases", [])
            for x in [nodes[old]["name"], *(nodes[old].get("aliases") or [])]:
                if x not in al and x != nodes[new]["name"]:
                    al.append(x)
    for nid, name in RENAME.items():
        if nid in nodes and nodes[nid]["name"] != name:
            nodes[nid].setdefault("aliases", []).append(nodes[nid]["name"])
            nodes[nid]["name"] = name
    used = collections.Counter()
    for sdoc in series.values():
        for c in sdoc["contests"]:
            for s in c.get("sites") or []:
                used[s.get("location")] += 1
    from catalogue import load_non_mainline
    for c in load_non_mainline():
        for s in c.get("sites") or []:
            used[s.get("location")] += 1
    removed = []
    while True:
        kids = collections.Counter(n.get("parent") for n in nodes.values())
        gone = [i for i, n in nodes.items() if not used[i] and not kids[i] and n["type"] in ("institution", "city")]
        if not gone:
            break
        for i in gone:
            removed.append(nodes.pop(i))
    print(f"{len(moved)} sites moved to the surviving node; {len(removed)} nodes removed:",
          ", ".join(f"{n['id']} ({n['name']})" for n in removed))
    if not a.write:
        return 0
    doc["locations"] = [n for n in doc["locations"] if n["id"] in nodes]
    p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    out = ROOT / "data" / "locations-removed-2026-12-10.json"
    old = json.loads(out.read_text()) if out.exists() else {"removed": [], "moved": []}
    old["removed"] += [n for n in removed if n["id"] not in {x["id"] for x in old["removed"]}]
    old["moved"] += [list(m) for m in moved]
    out.write_text(json.dumps(old, indent=1, ensure_ascii=False) + "\n")
    print("written:", ", ".join(sorted(touched)), "and locations.yaml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
