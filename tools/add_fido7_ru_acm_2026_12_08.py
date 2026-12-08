#!/usr/bin/env python3
"""Two threads of the Russian FidoNet group about ACM contests (fido7.ru.acm), read on Google Groups
(_hunt/browser-bundles/hunt-fido7-ru-acm-threads-2026-12-08): the Internet Archive's copy of the group
has lost its Cyrillic, so the address is the Google Groups thread.

- south-russia-2000: the organisers' helper announces that the quarterfinal of the South Volga
  region starts on 10 October (posted 2 Oct 2000), with teams and results online at contest.sgu.ru.
- west-neerc-2002: participants compare the quarterfinals of November 2002: in the western zone six
  BSU teams and six Baltic teams were among the first twelve.

  python3 tools/add_fido7_ru_acm_2026_12_08.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import add_source, dump_series, load_series  # noqa: E402

G = "https://groups.google.com/g/fido7.ru.acm/c/"


def main() -> int:
    series = load_series()
    by_id = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    sid, c = by_id["south-russia-2000"]
    add_source(c, G + "E3S6dQSsXSM", "report")
    if not c.get("date"):
        new = {}
        for k, v in c.items():
            if k == "location":
                new["date"] = "2000-10-10"
            new[k] = v
        c.clear()
        c.update(new)
        c.setdefault("provenance", []).append(
            f"date 2000-10-10: 'the quarterfinal of the South Volga region starts on 10 October', posted to fido7.ru.acm on "
            f"2 Oct 2000 by a helper of the organisers ({G}E3S6dQSsXSM); the day it started, one source (2026-12-08)")
    dump_series(sid, series[sid], "add_fido7_ru_acm_2026_12_08.py")
    sid, c = by_id["west-neerc-2002"]
    add_source(c, G + "Kzw5fnl_GSk", "report")
    dump_series(sid, series[sid], "add_fido7_ru_acm_2026_12_08.py")
    print("south-russia-2000: report, date 2000-10-10; west-neerc-2002: report")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
