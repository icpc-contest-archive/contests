#!/usr/bin/env python3
"""Drop the descriptions of trimmed website crawls that the run of 2026-12-10 did not check again.

The crawls of shared whole hosts were trimmed on 2026-12-10 (../archive/reports/trim-host-crawls-2026-12-09.json);
run7-trimmed read again every description of such a copy, but 15 were not in its packs: the source's newest copy is
another crawl (the round read that one), or the source no longer matches. Their text was written from the crawl
before the trim, so they go; a later round reads the copies again. Idempotent.

Usage: python3 tools/drop_unchecked_trimmed_descriptions_2026_12_10.py
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from describe_apply import Lit, _Dumper  # noqa: E402

trimmed = set(json.loads((ROOT.parent / "archive" / "reports" / "trim-host-crawls-2026-12-09.json").read_text())["trimmed"])
n = 0
for f in sorted((ROOT / "data" / "source-descriptions").glob("*/*.yaml")):
    doc = yaml.safe_load(f.read_text())
    keep = [e for e in doc.get("sources") or [] if not (e.get("copy") in trimmed and str(e.get("read")) < "2026-12-10")]
    if len(keep) == len(doc.get("sources") or []):
        continue
    for e in doc["sources"]:
        if e not in keep:
            print(f"{doc['contest']}: {e['url']}")
    n += len(doc["sources"]) - len(keep)
    doc["sources"] = keep
    for e in keep:
        e["description"] = Lit(e["description"])
    f.write_text(f.read_text().split("\n", 1)[0] + "\n" + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))
print(n, "descriptions dropped")
