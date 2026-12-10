#!/usr/bin/env python3
"""Copies that are not the document are dropped (Fredrik 2026-12-10: "They should be dropped completely").
- seusa-2002 abba.pdf, Bridge.pdf, Champion.pdf: the only Wayback snapshots (2012-12-03) are an ICPCWiki page
  the old address redirected to (text/html, 33,187 bytes, the same bytes for all three);
- ecna-2019 ecna2019.pdf: the Wayback snapshot of 2024-06-29 is a 1,440-byte HTML page;
- hungary-2005 itport.hu/hir/544: the Wayback snapshot of 2006-06-23 is another ITport article ("Földrengés
  előrejelzés Linuxal", earthquake prediction with Linux) and the live address is today ITport's front page.
The capture folders are deleted from the archive, their entries leave archive/index.json, and the sources stop
listing them. Idempotent. Usage: python3 tools/drop_bad_copies_2026_12_10.py"""
import json, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "drop_bad_copies_2026_12_10.py"
DIRS = ["seusa/seusa-2002/problem/20121203-wayback-398d08be", "seusa/seusa-2002/problem/20121203-wayback-674fa063",
        "seusa/seusa-2002/problem/20121203-wayback-c2dc7537", "ecna/ecna-2019/problemset/20240629-wayback-c6894558",
        "hungary/hungary-2005/report/20060623-wayback-eef1c7a0", "hungary/hungary-2005/report/20261210-live-ec21d4c7"]
AS_OF = {("http://www.itport.hu/hir/544", "20060623105418")}  # as_of that named a snapshot which is not the document
n = {"dirs": 0, "index": 0, "sources": 0}
for d in DIRS:
    if (ARCH / d).exists():
        shutil.rmtree(ARCH / d); n["dirs"] += 1
ip = ARCH / "index.json"
idx = json.loads(ip.read_text())
keep = [x for x in idx["captures"] if not any(x["path"].startswith(d + "/") for d in DIRS)]
n["index"] = len(idx["captures"]) - len(keep)
if n["index"]:
    idx["captures"] = keep
    ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
series = cat.load_series()
for sid in ("seusa", "ecna", "hungary"):
    hit = False
    for c in series[sid]["contests"]:
        for s in cat.sources(c):
            if (s.get("url"), s.get("as_of")) in AS_OF:
                s.pop("as_of"); n["sources"] += 1; hit = True
            a = s.get("archived") or []
            b = [p for p in a if not any(p.startswith(d + "/") for d in DIRS)]
            if b != a:
                if b:
                    s["archived"] = b
                else:
                    s.pop("archived", None)
                n["sources"] += 1; hit = True
    if hit:
        cat.dump_series(sid, series[sid], TOOL)
print(n)
