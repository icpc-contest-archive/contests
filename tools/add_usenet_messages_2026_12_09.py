#!/usr/bin/env python3
"""Fourth batch of Usenet sources: the broader sweep of 660 more newsgroups (general, announcement,
education and programming groups of the regional, national and big hierarchies,
_hunt/usenet-mine-2026-12-09). Same rules and steps as tools/add_usenet_messages_2026_12_08.py.

werc-1993 also gets its date: the last call says the contest itself is on Sunday 14 November 1993
(seminar and practice on the 13th), which is the day the CHipCie archive index gives.

  python3 tools/add_usenet_messages_2026_12_09.py [--archived]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_usenet_messages_2026_12_08 as a  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

W93 = "<1993Oct5.164211.7234@swan.pyr>"
a.M.clear()
a.M.update({
    W93: ("uk.announce", "West European Region, last call for participation, 5 Oct 1993"),
    "<36fda9$5i4@sparky.sterling.com>": ("news.announce.conferences",
                                         "Northwestern European Regional Contest, call for participation, 29 Sep 1994"),
    "<Pine.GSO.3.95.961102010524.23524A-100000@eddie>": ("can.university.grad", "Re: Best CS Schools, 2 Nov 1996"),
    "<gfernandez-EE4166.10472124082000@news.rmit.edu.au>": ("aus.students", "ATTENTION: ACM PROGRAMMING CONTEST, 24 Aug 2000"),
})
a.S[:] = [
    ("werc-1993", W93, "report", None, None),
    ("werc-1994", "<36fda9$5i4@sparky.sterling.com>", "report", None, None),
    ("ecna-1996", "<Pine.GSO.3.95.961102010524.23524A-100000@eddie>", "report", None, None),
    ("south-pacific-2000", "<gfernandez-EE4166.10472124082000@news.rmit.edu.au>", "report", None, None),
]


def werc_1993_date() -> None:
    series = load_series()
    doc = series["werc"]
    c = next(x for x in doc["contests"] if x["id"] == "werc-1993")
    if c.get("date"):
        return
    new = {}
    for k, v in c.items():
        if k == "location":
            new["date"] = "1993-11-14"
        new[k] = v
    c.clear()
    c.update(new)
    c.setdefault("provenance", []).append(
        "date 1993-11-14: the last call for participation (uk.announce, 5 Oct 1993, " + a.url_of(W93) + ") puts the seminar "
        "and practice session on Saturday 13 November and the contest on Sunday 14 November 1993; the CHipCie "
        "archive index gives November 14 too (2026-12-09)")
    dump_series("werc", doc, "add_usenet_messages_2026_12_09.py")
    print("werc-1993: date 1993-11-14")


if __name__ == "__main__":
    rc = a.main()
    if "--archived" not in sys.argv:
        werc_1993_date()
    raise SystemExit(rc)
