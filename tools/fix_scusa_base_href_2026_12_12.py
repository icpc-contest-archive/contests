#!/usr/bin/env python3
"""SCUSA 2002-2006: the problems pages (acm<year>.scusa.lsu.edu/problems/) carry <base href="https://acm<year>.scusa.lsu.edu/">,
so their links "problems/1.pdf" mean /problems/1.pdf. The census ignored <base> and resolved them to
/problems/problems/1.pdf; plan zzq (2026-12-10) took those addresses over, and so did the capture of 10b and the repo-gap
fetch, which found nothing there. A mistake in earlier work, found 2026-12-12 by a scan of the linking pages of every
plan for <base> (13 pages; only these five were affected). The 55 sources get the right address; their url state,
"no copy" verdict and as_of (about the wrong address) go and they are "not read yet" again; the notes on the loose
files name the right folder; plan zzq and the repo-gap fetch list are corrected too, so that nothing re-adds the wrong
addresses. Idempotent. Usage: python3 tools/fix_scusa_base_href_2026_12_12.py"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "fix_scusa_base_href_2026_12_12.py"
BAD = re.compile(r"(https?://acm200[2-6]\.scusa\.lsu\.edu)/problems/problems/")
fix = lambda u: BAD.sub(r"\1/problems/", u)
doc = cat.load_series()["scusa"]
n = m = 0
for c in doc["contests"]:
    for s in cat.sources(c):
        if BAD.search(s["url"]):
            s["url"] = fix(s["url"])
            for k in ("url_state", "url_checked", "as_of", "archived"):
                s.pop(k, None)
            note = s.get("note") or ""
            note = re.sub(r"; (checked 2026-12-10: )?no copy: [^;]*$", "", note)
            if not s.get("held_in") and "not read yet" not in note:
                note += "; not read yet"
            s["note"] = note + "; address corrected 2026-12-12 (the census put it under problems/problems/, ignoring the page's <base href>)"
            n += 1
        if s.get("note") and BAD.search(s["note"]):
            s["note"] = fix(s["note"]); m += 1
cat.dump_series("scusa", doc, TOOL)
for p in [ROOT / "data" / "published-documents-2026-12-08zzq.json", ROOT / "data" / "repo-gap-fetch-2026-12-10.json"]:
    t = p.read_text()
    if BAD.search(t):
        p.write_text(BAD.sub(r"\1/problems/", t))
print(n, "addresses corrected;", m, "notes")
