#!/usr/bin/env python3
"""The captured documents of maratona.sbc.org.br (decision 56), checked against their copies on 2026-12-09.

data/published-read-2026-12-09.json has one verdict per document of archive/topup-published-2026-12-09.json:
the copy's text was extracted (pdftotext; the slide texts of a .pptx; a text file as it is) and compared
with what the source claims: a problem set must carry titles of its set (or, for a translated version, a
problem-set cover), a practice set the words of a practice session, an information or time-limit sheet
its limits, a site scoreboard the BOCA score page with score cells, a report the judge's run list,
statistics or PC² report. A text match, not a reading of the whole document.
`confirmed`: "; not read yet" becomes "; checked 2026-12-09: <what>". `noted`: it becomes "; <what>"
(no copy to read, or a copy whose text cannot be extracted). Idempotent.
Usage: python3 tools/apply_published_read_2026_12_09.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_published_read_2026_12_09.py"


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-read-2026-12-09.json").read_text())
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched, n = set(), {"confirmed": 0, "noted": 0}
    for r in rows:
        c = byid[r["contest"]]
        s = cat.find_source(c, r["url"])
        if s is None or "; not read yet" not in (s.get("note") or ""):
            continue
        new = f"; checked 2026-12-09: {r['what']}" if r["verdict"] == "confirmed" else f"; {r['what']}"
        s["note"] = s["note"].replace("; not read yet", new)
        n[r["verdict"]] += 1
        touched.add(where[c["id"]])
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], TOOL)
    print(n, "in", len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
