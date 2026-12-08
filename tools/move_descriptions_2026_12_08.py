#!/usr/bin/env python3
"""Descriptions follow their source: the preliminary-round documents moved from bapc-YYYY and
brazil-YYYY to the preliminary contests on 2026-12-08; their descriptions move with them."""
import json, re, sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_contests  # noqa: E402
from resources import norm_key  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402

D = ROOT / "data" / "source-descriptions"
contests = load_contests()
cites = {}
for cid, c in contests.items():
    for s in c.get("sources") or []:
        cites.setdefault(norm_key(s["url"]), set()).add(cid)
caps = {}
for c in json.loads((ROOT / "data" / "archive-index.json").read_text())["captures"]:
    if c.get("url"):
        caps.setdefault((c["contest"], norm_key(c["url"])), []).append(c["path"])


def dump(f, doc):
    for e in doc["sources"]:
        e["description"] = Lit(e["description"])
    f.parent.mkdir(exist_ok=True)
    f.write_text("# Written by tools/describe_apply.py from readings of the copies we hold. See README.md in data/source-descriptions.\n"
                 + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))


moved = 0
for f in sorted(D.glob("bapc/*.yaml")) + sorted(D.glob("brazil/*.yaml")):
    doc = yaml.safe_load(f.read_text())
    cid = doc["contest"]
    keep = []
    for e in doc.get("sources") or []:
        k = norm_key(e["url"])
        homes = cites.get(k, set())
        if cid in homes or len(homes) != 1:
            keep.append(e)
            continue
        to = next(iter(homes))
        paths = sorted(caps.get((to, k), []))
        if paths:
            new = paths[-1]
            e["copy"] = new if re.search(r"\.[A-Za-z0-9]+$", e["copy"]) else new.rsplit("/", 1)[0]
        tf = D / contests[to]["_series"] / f"{to}.yaml"
        tdoc = yaml.safe_load(tf.read_text()) if tf.exists() else {"contest": to, "sources": []}
        if any(norm_key(x["url"]) == k for x in tdoc["sources"]):
            print("already described at", to, e["url"]); continue
        tdoc["sources"].append(e)
        dump(tf, tdoc)
        moved += 1
        print(cid, "->", to, e["url"], "| copy", e["copy"])
    if len(keep) != len(doc.get("sources") or []):
        doc["sources"] = keep
        dump(f, doc)
print("moved", moved)
