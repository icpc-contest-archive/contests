#!/usr/bin/env python3
"""Follow-ups to tools/apply_rulings_2026_12_12.py (Fredrik, 2026-12-12: "Shouldn't we add it to the catalogue?" of
the Hong Kong chapter's 1995 contest, and "Continue with the remaining open questions").

1. hong-kong-chapter-1995. The chapter's contest is Hong Kong's own contest of its universities, so it falls under the
   rule for Asia's national contests (DEFINITIONS.md): it advances to the regionals its schools entered. The 1995
   contest (problem set held) is entered with parent taiwan-1995, whose standings list four Hong Kong universities.
   The series becomes subregional; 1993 and 1994, whose winners went straight to the Finals, keep the Finals as
   parent. The chapter's other editions (1991, 1992, 1996 on) are not entered here: each needs its season's regional
   standings read for its parent.
2. Four regionals of fall 1980 named in a collection of regional problems in HQ's papers (the Bills Archive scan
   lidia-bin-scans/1505_Bin3_ContainerYY_0001): nena-1980, pacnw-1980, rmc-1980, ncna-1980. Contests only: the
   problems on those pages are not listed and not filed until Fredrik clears them.

Idempotent. Usage: python3 tools/apply_followups_2026_12_12b.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import BILLS, HK_PAST, make_set, reorder  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_followups_2026_12_12b.py"
DAY = "2026-12-12"
HK_SPC95 = "http://www.cs.hku.hk/~kao/spc/spc95.ps"
T95 = "http://swt.edu/~ch01/Teams95.htm"
YY = f"a collection of regional problems in HQ's papers ({BILLS}lidia-bin-scans/1505_Bin3_ContainerYY_0001; no address)"

HK95 = {
    "id": "hong-kong-chapter-1995", "season": 1996, "name": "ACM Hong Kong Scholastic Programming Contest 1995",
    "location": "Hong Kong", "cms_ids": [], "sites": [{"location": "hk-hong-kong"}], "parent": "taiwan-1995",
    "sources": [{"url": HK_PAST, "roles": ["winners"], "scope": "champion"},
                {"url": HK_SPC95, "roles": ["problemset"], "contains": ["statement"], "as_of": "19970522204853"}],
    "problems": {"set": "hong-kong-chapter-1995"},
    "provenance": [
        f"ran: the chapter's list of past contest winners has 1995, City University of Hong Kong ({HK_PAST}, live, read "
        f"{DAY}); the problem set, 'ACM Hong Kong Scholastic Programming Contest 1995', six questions, four hours "
        f"({HK_SPC95}, Wayback 1997-05-22, from the chapter's 1997 contest pages)",
        "parent taiwan-1995, inferred (DEFINITIONS.md, Asia's national contests: a contest of a country with no "
        "regional that season advances to the regionals its schools entered): the standings of the Taipei regional of "
        f"5 November 1995 list the Hong Kong University of Science and Technology, City University of Hong Kong, the "
        f"Chinese University of Hong Kong and the University of Hong Kong ({T95}, our copy)",
        f"entered {DAY} (Fredrik: 'Shouldn't we add it to the catalogue?'); date and host are not known"],
    "notes": "champion: City University of Hong Kong",
}
HK_NOTES = (
    "The ACM Hong Kong Chapter's own contest, held since 1991 for one team from each institution in Hong Kong (later "
    "Macao too); the chapter calls it a local contest. It is Hong Kong's contest of its universities, so it is in the "
    "catalogue under the rule for Asia's national contests: an edition advances to the regionals its schools entered. "
    "In 1993 and 1994 the winner went straight to the World Finals as Hong Kong's team (the Far East was one region "
    "then, with one place for Taiwan and one for Hong Kong), so those two have the Finals as parent. Entered so far: "
    "1993, 1994 and 1995; the other editions wait for their season's regional standings to be read (rulings of "
    "2026-12-12).")

NEW80 = {
    "nena": {"id": "nena-1980", "season": 1981, "name": "ACM NE Regional Programming Contest", "date": "1980-11-15",
             "location": "United States Coast Guard Academy, New London, Connecticut", "cms_ids": [],
             "sites": [{"location": "us-new-london-uscga"}], "parent": "wf-1981", "next": "nena-1983",
             "provenance": [f"ran: one of its problems is in {YY}, page 2, headed 'ACM NE REGIONAL PROGRAMMING CONTEST, "
                            f"U.S.C.G. ACADEMY 15 November 1980'; date and place from that heading ({DAY})"]},
    "pacnw": {"id": "pacnw-1980", "season": 1981, "name": "4th Annual ACM Pacific Regional Programming Contest",
              "date": "1980-12-20", "location": "California State University, Sacramento", "cms_ids": [],
              "sites": [{"location": "us-sacramento-csus"}], "parent": "wf-1981", "next": "pacnw-1989",
              "provenance": [f"ran: one of its problems is in {YY}, page 2, headed '4TH ANNUAL ACM PACIFIC REGIONAL "
                             f"PROGRAMMING CONTEST, December 20, 1980 CSU, Sacramento'; date and place from that heading "
                             f"({DAY})",
                             "the Pacific region (Alaska, British Columbia, Washington, Oregon, northern California, "
                             "western Nevada) is the one the catalogue has as pacnw"]},
    "rmc": {"id": "rmc-1980", "season": 1981, "name": "1980-81 ACM Mountain Region Programming Contest", "cms_ids": [],
            "parent": "wf-1981", "next": "rmc-1989",
            "provenance": [f"ran: two of its problems are in {YY}, page 18, headed '1980-81 ACM Mountain Region "
                           f"Programming Contest'. No date or host is known; entered under the fall of 1980 ({DAY})",
                           "the Mountain region is the one the catalogue has as rmc (Poucher's 1990 report calls the "
                           "regional of fall 1989 'Mountain Region' too)"]},
    "ncna": {"id": "ncna-1980", "season": 1981, "name": "1980-81 ACM North Central Regional Programming Contest",
             "cms_ids": [], "parent": "wf-1981", "next": "ncna-1982",
             "provenance": [f"ran: two of its problems are in {YY}, page 1, headed '1980-81 ACM NORTH CENTRAL REGIONAL "
                            "PROGRAMMING CONTEST, East Section'. No date or host is known; entered under the fall of "
                            f"1980 ({DAY})"],
             "notes": "the held page is the East Section's; the regional ran in sections"},
}

SET95 = make_set("hong-kong-chapter-1995", "hong-kong-chapter-1995", [
    ("1", "Crossword Puzzles"), ("2", "Permutations and Inversions"), ("3", "Common Stored-Value Ticket"),
    ("4", "Numeric Puzzle"), ("5", "Path Checking in Graphs"), ("6", "List Processing")],
    [f"numbers and titles read from the organisers' PostScript problem set ({HK_SPC95}, Wayback 19970522204853), held "
     f"in icpc-problem-archive/hong-kong-chapter-1995 ({TOOL})"],
    repo="icpc-problem-archive/hong-kong-chapter-1995")


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    touched, log = set(), []

    hk = series["hong-kong-chapter"]
    ids = [c["id"] for c in hk["contests"]]
    if "hong-kong-chapter-1995" not in ids:
        hk["contests"].append(HK95)
        c94 = next(c for c in hk["contests"] if c["id"] == "hong-kong-chapter-1994")
        c94["next"] = "hong-kong-chapter-1995"
        hk["contests"][hk["contests"].index(c94)] = reorder(c94)
        hk["series"]["tier"] = "subregional"
        hk["series"]["notes"] = HK_NOTES
        touched.add("hong-kong-chapter")
        log.append("hong-kong-chapter-1995 added (parent taiwan-1995); series is subregional")

    for sid, new in NEW80.items():
        doc = series[sid]
        if new["id"] not in [c["id"] for c in doc["contests"]]:
            assert doc["contests"][0]["id"] == new["next"], (sid, doc["contests"][0]["id"])
            doc["contests"] = [new] + doc["contests"]
            touched.add(sid)
            log.append(f"{new['id']} added")

    p95 = ROOT / "problemsets" / "hong-kong-chapter-1995.yaml"
    print(len(log), "changes;", "1 new set" if not p95.exists() else "")
    for x in log:
        print(" ", x)
    if not write:
        return 0
    if not p95.exists():
        p95.write_text(dump_set(SET95))
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
