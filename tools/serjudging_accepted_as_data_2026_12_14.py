#!/usr/bin/env python3
"""Fredrik 2026-12-14 ("Agreed"): until it is ruled whether serjudging.vanb.org's "accepted" archives are judges'
solutions or contestants' submissions (open since 2026-12-09), its sources are recorded as holding statements and
data only: `solutions` is taken out of their contains, with a note. Idempotent.
Usage: python3 tools/serjudging_accepted_as_data_2026_12_14.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "serjudging_accepted_as_data_2026_12_14.py"
NOTE = ("its \"accepted\" archives are not counted as judges' solutions until that is ruled (2026-12-14)")


def main() -> int:
    series = cat.load_series()
    touched, n = set(), 0
    for sid, d in series.items():
        for c in d["contests"]:
            for s in cat.sources(c):
                if "serjudging.vanb.org" in s["url"] and "solutions" in (s.get("contains") or []):
                    s["contains"] = [x for x in s["contains"] if x != "solutions"]
                    if NOTE not in (s.get("note") or ""):
                        s["note"] = ((s.get("note") or "").rstrip() + "; " + NOTE).lstrip("; ")
                    touched.add(sid); n += 1
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], tool=TOOL)
    print(f"solutions taken out of {n} serjudging.vanb.org sources in {len(touched)} series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
