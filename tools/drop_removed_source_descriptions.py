#!/usr/bin/env python3
"""Drop the descriptions of sources a ruling took off their contest.

A description is of a source of a contest. When the source leaves the contest by a ruling
(data/removed-sources.json) and no longer is one of its sources, the description goes too, as
describe_apply.py does at its next write for the contest. A description whose address simply moved to
another contest is not touched (move_descriptions_2026_12_08.py moves those). A file left with no
description is deleted when the folder allows it, else left with an empty list. Idempotent.

Usage: python3 tools/drop_removed_source_descriptions.py
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_contests  # noqa: E402
from describe_apply import Lit, _Dumper  # noqa: E402
from resources import norm_key  # noqa: E402

contests = load_contests()
removed = {cid: {norm_key(u) for u in urls} for cid, urls in json.loads((ROOT / "data" / "removed-sources.json").read_text()).items()
           if isinstance(urls, list)}
n = 0
for f in sorted((ROOT / "data" / "source-descriptions").glob("*/*.yaml")):
    doc = yaml.safe_load(f.read_text())
    cid = doc["contest"]
    cited = {norm_key(s["url"]) for s in (contests.get(cid) or {}).get("sources") or []}
    keep = [e for e in doc.get("sources") or []
            if norm_key(e["url"]) in cited or norm_key(e["url"]) not in removed.get(cid, ())]
    gone = len(doc.get("sources") or []) - len(keep)
    if not gone:
        continue
    for e in doc["sources"]:
        if e not in keep:
            print(f"{cid}: {e['url']}")
    n += gone
    doc["sources"] = keep
    for e in keep:
        e["description"] = Lit(e["description"])
    head = f.read_text().split("\n", 1)[0] + "\n"
    f.write_text(head + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))
print(n, "descriptions dropped")
