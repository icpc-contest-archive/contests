#!/usr/bin/env python3
"""Two documents made sources as what they are (2026-12-14).

- nanchang-2019: the organisers' participant handbook (the document its contest day was read from on
  2026-12-12) becomes a `report` source (information sheets are reports, ruling of 2026-12-11).
- ukraine-2013: https://vntu.edu.ua/images/aucpc2/report.pdf was cited as `web`; it is the two-page
  "AUCPC 2 STAGE Report" (read from the Wayback copy of 2015-04-30), a `report`.

Safe to run again.  Usage: python3 tools/apply_handbook_and_report_2026_12_14.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_handbook_and_report_2026_12_14.py"
HANDBOOK = "https://acm.zju.edu.cn/wiki/trac/attachments/2019-team0x03-C03/南昌2019ICPC参赛手册.pdf"
REPORT = "https://vntu.edu.ua/images/aucpc2/report.pdf"


def main() -> int:
    write = "--write" in sys.argv
    ser = cat.load_series()
    touched = set()
    c = next(c for c in ser["nanchang"]["contests"] if c["id"] == "nanchang-2019")
    _s, changed = cat.add_source(c, HANDBOOK, "report", note=(
        "the organisers' participant handbook (38 pages: welcome, schedule with the warm-up on 9 November and "
        "the contest on 10 November 2019, rules, venue), as a team of Zhejiang University filed it on its wiki; "
        "added 2026-12-14"))
    if changed:
        touched.add("nanchang")
    c = next(c for c in ser["ukraine"]["contests"] if c["id"] == "ukraine-2013")
    s = cat.find_source(c, REPORT)
    if s is not None and s["roles"] != ["report"]:
        s["roles"] = ["report"]
        s["note"] = ((s["note"] + "; ") if s.get("note") else "") + (
            "was `web`: the file is the two-page 'AUCPC 2 STAGE Report' (the second stage of 11 September 2013, "
            "143 teams at five sites), read from the Wayback copy of 2015-04-30; a report (2026-12-14)")
        touched.add("ukraine")
    if write:
        for sid in sorted(touched):
            cat.dump_series(sid, ser[sid], TOOL)
    print(f"{len(touched)} series" + (" (written)" if write else " (dry run; --write to apply)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
