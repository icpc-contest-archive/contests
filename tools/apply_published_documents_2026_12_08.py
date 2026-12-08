#!/usr/bin/env python3
"""Documents the organisers published that no contest cited (ruling of 2026-12-08, first family).

Reads data/published-documents-2026-12-08.json (`added`): files on contest.felk.cvut.cz, the site of
CTU Open and of the CERC editions held in Prague, found by the link census of 2026-12-04.
A statement file is a `problem` source of its problem (or a `problemset` source when it is the whole
set or its introduction); an archive of test data or solutions is recorded with `held_in`, the
problem-archive repo that holds its content, and is never captured into the contest archive.
Idempotent. Usage: python3 tools/apply_published_documents_2026_12_08.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402


def main() -> int:
    rows = json.loads((ROOT / "data" / "published-documents-2026-12-08.json").read_text())["added"]
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched, n = set(), 0
    for r in rows:
        c = byid[r["contest"]]
        if cat.find_source(c, r["url"]):
            continue
        held = r.get("held_in")
        note = f"published on the contest's site, linked from {r['from']} (added 2026-12-08)" + ("" if held else "; not read yet")
        cat.add_source(c, r["url"], r["role"], problem=r.get("problem"), scope=r.get("scope"),
                       contains=r.get("contains"), held_in=held, note=note)
        touched.add(where[c["id"]]); n += 1
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], "apply_published_documents_2026_12_08.py")
    print(n, "sources added in", len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
