#!/usr/bin/env python3
"""Catalogue side of the copies description round 8 found useless (data/describe/run8-2026-12-11: 27 not the
document, 12 another contest's), dealt with in the archive on 2026-12-12 as round 7's 29 were (Fredrik 2026-12-06:
a source that is empty or does not hold what it claims is dropped or reclassified; 2026-12-10: copies that are not
the document "should be dropped completely"; 2026-12-11: copies holding an HTML page instead of the document are
dropped). The list, with what was done to each copy, is ../archive/reports/run8-useless-copies-2026-12-12.json.

- The 36 website copies were emptied into the host crawls (trim_host_crawls.py 1.2's emptying, `emptied` with
  read run8-2026-12-11). The catalogue does not list website copies (data/website-index.json does: rebuild it with
  tools/index_websites.py), so they need nothing here.
- brazil-first-phase-2022: the Wayback copy of the YouTube video (20221008163134) is YouTube's "update your browser"
  page; it left the archive and archive/index.json. The source's as_of named that snapshot, so it goes (the only
  200 snapshot of the address, 20221008164524, is queued in ../archive/topup-snapshots-2026-12-12.json).
- ukraine-2018's 2.pdf (both copies) and wf-1991's Usenet report are another contest's documents: kept in the
  archive with a content_caveat; their sources are NOT moved here (listed in the report for a decision).

Dry run by default; --write applies. Idempotent.
Usage: python3 tools/drop_run8_copies_2026_12_12.py [--write]"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "drop_run8_copies_2026_12_12.py"
DIRS = ["brazil-first-phase/brazil-first-phase-2022/report/20221008-wayback-92b40f0b"]   # copies dropped from the archive
AS_OF = {("brazil-first-phase-2022", "https://www.youtube.com/watch?v=tXyFdZgKi7o", "20221008163134")}  # as_of naming a dropped snapshot
write = "--write" in sys.argv[1:]
n = {"as_of": 0, "archived": 0}
idx = json.loads((ARCH / "index.json").read_text()) if (ARCH / "index.json").exists() else {"captures": []}
for d in DIRS:   # the archive side was done on 2026-12-12; say so if it is undone
    if (ARCH / d).exists() or any(x["path"].startswith(d + "/") for x in idx["captures"]):
        print(f"warning: {d} is still in the archive or archive/index.json")
series = cat.load_series()
for sid in sorted({c.rsplit("-", 1)[0] for c, _, _ in AS_OF} | {d.split("/")[0] for d in DIRS}):
    hit = False
    for c in series[sid]["contests"]:
        for s in cat.sources(c):
            if (c["id"], s.get("url"), s.get("as_of")) in AS_OF:
                print(f"{c['id']}: {s['url']}: as_of {s['as_of']} goes (the snapshot is not the document)")
                s.pop("as_of"); n["as_of"] += 1; hit = True
            a = s.get("archived") or []
            b = [p for p in a if not any(p.startswith(d + "/") for d in DIRS)]
            if b != a:
                print(f"{c['id']}: {s['url']}: archived {a} -> {b}")
                if b:
                    s["archived"] = b
                else:
                    s.pop("archived", None)
                n["archived"] += 1; hit = True
    if hit and write:
        cat.dump_series(sid, series[sid], TOOL)
print(n, "written" if write else "(dry run; --write applies)")
