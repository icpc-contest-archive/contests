#!/usr/bin/env python3
"""The six contests whose document names another place than the one on record (2026-12-10), settled one by one.

  hefei-2008   the schedule (acm.ustc.edu.cn) puts the contest at USTC's West Campus student activity centre: the
               Hefei site becomes the University of Science and Technology of China (the matcher had held it back
               as a near-name of UESTC in Chengdu).
  nwerc-2009   hosted by FAU, in Nuremberg (the slides): FAU's Nuremberg campus, beside its Erlangen node (as UiT
               Narvik is beside UiT Tromsø).
  mexico-2026  ESCOM of the IPN, Mexico City: the site sat at a node for ESCOM filed under Tlaquepaque (Jalisco);
               ESCOM is a school of the IPN, so the site goes to the IPN (as the Gran Premio rounds held there).
  taurida-2020 V.I. Vernadsky Crimean Federal University, Simferopol: the university Taurida National University
               became part of in 2014; its names become aliases of the node, which keeps its place in the tree.
  acpc-2017, acpc-2020  no change: the problem-set covers name the organiser, the Arab Academy for Science,
               Technology and Maritime Transport, with the venue city (Sharm El-Sheikh, Luxor), both on record; the
               Academy's node is its Alexandria campus.
Idempotent. Usage: python3 tools/document_place_rulings_2026_12_10.py [--write]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "document_place_rulings_2026_12_10.py"
NEW = [("cn-hefei-ustc", "University of Science and Technology of China", "cn-hefei", ["USTC", "中国科学技术大学"]),
       ("de-nuremberg-fau", "Friedrich-Alexander University Erlangen-Nuremberg, Nuremberg", "de-nuremberg", None)]
ALIASES = {"ua-simferopol-taurida": ["V.I. Vernadsky Crimean Federal University", "Crimean Federal University"]}
SET = [  # contest, location on record, new location, what the document says, where
    ("hefei-2008", "cn-hefei", "cn-hefei-ustc",
     "University of Science and Technology of China, Hefei (West Campus student activity centre, 西区学生活动中心)",
     "http://acm.ustc.edu.cn/ (description round 2026-11-16)"),
    ("nwerc-2009", "de-nuremberg", "de-nuremberg-fau", "Friedrich-Alexander-University Erlangen-Nuremberg, Nuremberg",
     "http://2009.nwerc.eu/index.php (description round 2026-11-16)"),
    ("mexico-2026", "mx-tlaquepaque-superior-computo", "mx-mexico-city-ipn",
     "Escuela Superior de Cómputo (ESCOM), Instituto Politécnico Nacional, Mexico City",
     "https://finals2026.icpcmexico.org/ (description round 2026-11-16)"),
    ("taurida-2020", "ua-simferopol-taurida", "ua-simferopol-taurida", "V.I. Vernadsky Crimean Federal University, Simferopol",
     "http://ejudge.cfuv.ru (description round 2026-11-16)"),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    LOC = load_locations()
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    touched, n = set(), 0
    for cid, was, new, value, src in SET:
        sid, c = where[cid]
        phys = [s for s in c.get("sites") or [] if not s.get("type")]
        line = f"location {value} read from {src}; placed 2026-12-10"
        if any(s.get("location") == new for s in phys) and line in (c.get("provenance") or []):
            continue
        if was != new:
            hit = [s for s in phys if s.get("location") == was]
            assert len(hit) == 1, (cid, was)
            hit[0]["location"] = new
        c.setdefault("provenance", []).append(line)
        touched.add(sid)
        n += 1
        print(" ", cid, was, "->", new)
    print(n, "contests;", len([x for x in NEW if x[0] not in LOC]), "new nodes")
    if not a.write:
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    for nid, name, parent, aliases in NEW:
        if any(x["id"] == nid for x in L):
            continue
        node = {"id": nid, "name": name, "type": "institution", "parent": parent, **({"aliases": aliases} if aliases else {})}
        pi = next(i for i, x in enumerate(L) if x["id"] == parent)
        end = pi + 1
        while end < len(L) and L[end].get("parent") == parent:
            end += 1
        L.insert(next((i for i in range(pi + 1, end) if L[i]["id"] > nid), end), node)
    for nid, extra in ALIASES.items():
        x = next(x for x in L if x["id"] == nid)
        x["aliases"] = (x.get("aliases") or []) + [e for e in extra if e not in (x.get("aliases") or [])]
    p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    print("written:", ", ".join(sorted(touched)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
