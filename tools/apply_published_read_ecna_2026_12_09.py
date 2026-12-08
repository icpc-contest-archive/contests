#!/usr/bin/env python3
"""The captured documents of icpc-ecna.ysu.edu (decision 56), checked against their copies on 2026-12-09.

data/published-read-ecna-2026-12-09.json has one verdict per document of
archive/topup-published-ecna-2026-12-09.json: the copy's text (pdftotext; the strings of a PostScript
file) was searched for the titles the problem repo's status.yaml lists for the contest (or for its
practice problems). `confirmed`: "; not read yet" becomes "; checked 2026-12-09: <what>"; `noted`: it
becomes "; <what>".
Also: PastResults/2019/ecna2019.pdf was called `replaced` by the capture run because the Wayback
snapshot of 2024-06-29 it compared with is an HTML page, not the PDF; the live copy is the problem set
(11 of 11 titles), so the state is `live` and the snapshot is not recorded as the source's `as_of`.
Idempotent. Usage: python3 tools/apply_published_read_ecna_2026_12_09.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_published_read_ecna_2026_12_09.py"
FALSE_REPLACED = "https://icpc-ecna.ysu.edu/PastResults/2019/ecna2019.pdf"


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-read-ecna-2026-12-09.json").read_text())
    series = cat.load_series()
    doc = series["ecna"]
    byid = {c["id"]: c for c in doc["contests"]}
    n = {"confirmed": 0, "noted": 0, "state": 0}
    for r in rows:
        s = cat.find_source(byid[r["contest"]], r["url"])
        if s is None:
            continue
        if "; not read yet" in (s.get("note") or ""):
            new = f"; checked 2026-12-09: {r['what']}" if r["verdict"] == "confirmed" else f"; {r['what']}"
            s["note"] = s["note"].replace("; not read yet", new)
            n[r["verdict"]] += 1
        if r["url"] == FALSE_REPLACED and s.get("url_state") == "replaced":
            s["url_state"] = "live"
            s.pop("as_of", None)
            s["note"] += "; the Wayback snapshot of 2024-06-29 is an HTML page, not this file"
            n["state"] += 1
    if any(n.values()):
        for c in doc["contests"]:
            cat.normalise_contest(c)
        cat.dump_series("ecna", doc, TOOL)
    print(n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
