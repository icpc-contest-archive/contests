#!/usr/bin/env python3
"""Three contest days that the whole xcpcio boards put in question (2026-12-12).

The boards saved whole on 2026-12-12 show their own start time. For 29 of 32 it is the catalogue's
contest day; for three it is not, and each was looked into (the date rule in DEFINITIONS.md: a document
of the contest wins; a gap of a week or more is looked into before anything changes):

- aec-2022: 2023-03-26 -> 2023-03-25. The organisers' invitation gives 24-26 March 2023 with the contest
  on the morning of the second day; the board starts 2023-03-25 10:00 (China time).
- nanchang-2019: 2019-11-29 -> 2019-11-10. The organisers' participant handbook has the contest on
  10 November, 9:00-14:00; the board's clock (2019-11-11 09:00) is a day late.
- qingdao-2018: stays 2018-11-04. The contest was held 3-4 November 2018 at China University of Petroleum;
  the board's clock (2018-10-21 09:00) is not the contest day.

Safe to run again.  Usage: python3 tools/apply_board_dates_2026_12_12.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_board_dates_2026_12_12.py"
CHANGES = {
    "aec-2022": ("2023-03-25",
                 "date 2023-03-25 (was 2023-03-26): the organisers' invitation gives 24-26 March 2023 at Shanghai "
                 "University with the contest on the morning of the second day "
                 "(https://icpc.pku.edu.cn/docs/20230210083021615378.pdf, schedule in "
                 "https://icpc.pku.edu.cn/docs/20221221182550042638.pdf), and the contest's board starts "
                 "2023-03-25 10:00 China time (https://board.xcpcio.com/icpc/47th/ec-final); read 2026-12-12"),
    "nanchang-2019": ("2019-11-10",
                      "date 2019-11-10 (was 2019-11-29): the organisers' participant handbook has the warm-up on "
                      "9 November and the contest on 10 November 2019, 9:00-14:00 "
                      "(https://acm.zju.edu.cn/wiki/trac/attachments/2019-team0x03-C03/南昌2019ICPC参赛手册.pdf); "
                      "the start time on the xcpcio board (2019-11-11 09:00) is a day late; read 2026-12-12"),
    "qingdao-2018": (None,
                     "date 2018-11-04 kept: the contest was held 3-4 November 2018 at China University of Petroleum "
                     "(https://en.nefu.edu.cn/info/1039/1273.htm); the start time on the xcpcio board "
                     "(2018-10-21 09:00) is not the contest day; read 2026-12-12"),
}


def main() -> int:
    write = "--write" in sys.argv
    ser = cat.load_series()
    touched = set()
    for sid, d in ser.items():
        for c in d["contests"]:
            ch = CHANGES.get(c["id"])
            if not ch:
                continue
            day, line = ch
            prov = c.setdefault("provenance", [])
            if line in prov:
                continue
            if day and c.get("date") != day:
                print(c["id"], c.get("date"), "->", day)
                c["date"] = day
            prov.append(line)
            touched.add(sid)
    if write:
        for sid in sorted(touched):
            cat.dump_series(sid, ser[sid], TOOL)
    print(f"{len(touched)} series" + (" (written)" if write else " (dry run; --write to apply)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
