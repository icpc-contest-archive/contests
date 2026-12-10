#!/usr/bin/env python3
"""Drop the source descriptions read from website crawls that were emptied on 2026-12-10.

A crawl of a shared whole host that held nothing of its contest (neither the cited page nor a page of its
year) was emptied into the host crawl (../archive/tools/trim_host_crawls.py --empty-left-whole; the list is
`emptied` in ../archive/reports/trim-host-crawls-2026-12-10.json). A description read from such a crawl
describes nothing the contest holds; it goes, and a later round reads the cited page once it is captured
(../archive/site-queue-cited-pages-2026-12-10.json). Idempotent.

Usage: python3 tools/drop_descriptions_of_emptied_crawls_2026_12_10.py
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from describe_apply import Lit, _Dumper  # noqa: E402

rep = json.loads((ROOT.parent / "archive" / "reports" / "trim-host-crawls-2026-12-10.json").read_text())
emptied = {e if isinstance(e, str) else (e.get("dir") or e.get("capture")) for e in rep["emptied"]}
n = 0
for f in sorted((ROOT / "data" / "source-descriptions").glob("*/*.yaml")):
    doc = yaml.safe_load(f.read_text())
    keep = [e for e in doc.get("sources") or [] if (e.get("copy") or "").rstrip("/") not in emptied]
    if len(keep) == len(doc.get("sources") or []):
        continue
    n += len(doc["sources"]) - len(keep)
    doc["sources"] = keep
    for e in keep:
        e["description"] = Lit(e["description"])
    f.write_text(f.read_text().split("\n", 1)[0] + "\n" + yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=10000))
print(n, "descriptions dropped")
