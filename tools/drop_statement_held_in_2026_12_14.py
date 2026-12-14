#!/usr/bin/env python3
"""held_in marks a pack of problem material (DEFINITIONS.md): a document or archive holding only statements is
not a pack and is captured like any document. Removes held_in from sources whose contains is only statement
(or names), and from such rows of the decision-56 plans (data/published-documents-2026-12-08*.json), where the
census plans of 2026-12-08 to 2026-12-12 and the brief of 2026-12-14 had put it. Idempotent.
Usage: python3 tools/drop_statement_held_in_2026_12_14.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "drop_statement_held_in_2026_12_14.py"
ONLY = {"statement", "names"}


def main() -> int:
    series = cat.load_series()
    touched, n, gone = set(), 0, []
    for sid, d in series.items():
        for c in d["contests"]:
            for s in cat.sources(c):
                if s.get("held_in") and s.get("contains") and set(s["contains"]) <= ONLY:
                    gone.append((c["id"], s["url"])); del s["held_in"]; touched.add(sid); n += 1
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], tool=TOOL)
    m = 0
    for f in sorted((ROOT / "data").glob("published-documents-2026-12-08*.json")):
        doc = json.loads(f.read_text()); ch = False
        for r in doc["added"]:
            if r.get("held_in") and r.get("contains") and set(r["contains"]) <= ONLY:
                del r["held_in"]; ch = True; m += 1
        if ch:
            f.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"held_in removed from {n} statement-only sources in {len(touched)} series files; {m} plan rows")
    for x in gone:
        print("  ", *x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
