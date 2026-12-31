#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-31 on names and venues (reports/names-and-venues-2026-12-31.md).

1. A name in another language than English goes in as the organisers print it (24 contests).
2. wf-1980 at Rockhurst College and wf-1991 at the San Antonio Convention Center, with what they rest on said.
3. The Eleventh and Thirteenth Annual South Central Regionals are contests: scusa-1979 (19 January 1980), scusa-1981 (16 January 1982).
A second run changes nothing.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line, put  # noqa: E402
from apply_facts_run8_2026_12_12 import insert_nodes  # noqa: E402
from catalogue import Dumper, add_source, dump_series, load_series  # noqa: E402

DAY = "2026-12-31"
AMP = "Akademickie Mistrzostwa Polski w Programowaniu Zespołowym"
SITE = "the contest's website"
SM = "Svenska mästerskapet för studenter"
NAME = {
    "poland-1996": ("I Ogólnopolskie Zawody w Programowaniu Zespołowym", SITE + " (printed there without accents)"),
    "poland-1997": ("II Ogólnopolskie Zawody w Programowaniu Zespołowym", SITE),
    **{f"poland-{1998 + i}": (f"{r} {AMP}", SITE) for i, r in enumerate("III IV V VI VII VIII IX X XI".split())},
    "poland-2007": (f"XII {AMP}", "the University of Warsaw's list of achievements"),
    **{f"croatia-{y}": (f"Natjecanje timova studenata informatičara hrvatskih sveučilišta {y}", SITE) for y in (2007, 2008, 2024, 2025, 2026)},
    "norway-2000": ("NM i programmering for studenter 2000", "the problem set"),
    "norway-2001": ("NM i programmering 2001", "the contest's list of teams"),
    "sweden-1997": (f"{SM} i programmering", "the running text of " + SITE),
    "sweden-1998": (SM, "the running text of " + SITE),
    "sweden-1999": ("Svenska mästerskapen i programmering", "the contest's poster"),
    "sweden-2000": (SM, "the running text of " + SITE),
    "sweden-2001": (SM, "the running text of " + SITE),
}
PAPER = "https://dl.acm.org/doi/10.1145/800038.801055"
CITE = "J. R. Comer, R. R. Wier and J. R. Rinewalt, Programming Contests, SIGCSE Bulletin 15(1), 1983, pp. 241-244"


def main() -> int:
    series = load_series()
    by = {c["id"]: (sid, c) for sid, d in series.items() for c in d["contests"]}
    p = ROOT / "locations.yaml"
    text = p.read_text()
    doc = yaml.safe_load(text)
    if insert_nodes(doc["locations"], [("us-san-antonio-convention-center", "San Antonio Convention Center", "institution", "us-san-antonio", None, None)]):
        hdr = "".join(x for x in text.splitlines(True) if x.startswith("#"))
        p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    touched = set()
    for cid, (name, src) in NAME.items():
        sid, c = by[cid]
        if not c.get("name"):
            put(c, "name", name)
            add_line(c, f"name read from {src}, in its own language (ruling of {DAY})")
            touched.add(sid)
        assert c["name"] == name, cid
    for cid, was, to, why in (
            ("wf-1980", "us-kansas-city", "us-kansas-city-rockhurst",
             "venue Rockhurst College: the NCA Quarterly, summer 1980, on teams that came there 'to compete in the fourth annual National Scholastic "
             "Programming Contest'; known from the Internet Archive's search snippets only, the page is not held"),
            ("wf-1991", "us-san-antonio", "us-san-antonio-convention-center",
             "venue San Antonio Convention Center: the call for papers of the ACM Computer Science Conference 1991, which the finals were part of; "
             "the contest's own schedule says only 'Gallery (across from Hilton)' (the Bills Archive, wf1991)")):
        sid, c = by[cid]
        s, = c["sites"]
        if s["location"] == was:
            s["location"] = to
            add_line(c, f"{why} (ruling of {DAY})")
            touched.add(sid)
        assert s["location"] == to
    sc = series["scusa"]["contests"]
    for cid, season, nth, date, nxt in (("scusa-1979", 1980, "Eleventh", "1980-01-19", "scusa-1980"),
                                        ("scusa-1981", 1982, "Thirteenth", "1982-01-16", "scusa-1982")):
        if cid in by:
            continue
        c = {"id": cid, "season": season, "name": f"{nth} Annual South Central Regional Programming Contest", "date": date, "cms_ids": [],
             "parent": f"wf-{season}", "next": nxt, "sources": [],
             "provenance": [f"ran: {CITE}, prints two of its problems, headed with this name and day (ruling of {DAY})"]}
        add_source(c, PAPER, "report", note="the organisers' paper on the South Central contest, with two problems of each contest of 1980, 1981 and 1982")
        sc.insert(next(i for i, x in enumerate(sc) if x["id"] == nxt), c)
        by[cid] = ("scusa", c)
        touched.add("scusa")
    c = by["scusa-1980"][1]
    if c["next"] != "scusa-1981":
        c["next"] = "scusa-1981"
        add_source(c, PAPER, "report", note="the organisers' paper on the South Central contest, with two problems of each contest of 1980, 1981 and 1982")
        touched.add("scusa")
    for sid in sorted(touched):
        dump_series(sid, series[sid], Path(__file__).name)
    print(len(touched), "series written:", *sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
