#!/usr/bin/env python3
"""Descriptions follow their source: the Brazilian booklets that gran-premio-centroamerica-2020 ... -2025 cited
went to the Gran Premio de México's round of that day (ruling of 2026-12-09: the Gran Premio de Centroamérica is
one contest a year); their descriptions go to that round's file. Where the round already has a description of the
address, the Centroamérica one is dropped. Idempotent.

    python3 tools/move_centroamerica_descriptions_2026_12_10.py
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_contests  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402
from resources import norm_key  # noqa: E402

D = ROOT / "data" / "source-descriptions"


def dump(f, doc):
    for e in doc["sources"]:
        e["description"] = Lit(e["description"])
    f.parent.mkdir(exist_ok=True)
    f.write_text("# Written by tools/describe_apply.py from readings of the copies we hold. See README.md in data/source-descriptions.\n"
                 + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))


contests = load_contests()
n = 0
for f in sorted((D / "gran-premio-centroamerica").glob("*.yaml")):
    doc = yaml.safe_load(f.read_text())
    cid = doc["contest"]
    mine = {norm_key(s["url"]) for s in contests[cid].get("sources") or []}
    keep = []
    for e in doc.get("sources") or []:
        k = norm_key(e["url"])
        if k in mine:
            keep.append(e)
            continue
        year = cid[-4:]
        to = [x for x, c in contests.items() if x.startswith("gran-premio-mexico-") and x.endswith(year) and c.get("parent") == f"gran-premio-mexico-{year}"
              and any(norm_key(s["url"]) == k for s in c.get("sources") or [])]
        if len(to) != 1:
            keep.append(e)
            print("left", cid, e["url"], to)
            continue
        tf = D / contests[to[0]]["_series"] / f"{to[0]}.yaml"
        tdoc = yaml.safe_load(tf.read_text()) if tf.exists() else {"contest": to[0], "sources": []}
        if not any(norm_key(x["url"]) == k for x in tdoc["sources"]):
            tdoc["sources"].append(e)
            dump(tf, tdoc)
            print(cid, "->", to[0], e["url"])
        else:
            print(cid, "dropped (described at", to[0], ")", e["url"])
        n += 1
    if len(keep) != len(doc.get("sources") or []):
        doc["sources"] = keep
        dump(f, doc)
print("moved or dropped:", n)
