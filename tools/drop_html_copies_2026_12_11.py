#!/usr/bin/env python3
"""Copies that hold an HTML page where the address is a document are dropped (Fredrik 2026-12-11:
"Yes, definitely", after the ruling of 2026-12-10 that copies which are not the document "should be dropped
completely"). The list, with what each copy is, is data/html-copies-dropped-2026-12-11.json (72 of the 74
captures with a document's extension and an HTML content type; the other two are kharagpur-2019's captures of
http://acm.iitkgp.ac.in, a page). The files leave the archive, their entries leave archive/index.json, and the
sources stop listing them. Three Kanpur addresses marked live whose live answer is the Kanpur Regional 2026
page become replaced. Idempotent. Usage: python3 tools/drop_html_copies_2026_12_11.py"""
import collections, json, os, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "drop_html_copies_2026_12_11.py"
REPLACED = {("kanpur-2020", "http://kanpur.indiaicpc.in/Result.pdf"),
            ("kanpur-2024", "http://kanpur.indiaicpc.in/Director_Report24.pdf"),
            ("kanpur-2025", "http://kanpur.indiaicpc.in/ranklist25.pdf")}
drop = json.loads((ROOT / "data" / "html-copies-dropped-2026-12-11.json").read_text())["copies"]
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
                s["url_state"] = "replaced"; s["url_checked"] = "2026-12-11"; n["replaced"] += 1; hit = True
    if hit:
        cat.dump_series(sid, doc, TOOL)
print(dict(n))
