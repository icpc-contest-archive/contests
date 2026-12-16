#!/usr/bin/env python3
"""ukraine-2013 ran on 11 September 2013, not on the 12th (2026-12-16).

The catalogue held 2013-09-12, the last day of the span on the problem set's cover ("Ukraine, September 10-12,
2013"). The organisers' report of the second stage (https://vntu.edu.ua/images/aucpc2/report.pdf, held from the
Wayback copy of 2015-04-30) names the day: "AUCPC II stage took place on the 11th of September, 2013", at the
five sites the catalogue lists, each of which the ICPC's own record also dates 2013-09-11. A report that names
the contest day decides (DEFINITIONS.md, the date of a contest).

Safe to run again.  Usage: python3 tools/apply_ukraine_2013_day_2026_12_16.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_ukraine_2013_day_2026_12_16.py"
LINE = ("date 2013-09-11 (was 2013-09-12, the last day of the span on the problem set's cover, 'September 10-12, 2013'): "
        "the organisers' report names the day, 'AUCPC II stage took place on the 11th of September, 2013' "
        "(https://vntu.edu.ua/images/aucpc2/report.pdf, our Wayback copy of 2015-04-30), and every site is dated "
        "2013-09-11 in the ICPC's record; read 2026-12-16")


def main() -> int:
    write = "--write" in sys.argv
    ser = cat.load_series()
    c = next(c for c in ser["ukraine"]["contests"] if c["id"] == "ukraine-2013")
    prov = c.setdefault("provenance", [])
    if LINE in prov:
        print("already applied")
        return 0
    print(c["id"], c.get("date"), "-> 2013-09-11")
    c["date"] = "2013-09-11"
    prov.append(LINE)
    if write:
        cat.dump_series("ukraine", ser["ukraine"], TOOL)
    print("written" if write else "dry run; --write to apply")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
