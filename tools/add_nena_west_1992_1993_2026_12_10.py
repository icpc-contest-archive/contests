#!/usr/bin/env python3
"""The Western preliminaries of the Northeast regional of 1992 and 1993, at SUNY Oswego (Fredrik, 2026-12-10, on
the 1992 preliminaries named in ACM's list: "Agreed. we should create them as needed").

1992: ACM's list of the 1992-93 regional contest directors, dates and sites as of 6 Oct 1992 names three
preliminaries on 17 Oct 1992; the Western one, at SUNY Oswego, is the line the catalogue has as nena-west (Oswego
and RIT; Paul Tymann ran it at Oswego and took it to RIT). The Eastern (Providence College) and Central (SUNY
Albany) preliminaries of that list are not created here: which series they belong to is a ruling.
1993: Tymann's own post to comp.edu of 3 Oct 1993 ("We are sponsoring one of the preliminary rounds for ACM
Northeast programming contest ... at the Oswego site"). It says "Saturday, October 17th"; 17 October 1993 was a
Sunday (it was a Saturday in 1992), and the preliminaries we know ran on Saturdays, so the day entered is Saturday
16 October, not confirmed.
Both are known from announcements made before the contest. Idempotent.

Usage: python3 tools/add_nena_west_1992_1993_2026_12_10.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

TOOL = "add_nena_west_1992_1993_2026_12_10.py"
R92 = "http://www.acm.org/contest/archive/regional_info/_1992/regional_directors.txt"
NEW = [
    {"id": "nena-west-1992", "season": 1993, "name": "1992 Northeast Western Preliminary", "date": "1992-10-17",
     "location": "SUNY Oswego, Oswego, NY", "sites": [{"location": "us-oswego-suny"}], "parent": "nena-1992",
     "next": "nena-west-1993",
     "sources": [{"url": R92, "roles": ["report"], "as_of": "19961229235807"}],
     "provenance": [
         "ran: ACM's list of the 1992-93 regional contest directors, dates and sites as of 6 Oct 1992 — Northeast: "
         "'Preliminary Contests Will Be Held On 10/17/92', 'SUNY Oswego, Oswego NY [Western Preliminary]', the championship "
         f"on 11/7/92 at Western New England College ({R92}, Wayback 1996-12-29); written before the contest, so the day and "
         "the place are the planned ones and not confirmed (2026-12-10)"]},
    {"id": "nena-west-1993", "season": 1994, "name": "1993 Northeast Western Preliminary", "date": "1993-10-16",
     "location": "SUNY Oswego, Oswego, NY", "sites": [{"location": "us-oswego-suny"}], "parent": "nena-1993",
     "next": "nena-west-1998",
     "sources": [{"url": "news:1993Oct3.171328.4251@oswego.Oswego.EDU", "roles": ["report"]}],
     "provenance": [
         "ran: Paul Tymann (SUNY Oswego) to comp.edu, 3 Oct 1993: 'We are sponsoring one of the preliminary rounds for ACM "
         "Northeast programming contest. The date for the contest is Saturday, October 17th ... the contest at the Oswego "
         "site' (news:1993Oct3.171328.4251@oswego.Oswego.EDU); written before the contest (2026-12-10)",
         "date 1993-10-16: the post says 'Saturday, October 17th', but 17 October 1993 was a Sunday (it was a Saturday in "
         "1992); the preliminaries whose day we know ran on Saturdays, so Saturday 16 October is entered; the contest day is "
         "not confirmed (2026-12-10)"]},
]


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    doc = series["nena-west"]
    ids = [c["id"] for c in doc["contests"]]
    added = [c for c in NEW if c["id"] not in ids]
    doc["contests"] = added + doc["contests"]
    print("add:", [c["id"] for c in added])
    if write and added:
        dump_series("nena-west", doc, TOOL)
        print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
