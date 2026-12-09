#!/usr/bin/env python3
"""The captures of 2026-12-10 (decision 56), checked against the copies.

data/published-read-d-2026-12-10.json has one verdict per document of archive/topup-published-2026-12-09d.json
(365: competition.binus.ac.id, scorelatam.naquadah.com.br, chipcie.wisv.ch, cerc.tcs.uj.edu.pl,
acmicpc-pacnw.org) and archive/topup-published-2026-12-10.json (52: the Delft local contests in the
registry). The copy's text was read (pdftotext; HTML and text files as text):
  - a single problem's file: the set's title for its letter is in the text (where the set's letters are
    not known, the file is headed "Problem <letter>" and holds one of the set's titles);
  - a problem set: how many of the set's titles are in the text (a division's set holds part of them;
    a translated set holds none) and how it opens;
  - other documents: how they open.
`confirmed`: "; not read yet" becomes "; checked 2026-12-10: <what>"; `noted`: it becomes "; <what>"
(no copy, a scan, an image, an unreadable text layer). `live`: the run called the address dead after a
503 from its own proxy; the address answers. A source cited by several contests is read once and the
note is set on every contest that cites it. The registry is edited as text (its other entries keep their
wrapping). fpc-2020's date is the problem set's (11 June 2020, not the archive page's 1 June).
Idempotent. Usage: python3 tools/apply_published_read_d_2026_12_10.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "apply_published_read_d_2026_12_10.py"
REG = ROOT / "registry" / "non-mainline.yaml"


def new_note(r):
    return (f"; checked 2026-12-10: {r['what']}" if r["verdict"] == "confirmed" else f"; {r['what']}")


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-read-d-2026-12-10.json").read_text())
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
    t = t.replace("- id: fpc-2020\n  name: Freshmen Programming Contest 2020\n  date: '2020-06-01'",
                  "- id: fpc-2020\n  name: Freshmen Programming Contest 2020\n  date: '2020-06-11'")
    REG.write_text(t)
    print(n, "in", len(touched), "series files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
