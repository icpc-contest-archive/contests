#!/usr/bin/env python3
"""The capture of queue topup-published-2026-12-12c (the third-party pass and the files of the organisers held but not cited, 130 documents), checked against the copies.

data/published-read-j-2026-12-14.json has one verdict per document: `confirmed` turns "; not read yet" into
"; checked 2026-12-14: <what>", `noted` into "; <what>". Same mechanics as tools/apply_published_read_d_2026_12_10.py.
Idempotent. Usage: python3 tools/apply_published_read_j_2026_12_14.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "apply_published_read_j_2026_12_14.py"
REG = ROOT / "registry" / "non-mainline.yaml"


def new_note(r):
    return (f"; checked 2026-12-14: {r['what']}" if r["verdict"] == "confirmed" else f"; {r['what']}")


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-read-j-2026-12-14.json").read_text())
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
