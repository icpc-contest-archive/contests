#!/usr/bin/env python3
"""The capture of queue e of 2026-12-10 (decision 56, icpc.baylor.edu), checked against the copies.

data/published-read-e-2026-12-10.json has one verdict per document of archive/topup-published-2026-12-09e.json
(224). The host refuses every request (403); the copies are Wayback snapshots. Text read with pdftotext,
the strings of Word and PostScript files; a tar was listed. `confirmed`: "; not read yet" becomes
"; checked 2026-12-10: <what>" (the set's title for the problem's letter or the only set title in the
text, or how the document opens); `noted`: no copy, a Wayback snapshot that is not the file, or an
unreadable text layer. Same mechanics as tools/apply_published_read_d_2026_12_10.py.
Idempotent. Usage: python3 tools/apply_published_read_e_2026_12_10.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "apply_published_read_e_2026_12_10.py"
REG = ROOT / "registry" / "non-mainline.yaml"


def new_note(r):
    return (f"; checked 2026-12-10: {r['what']}" if r["verdict"] == "confirmed" else f"; {r['what']}")


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-read-e-2026-12-10.json").read_text())
    by_url = {r["url"]: r for r in rows}
    series = cat.load_series()
    touched, n = set(), {"series": 0, "registry": 0, "live": 0}
    for sid, d in series.items():
        for c in d["contests"]:
            for s in cat.sources(c):
                r = by_url.get(s["url"])
                if not r:
                    continue
                if "; not read yet" in (s.get("note") or ""):
                    s["note"] = s["note"].replace("; not read yet", new_note(r))
                    n["series"] += 1
                    touched.add(sid)
                if r.get("live") and s.get("url_state") == "dead":
                    s["url_state"] = "live"
                    n["live"] += 1
                    touched.add(sid)
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], TOOL)
    lines = REG.read_text().split("\n")
    cur = None
    for i, l in enumerate(lines):
        if l.startswith("  - url: "):
            cur = by_url.get(l[len("  - url: "):])
        elif not l.startswith("    "):
            cur = None
        elif cur and l.startswith("    note: ") and "; not read yet" in l:
            what = new_note(cur)
            if l.startswith("    note: '"):
                what = what.replace("'", "''")
            lines[i] = l.replace("; not read yet", what)
            n["registry"] += 1
    t = "\n".join(lines)
    REG.write_text(t)
    print(n, "in", len(touched), "series files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
