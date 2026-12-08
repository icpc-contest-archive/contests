#!/usr/bin/env python3
"""One more thread of fido7.ru.acm, read on Google Groups (see add_fido7_ru_acm_2026_12_08.py):
uzbekistan-2002 — posted 6 Nov 2002, "Uzbekistan has held the first ACM quarterfinal in its history".
It gives no results; it says the contest was over by 6 November 2002 and was the country's first.

  python3 tools/add_fido7_ru_acm_2026_12_09.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import add_source, dump_series, load_series  # noqa: E402

URL = "https://groups.google.com/g/fido7.ru.acm/c/lrWxQQNm504"


def main() -> int:
    series = load_series()
    for sid, doc in series.items():
        for c in doc["contests"]:
            if c["id"] == "uzbekistan-2002":
                add_source(c, URL, "report",
                           note="posted 6 Nov 2002: Uzbekistan has held the first ACM quarterfinal in its history; "
                                "no results (fido7.ru.acm threads read 2026-12-08)")
                dump_series(sid, doc, "add_fido7_ru_acm_2026_12_09.py")
                print("uzbekistan-2002: report")
                return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
