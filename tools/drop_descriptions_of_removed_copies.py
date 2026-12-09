#!/usr/bin/env python3
"""Drop the source descriptions read from copies that a split of host crawls removed.

A description belongs to the copy it was read from (data/source-descriptions/README.md). The website
copies listed as removed in ../archive/reports/split-host-crawls-<host>-<day>.json (written by
../archive/tools/split_host_crawls.py) are gone, and a contest now holds only the page it cites; their
descriptions go, and the next description round reads the new copy. Only those: a description whose copy
merely moved to another folder is not touched here. Idempotent.

Usage: python3 tools/drop_descriptions_of_removed_copies.py ../archive/reports/split-host-crawls-icpc.pku.edu.cn-2026-12-09.json
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from describe_apply import Lit, _Dumper  # noqa: E402

removed = set(json.loads(Path(sys.argv[1]).read_text())["removed"])
n = 0
for f in sorted((ROOT / "data" / "source-descriptions").glob("*/*.yaml")):
    doc = yaml.safe_load(f.read_text())
    keep = [e for e in doc.get("sources") or [] if e["copy"].rstrip("/") not in removed]
    if len(keep) == len(doc.get("sources") or []):
        continue
    for e in doc["sources"]:
        if e not in keep:
            print(f"{doc['contest']}: {e['url']} (copy {e['copy']} was a slice of a host crawl)")
            n += 1
    doc["sources"] = keep
    for e in keep:
        e["description"] = Lit(e["description"])
    f.write_text(f.read_text().split("\n", 1)[0] + "\n" + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))
print(n, "descriptions dropped")
