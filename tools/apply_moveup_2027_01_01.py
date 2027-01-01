#!/usr/bin/env python3
"""tehran-1999: the organisers' page (https://icpc.sharif.edu/1999/home78.html) answers and was crawled on 2027-01-01
(contests that "can move up by fetching a known copy", Fredrik, 2027-01-01). Its state, and the venue it names.
A second run changes nothing."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

DAY = "2027-01-01"


def main() -> int:
    d = load_series()["tehran"]
    c = next(c for c in d["contests"] if c["id"] == "tehran-1999")
    s = next(s for s in c["sources"] if s["url"] == "https://icpc.sharif.edu/1999/home78.html")
    if s.get("url_checked") == DAY and c["sites"][0]["location"] == "ir-tehran-sut":
        print("nothing to do")
        return 0
    s["url_state"], s["url_checked"] = "live", DAY
    c["sites"][0]["location"] = "ir-tehran-sut"
    add_line(c, "venue Sharif University of Technology: read from the held copy of the contest's website, "
                f"'Asia Region Tehran Site hosted by Sharif University of Technology … Contest Date: Nov 21 1999' ({DAY})")
    dump_series("tehran", d, Path(__file__).name)
    print("tehran-1999: website live, venue set")
    return 0


if __name__ == "__main__":
    sys.exit(main())
