#!/usr/bin/env python3
"""The captured documents of decision 56, checked against their copies on 2026-12-08.

data/published-read-2026-12-08.json has one verdict per document: the copy's text was extracted
(pdftotext; the strings of a PostScript file) and compared with what the source claims: a statement
must carry the words of its problem's title, a site scoreboard must be a BOCA score page, and so on.
A text match, not a reading of the whole document. Confirmed sources lose "not read yet"; six
sources the check showed to be filed under the wrong problem are corrected (FIX).
Idempotent. Usage: python3 tools/apply_published_read_2026_12_08.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

FIX = {  # url ending -> (letter, title read on the copy)
    "/11prg/solved/result.pdf": ("H", "Ambiguous Result"), "/11prg/solved/result.ps": ("H", "Ambiguous Result"),
    "/13prg/solved/fl.pdf": ("A", "Fractional Lotion"), "/13prg/solved/fl.ps": ("A", "Fractional Lotion"),
    "/13prg/solved/fo.pdf": ("D", "Fence Orthogonality"), "/13prg/solved/fo.ps": ("D", "Fence Orthogonality"),
}
OTHER = {
    "/18prg/solved/presentation.pdf": "a slide deck whose text cannot be extracted; not read",
    "/15prg/solved/fox.ps": "the PostScript version of fox.pdf, whose text was checked; not opened itself",
    "/15prg/solved/owl.ps": "the PostScript version of owl.pdf, whose text was checked; not opened itself",
}


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-read-2026-12-08.json").read_text())
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched, n = set(), {"checked": 0, "corrected": 0, "noted": 0}
    for r in rows:
        c = byid[r["contest"]]
        s = cat.find_source(c, r["url"])
        if s is None or "not read yet" not in (s.get("note") or ""):
            continue
        fix = next((v for k, v in FIX.items() if r["url"].endswith(k)), None)
        other = next((v for k, v in OTHER.items() if r["url"].endswith(k)), None)
        if fix:
            was = f"{'/'.join(s['roles'])}{' ' + s['problem'] if s.get('problem') else ''}"
            s["roles"] = ["problem"]; s["problem"] = fix[0]; s["contains"] = ["statement"]
            s["note"] = s["note"].replace("; not read yet", f"; checked 2026-12-08: the statement of {fix[1]}")
            c.setdefault("provenance", []).append(f"{s['url']} was filed as {was}; its copy is the statement of {fix[1]} ({fix[0]}) (checked 2026-12-08)")
            n["corrected"] += 1
        elif other:
            s["note"] = s["note"].replace("; not read yet", f"; {other}"); n["noted"] += 1
        elif r["verdict"] == "confirmed":
            s["note"] = s["note"].replace("; not read yet", f"; checked 2026-12-08: {r['what']}"); n["checked"] += 1
        else:
            continue
        touched.add(where[c["id"]])
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], "apply_published_read_2026_12_08.py")
    print(n, len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
