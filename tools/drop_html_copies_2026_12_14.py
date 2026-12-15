#!/usr/bin/env python3
"""(2026-12-14 run: HTML pages and Git LFS pointers.) Copies that hold an HTML page where the address is a document are dropped (Fredrik 2026-12-11:
"Yes, definitely", after the ruling of 2026-12-10 that copies which are not the document "should be dropped
completely"). The list, with what each copy is, is data/html-copies-dropped-2026-12-14.json (11 copies of the capture of
topup-provenance-2026-12-14). The files leave the archive, their entries leave archive/index.json, and the sources
stop listing them; an address marked live whose copy was such a page becomes replaced. Idempotent. Usage: python3 tools/drop_html_copies_2026_12_14.py"""
import collections, json, os, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "drop_html_copies_2026_12_14.py"
REPLACED = {(r["contest"], r["url"]) for r in json.loads((Path(__file__).resolve().parent.parent / "data" / "html-copies-dropped-2026-12-14.json").read_text())["copies"]
            if r["what"].startswith("an HTML page")}  # an LFS pointer says nothing about the address
drop = json.loads((ROOT / "data" / "html-copies-dropped-2026-12-14.json").read_text())["copies"]
paths = {d["path"] for d in drop}
n = collections.Counter()
ip = ARCH / "index.json"
idx = json.loads(ip.read_text())
keep = [x for x in idx["captures"] if x["path"] not in paths]
if len(keep) != len(idx["captures"]):
    n["index"] = len(idx["captures"]) - len(keep)
    idx["captures"] = keep
    ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False))
others = {os.path.dirname(x["path"]) for x in keep}  # folders still holding a kept capture
for p in sorted(paths):
    d = os.path.dirname(p)
    if d not in others and (ARCH / d).is_dir():
        shutil.rmtree(ARCH / d); n["folders"] += 1
    elif (ARCH / p).exists():
        (ARCH / p).unlink(); n["files"] += 1
for sid, doc in cat.load_series().items():
    hit = False
    for c in doc["contests"]:
        for s in cat.sources(c):
            a = s.get("archived") or []
            b = [p for p in a if p not in paths]
            if b != a:
                if b:
                    s["archived"] = b
                else:
                    s.pop("archived", None)
                n["sources"] += 1; hit = True
            if (c["id"], s.get("url")) in REPLACED and s.get("url_state") == "live":
                s["url_state"] = "replaced"; s["url_checked"] = "2026-12-14"; n["replaced"] += 1; hit = True
    if hit:
        cat.dump_series(sid, doc, TOOL)
print(dict(n))
