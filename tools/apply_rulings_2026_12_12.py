#!/usr/bin/env python3
"""Fredrik's rulings of 2026-12-12 on reports/allegheny-capital-hong-kong-nena-2026-12-10.md ("Agree on the open
issues"), with what the newspaper archives added the same day.

1. Allegheny and Capital. Two series, `allegheny` and `capital`: ACM's regions of eastern Pennsylvania, southern New
   Jersey and Delaware, and of Virginia, Maryland and the District of Columbia. Each held its own regional until fall
   1990; the Contest Group combined them on 5 April 1991 and the one contest of 2 November 1991 is the first of
   `mausa`. Only editions with a document of their own are entered (no inferred years): Allegheny 1987, 1989, 1990;
   Capital 1978, 1980, 1983, 1987, 1989, 1990. `mausa-1990` was the Capital contest and becomes `capital-1990` (its
   source description moves with it; its copy in ../archive keeps its folder for now, see the report). `mausa-1991`
   gets its day, place, name and results.
2. The 1992 Northeast preliminaries at SUNY Albany (Central) and Providence College (Eastern) join `nena-rpi` and
   `nena-central`.
3. Hong Kong, option A: the ACM Hong Kong Chapter's contests of 1993 and 1994, whose winners were Hong Kong's teams at
   the 1994 and 1995 Finals, are contests of a series of their own, `hong-kong-chapter`. The chapter's other editions
   are a local contest and stay out.
4. socal-1989: the CMS's site "The California State University" (the director's employer) is an administrative
   entry. socal-1990 and socal-1991 lose "San Diego State (Pacific-southern slot)", which had no source.
Also: the University of Delaware as a site of mausa-1995, -1996 and -1997; the three sites of awc-2023; the problem
sets filed in the problem archive the same day (capital-1980, capital-1989, capital-1990, allegheny-1990, mausa-1991,
hong-kong-chapter-1994).

Documents from Bill Poucher's papers (the Bills Archive, held by the ICPC history project) have no address: they are
cited in provenance by their path there and are not sources.

Idempotent. Usage: python3 tools/apply_rulings_2026_12_12.py [--write]
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, add_source, dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_rulings_2026_12_12.py"
DAY = "2026-12-12"
RULING = f"ruling of {DAY}"
BILLS = "the Bills Archive, held by the ICPC history project as sources/bills-archive/"
CR90 = (f"Bill Poucher's report on the 1990 contest, dated 30 Aug 1990 ({BILLS}wf1991/91 Finals/ContestReport.txt; no "
        "address)")
FIN90 = f"the finalists list of 29 Dec 1989 ({BILLS}finals-archive-1989-1999/originals/Contest Finals 1977-1990.txt)"
DIR90 = f"HQ's 1990 directors sheets ({BILLS}lidia-bin-scans/1505_Bin3_ContainerE_0010)"
ADV91 = f"'Winners Advancing to Contest Finals' ({BILLS}lidia-bin-scans/1505_Bin5_Container_Teams_0001)"
MAIL91 = (f"the Allegheny/Capitol regional's mailing of 8 Oct 1991 ({BILLS}lidia-bin-scans/1505_Bin5_ContainerT_0001), "
          "which encloses 'the problems from last years contests'")
SET91 = f"the contest's problem set ({BILLS}lidia-bin-scans/1505_Bin3_ContainerGGG_0005)"
SET89 = f"the contest's problem set ({BILLS}lidia-bin-scans/1505_Bin3_ContainerEEE_0007)"
SHEET88 = ("the spectator information sheet of the 1988 Finals (Marc Furon's files, held by the ICPC history project as "
           "sources/furon-documents/1988-finals-information.md; no address)")
MINUTES = f"the Contest Group's minutes of 5 April 1991 ({BILLS}lidia-bin-scans/1505_Bin3_ContainerE_0001)"
R92 = "http://www.acm.org/contest/archive/regional_info/_1992/regional_directors.txt"
DP = "https://dparchives.library.upenn.edu/?a=d&d=tdp19910306-01.2.12"
VC_CNC = "https://www.virginiachronicle.com/?a=d&d=TCL19911121.1.6"
VC_SFI = "https://www.virginiachronicle.com/?a=d&d=SFI19840621.1.11"
CW78 = "https://archive.org/details/sim_computerworld_1978-11-20_12_47"
ROA91 = "https://scholar.lib.vt.edu/VA-news/ROA-Times/issues/1991/rt9103/910322/03220693.htm"
HK_PAST = "https://acmhk.comp.polyu.edu.hk/contest/past.html"
HK_UST = "https://cse.hkust.edu.hk/acm/"
HK_SPC94 = "http://www.cs.hku.hk/~kao/spc/spc94.ps"
SAUNDERS = "https://www.eecis.udel.edu/~saunders/prog-contest.html"
GIKI23 = "https://giki.edu.pk/wp-content/uploads/2025/02/Event-Report-ICPC-Asia-West-Finals-23.pdf"

NEW_NODES = [  # (id, name, type, parent, geonameid, aliases, code)
    ("us-west-long-branch", "West Long Branch", "city", "us-nj", 5106275, None, None),
    ("us-west-long-branch-monmouth", "Monmouth University", "institution", "us-west-long-branch", None,
     ["Monmouth College (New Jersey)"], None),
    ("us-albany", "Albany", "city", "us-ny", 5106834, None, None),
    ("us-albany-suny", "University at Albany, SUNY", "institution", "us-albany", None, ["SUNY Albany"], None),
    ("us-ri", "Rhode Island", "region", "us", None, None, "RI"),
    ("us-providence", "Providence", "city", "us-ri", 5224151, None, None),
    ("us-providence-college", "Providence College", "institution", "us-providence", None, None, None),
    ("in-mathura-gla", "GLA University", "institution", "in-mathura", None, None, None),
]

ALLEGHENY = {
    "series": {
        "id": "allegheny", "name": "ACM Allegheny Region Scholastic Programming Contest", "tier": "regional",
        "region": "North America", "naming": "season-start",
        "lineage": [{"type": "continues-as", "series": "mausa", "year": 1991}],
        "notes": "The regional of ACM's Allegheny region: New Jersey south of and including Mercer and Monmouth counties, "
                 "Delaware, and Pennsylvania east of McKean, Elk, Clearfield, Cambria and Somerset counties (ACM's 1977 "
                 "chapter guide). Two teams to the Finals. Combined with the Capital region for fall 1991. Only editions "
                 f"with a document of their own are entered ({RULING})."},
    "contests": [
        {"id": "allegheny-1987", "season": 1988, "cms_ids": [], "parent": "wf-1988", "next": "allegheny-1989",
         "provenance": [
             f"ran: {SHEET88} lists the finalists by region: 'Allegheny | U. of Pennsylvania; Drexel'. No date or host "
             f"is known ({DAY})",
             "the Daily Pennsylvanian of 6 March 1991 says Pennsylvania's team had been third at the Finals three years "
             f"earlier ({DP})"],
         "notes": "teams advancing: University of Pennsylvania, Drexel University"},
        {"id": "allegheny-1989", "season": 1990, "date": "1989-11-11",
         "location": "Monmouth College, West Long Branch, New Jersey",
         "cms_ids": [], "sites": [{"location": "us-west-long-branch-monmouth"}],
         "parent": "wf-1990", "next": "allegheny-1990",
         "provenance": [
             f"ran: {CR90} lists the regional contests of fall 1989: 'Allegheny Region. Site: Monmouth College, Nov. 11. "
             f"Info: Paul Wolfgang, Director. 20 teams from 20 schools' ({DAY})",
             "date 1989-11-11: the day in Poucher's report, written after the contest; HQ's table of the 1989-90 "
             f"regional directors ({BILLS}fp3-conversions/1990/89-90 Reg. Directors (clean).csv) has 4 Nov for the same "
             "contest. The report is taken; the contest day is not confirmed",
             f"teams advancing: Bucknell and Swarthmore College, the Allegheny teams in {FIN90}"],
         "notes": "20 teams from 20 schools; regional contest director Paul Wolfgang; teams advancing: Bucknell "
                  "University, Swarthmore College"},
        {"id": "allegheny-1990", "season": 1991, "date": "1990-11-17", "location": "University of Delaware",
         "cms_ids": [], "sites": [{"location": "us-newark-de-delaware"}],
         "parent": "wf-1991", "next": "mausa-1991",
         "sources": [{"url": DP, "roles": ["report"]}],
         "problems": {"set": "allegheny-1990"},
         "provenance": [
             f"ran: {DIR90} have the Allegheny region's contest at the University of Delaware on 17 Nov 1990, 'date "
             f"tentative', director Paul Wolfgang; {ADV91} names Drexel and Pennsylvania ({DAY})",
             "date 1990-11-17 and the place are the planned ones of a sheet written before the contest; the contest day "
             "is not confirmed",
             "the Daily Pennsylvanian, 6 March 1991, 'Engineers to compete in Texas': 'The University's team finished "
             f"second in the regional competition, qualifying it for the finals' ({DP}; read in Fredrik's browser, "
             f"{DAY}). A team member describes two of the regional's problems (hidden words in blocks of letters; a "
             "schedule for a supercomputer, sequential or parallel); neither is among the six held problems headed "
             "'Allegheny Region 1990', and the second reads like Capital 1990's 'Parallel Task Scheduling'. Not "
             "resolved",
             f"problem set: six problems headed 'Allegheny Region 1990' in {MAIL91}"],
         "notes": "regional contest director Paul Wolfgang; teams advancing: Drexel University, University of "
                  "Pennsylvania (second in the regional)"},
    ],
}

CAPITAL_SERIES = {
    "id": "capital", "name": "ACM Capital Region Scholastic Programming Contest", "tier": "regional",
    "region": "North America", "naming": "season-start",
    "lineage": [{"type": "continues-as", "series": "mausa", "year": 1991}],
    "notes": "The regional of ACM's Capital region: Virginia, Maryland and the District of Columbia (ACM's 1977 chapter "
             "guide). Its own documents spell it both Capital and Capitol. Two teams to the Finals. Combined with the "
             f"Allegheny region for fall 1991. Only editions with a document of their own are entered ({RULING})."}

CAPITAL_NEW = [
    {"id": "capital-1978", "season": 1979, "name": "1978 ACM Capital Region Scholastic Programming Contest",
     "date": "1978-12-06", "location": "Washington, DC (at ACM's annual conference)", "cms_ids": [],
     "sites": [{"location": "us-washington"}], "parent": "wf-1979", "next": "capital-1980",
     "sources": [{"url": CW78, "roles": ["report"]}],
     "provenance": [
         "ran: Communications of the ACM, Sep and Nov 1978: 'a Capital Region Scholastic Programming Contest held in "
         "conjunction with acm 78', its winner to go to the national contest of February 1979 (read as full-text "
         "snippets by the ICPC history project; the issues are no longer in the Internet Archive's full-text index)",
         "Computerworld, 20 Nov 1978, p. 107, on ACM's annual conference in Washington on 4-6 December 1978: "
         f"'students will participate in the Capital Region Scholastic Programming Contest' ({CW78})",
         "date 1978-12-06: the last day of the conference's three days (DEFINITIONS.md, the date of a contest); the "
         "contest day is not confirmed. Written before the contest"]},
    {"id": "capital-1980", "season": 1981, "cms_ids": [], "parent": "wf-1981", "next": "capital-1983",
     "problems": {"set": "capital-1980"},
     "provenance": [
         "ran: one problem, 'Clipping', headed '1980 ACM CAPITOL REGION PROGRAMMING CONTEST', in a collection of "
         f"regional problems in HQ's papers ({BILLS}lidia-bin-scans/1505_Bin3_ContainerYY_0001, page 17). No date or "
         f"host is known ({DAY})"]},
    {"id": "capital-1983", "season": 1984, "cms_ids": [], "parent": "wf-1984", "next": "capital-1987",
     "sources": [{"url": VC_SFI, "roles": ["winners"], "scope": "champion"}],
     "provenance": [
         "ran: Washington and Lee University's yearbook, the Calyx of 1984, pictures a 'Delegation to the 1983 ACM "
         f"Capitol Region Scholastic Programming Contest' (Internet Archive full text, read 2026-12-10)",
         "champion Virginia Tech: Springfield Independent, 21 June 1984, p. 11, has three northern Virginia students on "
         "a four-member Virginia Tech team 'that won the capital region scholastic programming contest sponsored by the "
         f"Association for Computing Machinery' ({VC_SFI}; read in Fredrik's browser, {DAY}). The item does not "
         "date the contest; it is taken as the one of the school year it was printed in. Johns Hopkins and Virginia "
         "Tech were first and second at the 1984 Finals"],
     "notes": "champion: Virginia Tech"},
    {"id": "capital-1987", "season": 1988, "cms_ids": [], "parent": "wf-1988", "next": "capital-1989",
     "provenance": [
         f"ran: {SHEET88} lists the finalists by region: 'Capital | U. of Maryland; Johns Hopkins'. No date or host is "
         f"known ({DAY})"],
     "notes": "teams advancing: University of Maryland, Johns Hopkins University"},
    {"id": "capital-1989", "season": 1990, "name": "1989/1990 ACM Capital Region Scholastic Programming Contest",
     "date": "1989-11-04", "location": "Old Dominion University, Norfolk, Virginia", "cms_ids": [],
     "sites": [{"location": "us-norfolk-odu"}], "parent": "wf-1990", "next": "capital-1990",
     "problems": {"set": "capital-1989"},
     "provenance": [
         f"ran: {CR90} lists the regional contests of fall 1989: 'Capital Region. Site: Old Dominion University, Nov. "
         f"4', director Larry Wilson, 13 teams ({DAY})",
         f"date, place and name: {SET89}, headed '1989/1990 ACM Capital Region Scholastic Programming Contest' and "
         "footed 'Old Dominion University, November 4, 1989' on every page",
         f"teams advancing: Maryland and Virginia Tech, the Capital teams in {FIN90}"],
     "notes": "13 teams; regional contest director Larry Wilson; teams advancing: University of Maryland, Virginia Tech"},
]

MAUSA_1991_PROV = [
    f"date 1991-11-02 (was 1991-10, from the Roanoke Times' 'in October'): {SET91}, whose cover reads 'First Annual "
    "Allegheny/Capitol Regional Programming Contest, University of Maryland, November 2, 1991'; "
    f"{MAIL91} has the contest at the University of Maryland at College Park, LeFrak Hall, 12:40 to 17:40; and the "
    f"Captain's Log (Christopher Newport College), 21 Nov 1991, p. 6, reports it as held 'on Nov. 2' ({VC_CNC}; read "
    f"in Fredrik's browser, {DAY})",
    "results from the Captain's Log: 36 colleges and universities; Virginia Tech first, Drexel University second, the "
    "University of Maryland third; five hours, eight problems, at most six solved; Christopher Newport College eighth "
    "with four",
    f"the first contest of the combined region: {MINUTES}: 'Combine Capital and Allegheny Regions - two slots in "
    f"finals for combined region'. The contests before it are in the series allegheny and capital ({RULING})",
]

NENA_NEW = {
    "nena-rpi": {
        "id": "nena-rpi-1992", "season": 1993, "name": "1992 Northeast Central Preliminary", "date": "1992-10-17",
        "location": "SUNY Albany, Albany, NY", "sites": [{"location": "us-albany-suny"}], "parent": "nena-1992",
        "next": "nena-rpi-1998", "sources": [{"url": R92, "roles": ["report"], "as_of": "19961229235807"}],
        "provenance": [
            "ran: ACM's list of the 1992-93 regional contest directors, dates and sites as of 6 Oct 1992 — Northeast: "
            "'Preliminary Contests Will Be Held On 10/17/92', 'SUNY Albany, Albany NY [Central Preliminary]', the "
            f"championship on 11/7/92 at Western New England College ({R92}, Wayback 1996-12-29); written before the "
            f"contest, so the day and the place are the planned ones and not confirmed ({DAY})",
            f"filed in nena-rpi ({RULING}): by name and place it is the line of the 1998 Central Preliminary at RPI, "
            "eight miles away. Nothing is known of a Central preliminary in 1993-1997"]},
    "nena-central": {
        "id": "nena-central-1992", "season": 1993, "name": "1992 Northeast Eastern Preliminary", "date": "1992-10-17",
        "location": "Providence College, Providence, RI", "sites": [{"location": "us-providence-college"}],
        "parent": "nena-1992", "next": "nena-central-1998",
        "sources": [{"url": R92, "roles": ["report"], "as_of": "19961229235807"}],
        "provenance": [
            "ran: ACM's list of the 1992-93 regional contest directors, dates and sites as of 6 Oct 1992 — Northeast: "
            "'Preliminary Contests Will Be Held On 10/17/92', 'Providence College, Providence RI [Eastern "
            f"Preliminary]', the championship on 11/7/92 at Western New England College ({R92}, Wayback 1996-12-29); "
            f"written before the contest, so the day and the place are the planned ones and not confirmed ({DAY})",
            f"filed in nena-central ({RULING}): by name it is the line the regional calls 'Eastern' in 1998-2004 (WPI, "
            "then Western New England College). By place it could as well be the forerunner of Boston's preliminary "
            "(nena-east); the weaker of the two calls. Nothing is known of an Eastern preliminary in 1993-1997"]},
}

HK = {
    "series": {
        "id": "hong-kong-chapter", "name": "ACM Hong Kong Chapter Scholastic Programming Contest", "tier": "regional",
        "region": "Asia East", "naming": "season-start",
        "notes": "The ACM Hong Kong Chapter's own contest, held since 1991 for one team from each institution in Hong "
                 "Kong (later Macao too); the chapter calls it a local contest. It is in the catalogue for the two "
                 "editions whose winner was Hong Kong's team at the World Finals, 1993 and 1994: the Far East was one "
                 "region then, with one place for Taiwan and one for Hong Kong, and no Hong Kong team is known to have "
                 "sat the regional in Taiwan. From fall 1995 Hong Kong's teams went through the Asia regionals; the "
                 f"other editions are not catalogued ({RULING}, option A)."},
    "contests": [
        {"id": "hong-kong-chapter-1993", "season": 1994, "name": "ACM Hong Kong Scholastic Programming Contest 1993",
         "location": "Hong Kong", "cms_ids": [], "sites": [{"location": "hk-hong-kong"}], "parent": "wf-1994",
         "next": "hong-kong-chapter-1994",
         "sources": [{"url": HK_PAST, "roles": ["winners"], "scope": "champion"}],
         "provenance": [
             f"ran: the chapter's list of past contest winners has 1993, The Chinese University of Hong Kong ({HK_PAST}, "
             f"live, read {DAY})",
             "parent wf-1994, inferred: the Chinese University of Hong Kong was the one Hong Kong team at the 1994 "
             "Finals (32nd), and a member of its team lists, on his own public profile, the championship of the 'ACM "
             "Hong Kong Chapter Scholastic Programming Contest 1993' and then 'Hong Kong Representative' at the "
             "eighteenth Finals of 1994 (read 2026-12-11). No document of the organisers states the link",
             "date and host are not known; the chapter's later contests ran in June and July (the seventh on 27 June "
             "1998 at Hong Kong Baptist University)"],
         "notes": "champion: The Chinese University of Hong Kong"},
        {"id": "hong-kong-chapter-1994", "season": 1995, "name": "ACM Hong Kong Scholastic Programming Contest 1994",
         "location": "Hong Kong", "cms_ids": [], "sites": [{"location": "hk-hong-kong"}], "parent": "wf-1995",
         "sources": [{"url": HK_PAST, "roles": ["winners"], "scope": "champion"},
                     {"url": HK_SPC94, "roles": ["problemset"], "contains": ["statement"], "as_of": "19970522204821"},
                     {"url": HK_UST, "roles": ["report"]}],
         "problems": {"set": "hong-kong-chapter-1994"},
         "provenance": [
             "ran: the chapter's list of past contest winners has 1994, Hong Kong University of Science and Technology "
             f"({HK_PAST}, live, read {DAY}); the problem set, 'ACM Hong Kong Scholastic Programming Contest 1994', six "
             f"questions, four hours ({HK_SPC94}, Wayback 1997-05-22, from the chapter's 1997 contest pages)",
             "parent wf-1995, inferred: HKUST's own record of its teams has, for that team, 'ACM HK Chapter Local "
             f"Contest: Champion' and then 'ACM-ICPC World Finals', with no regional between ({HK_UST}); the next "
             "season it has 'ACM-ICPC Regional Contest: 3rd' before the 1996 Finals. No document of the organisers "
             "states the link",
             "date and host are not known; HKUST files the contest under the academic year 1993-94"],
         "notes": "champion: Hong Kong University of Science and Technology"},
    ],
}


def pid(sid: str, label: str, name: str) -> str:
    return "p-" + hashlib.sha1(f"{sid}|{label}|{name}".encode()).hexdigest()[:8]


def make_set(sid: str, contest: str, names: list[tuple[str, str] | tuple[str, str, str]], why: list[str], **extra) -> dict:
    rows, letters = [], {}
    for t in names:
        label, name = t[0], t[1]
        row = {"id": pid(sid, label, name), "name": name}
        if len(t) > 2:
            row["notes"] = t[2]
        rows.append(row)
        letters[label] = row["id"]
    doc = {"id": sid, "repo": extra.pop("repo", "icpc-problem-archive/statement-only"), "count": len(rows),
           "statement": "full", "data": "none", "solutions": "none", "package": "none"}
    doc.update(extra)
    if doc.get("complete") is False:
        del doc["count"]
    doc.update({"contests": [{"contest": contest, "letters": letters}], "problems": rows, "provenance": why})
    return doc


UNTITLED = "the document gives the problem no title"
SETS = [
    make_set("capital-1989", "capital-1989", [
        ("1", "The Towers of Shanghai"), ("2", "Congruences"), ("3", "2B or not 2B"),
        ("4", "Distinguish Uniquely and Quickly"), ("5", "Odd Precedences"), ("6", "Computer Virus")],
        [f"numbers and titles read from {SET89}: a scan of pages 2 to 14, six problems; the cover is not held ({TOOL})",
         "statement held as icpc-problem-archive/statement-only/capital-1989.pdf (Fredrik, 2026-12-12: the Bills "
         "Archive's problem sets may go into the problem archive)"]),
    make_set("capital-1990", "capital-1990", [
        ("1", "All-Star Team"), ("2", "Parallel Task Scheduling"), ("3", "Strings"), ("4", "Trolley Follies"),
        ("5", "Intervals"), ("6", "Cocktail Party")],
        [f"numbers and titles read from six problems in {MAIL91}, behind a sheet hand-labelled '1990 Capital "
         f"Regionals'; the problems themselves do not name the contest ({TOOL})",
         "statement held as icpc-problem-archive/statement-only/capital-1990.pdf (Fredrik, 2026-12-12)"]),
    make_set("allegheny-1990", "allegheny-1990", [
        ("1", "Problem 1", f"{UNTITLED}: scoring a series of bowling games"), ("2", "Set Intersection"),
        ("3", "Problem 3", f"{UNTITLED}: the area of convex polygons"),
        ("4", "Problem 4", f"{UNTITLED}: the shortest airline route through hub cities"),
        ("5", "Problem 5", f"{UNTITLED}: long division as taught in elementary school"),
        ("6", "Problem 6", f"{UNTITLED}: is the king in check")],
        [f"numbers and the one title read from six pages headed 'Allegheny Region 1990' in {MAIL91} ({TOOL})",
         "statement held as icpc-problem-archive/statement-only/allegheny-1990.pdf (Fredrik, 2026-12-12)"]),
    make_set("mausa-1991", "mausa-1991", [
        ("1", "Problem 1", f"{UNTITLED}: rotate lines of text 90 degrees"),
        ("2", "Problem 2", f"{UNTITLED}: platter swaps for the SJ-10 juke box"),
        ("3", "Problem 3", f"{UNTITLED}: large Fibonacci numbers"),
        ("4", "Problem 4", f"{UNTITLED}: days between two dates"),
        ("5", "Problem 5", f"{UNTITLED}: print bridge deals"),
        ("6", "Problem 6", f"{UNTITLED}: long square root"),
        ("7", "Problem 7", f"{UNTITLED}: an interpreter for expressions in mixed numbers"),
        ("8", "Problem 8", f"{UNTITLED}: payment and annual percentage rate of a loan")],
        [f"numbers read from {SET91}: the cover and eight problems, none with a title ({TOOL})",
         "statement held as icpc-problem-archive/statement-only/mausa-1991.pdf (Fredrik, 2026-12-12)"]),
    make_set("capital-1980", "capital-1980", [("1", "Clipping")],
             ["one problem of the set, 'Clipping', headed '1980 ACM CAPITOL REGION PROGRAMMING CONTEST', from a "
              f"collection of regional problems in HQ's papers ({BILLS}lidia-bin-scans/1505_Bin3_ContainerYY_0001, page "
              f"17); its number in the set and the other problems are not known ({TOOL})",
              "held as icpc-problem-archive/statement-only/capital-1980.pdf (Fredrik, 2026-12-12)"],
             complete=False, statement="partial", counts={"statement": 1}, letters="unknown"),
    make_set("hong-kong-chapter-1994", "hong-kong-chapter-1994", [
        ("1", "Frequency Table of Bigram Analysis"), ("2", "Triangulation"), ("3", "Resource Allocation"),
        ("4", "Cyclic Redundancy Code"), ("5", "Transportation of Chemicals"), ("6", "Stern-Brocot Number System")],
        [f"numbers and titles read from the organisers' PostScript problem set ({HK_SPC94}, Wayback 19970522204821), "
         f"held in icpc-problem-archive/hong-kong-chapter-1994 ({TOOL})"],
        repo="icpc-problem-archive/hong-kong-chapter-1994"),
]
for _s in SETS:
    if _s["id"] == "capital-1980":
        _s["contests"] = [{"contest": "capital-1980"}]


def add_prov(c: dict, line: str) -> bool:
    p = c.setdefault("provenance", [])
    if line in p:
        return False
    p.append(line)
    return True


def reorder(c: dict) -> dict:
    order = ["id", "status", "season", "name", "date", "location", "venue", "cms_ids", "sites", "parent", "next",
             "subset_of", "sources", "none", "problems", "provenance", "notes", "reason"]
    return {**{k: c[k] for k in order if k in c}, **{k: v for k, v in c.items() if k not in order}}


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    touched: set[str] = set()
    log: list[str] = []
    by_id = {c["id"]: c for doc in series.values() for c in doc["contests"]}

    # ---- 1. allegheny, capital, mausa ----
    mausa = series["mausa"]
    if "allegheny" not in series:
        series["allegheny"] = ALLEGHENY
        touched.add("allegheny")
        log.append("series allegheny: " + ", ".join(c["id"] for c in ALLEGHENY["contests"]))
    if "capital" not in series:
        old = next(c for c in mausa["contests"] if c["id"] == "mausa-1990")
        mausa["contests"] = [c for c in mausa["contests"] if c["id"] != "mausa-1990"]
        c90 = dict(old)
        c90.update({
            "id": "capital-1990", "location": "Virginia Tech, Blacksburg, Virginia",
            "sites": [{"location": "us-blacksburg-virginia-tech"}], "next": "mausa-1991",
            "problems": {"set": "capital-1990"},
            "notes": "regional contest director Sallie Henry, Virginia Tech; teams advancing: Virginia Tech, University "
                     "of Virginia"})
        c90["provenance"] = list(old.get("provenance") or []) + [
            f"was mausa-1990 until {DAY} ({RULING}: the Capital region held its own regional until fall 1990; the "
            "combined contest of 1991 is the first of mausa). The note it carried — 'the article does not name the "
            "region ... Date and host not found' — is replaced",
            f"the Capital region's contest: {DIR90} have it at Virginia Tech, director Sallie Henry; {ADV91} names "
            "Virginia Tech and Virginia, the two schools of the Roanoke Times article. The place is the planned one of "
            "a sheet written before the contest and not confirmed; the day is not known",
            f"problem set: six problems behind a sheet hand-labelled '1990 Capital Regionals' in {MAIL91}"]
        series["capital"] = {"series": CAPITAL_SERIES, "contests": CAPITAL_NEW + [reorder(c90)]}
        mausa["series"].setdefault("lineage", [])
        for sid in ("allegheny", "capital"):
            ev = {"type": "continues-from", "series": sid, "year": 1991}
            if ev not in mausa["series"]["lineage"]:
                mausa["series"]["lineage"].append(ev)
        touched |= {"capital", "mausa"}
        log.append("series capital: " + ", ".join(c["id"] for c in series["capital"]["contests"]) + " (capital-1990 was mausa-1990)")
    m91 = next(c for c in mausa["contests"] if c["id"] == "mausa-1991")
    if m91.get("date") != "1991-11-02":
        m91["date"] = "1991-11-02"
        m91["name"] = "First Annual Allegheny/Capitol Regional Programming Contest"
        m91["location"] = "University of Maryland, College Park"
        m91["sites"] = [{"location": "us-college-park-umd"}]
        add_source(m91, VC_CNC, "winners", scope="top 3")
        add_source(m91, VC_CNC, "report")
        m91["problems"] = {"set": "mausa-1991"}
        for line in MAUSA_1991_PROV:
            add_prov(m91, line)
        m91["notes"] = ("36 colleges and universities; eight problems in five hours; first to third: Virginia Tech, "
                        "Drexel University, University of Maryland; contest director Olafur Gudmundsson, head judge "
                        "Paul Wolfgang; teams advancing: Virginia Tech, Drexel University")
        idx = mausa["contests"].index(m91)
        mausa["contests"][idx] = reorder(m91)
        touched.add("mausa")
        log.append("mausa-1991: date 1991-11-02, College Park, name, results source, problem set")

    # mausa-1995..1997: the University of Delaware was a site
    for y, quote in ((1995, "which lists a University of Delaware contest site under the regional of 11 November 1995"),
                     (1996, "which links the U. Delaware site of the 1996 contest"),
                     (1997, "'Again this year U. Delaware was a site of the Mid-Atlantic contest'")):
        c = next(c for c in mausa["contests"] if c["id"] == f"mausa-{y}")
        if not any(s.get("location") == "us-newark-de-delaware" for s in c.get("sites") or []):
            c.setdefault("sites", []).append(
                {"location": "us-newark-de-delaware", "note": "one of the contest's sites; the others are not known here"})
            add_source(c, SAUNDERS, "report")
            add_prov(c, f"site University of Delaware: B. David Saunders's page of Delaware's contests, {quote} "
                        f"({SAUNDERS}, live, read {DAY}); the contest had several sites and the others are not entered")
            mausa["contests"][mausa["contests"].index(c)] = reorder(c)
            touched.add("mausa")
            log.append(f"mausa-{y}: site University of Delaware")

    # ---- 2. the 1992 Northeast preliminaries ----
    for sid, new in NENA_NEW.items():
        doc = series[sid]
        if new["id"] not in [c["id"] for c in doc["contests"]]:
            doc["contests"] = [new] + doc["contests"]
            touched.add(sid)
            log.append(f"{new['id']} added")
    rpi98 = by_id["nena-rpi-1998"]
    if add_prov(rpi98, "a Central preliminary is also on ACM's list for 1992, at SUNY Albany (nena-rpi-1992, "
                       f"{RULING}); 'ran in 1998 only' above is said of RPI"):
        touched.add("nena-rpi")
    n92 = by_id["nena-1992"]
    if add_prov(n92, f"its three preliminaries of 17 Oct 1992 are nena-central-1992 (Providence College), nena-rpi-1992 "
                     f"(SUNY Albany) and nena-west-1992 (SUNY Oswego) ({RULING})"):
        touched.add("nena")

    # ---- 3. Hong Kong ----
    if "hong-kong-chapter" not in series:
        series["hong-kong-chapter"] = HK
        touched.add("hong-kong-chapter")
        log.append("series hong-kong-chapter: hong-kong-chapter-1993, hong-kong-chapter-1994")
    for cid, team, fin in (("taiwan-1993", "the Chinese University of Hong Kong", "1994"),
                           ("taiwan-1994", "the Hong Kong University of Science and Technology", "1995")):
        y = cid[-4:]
        if add_prov(by_id[cid], f"Hong Kong's team at the {fin} Finals, {team}, came from the ACM Hong Kong Chapter's "
                                f"contest (hong-kong-chapter-{y}), not from this regional, as far as is known "
                                f"({RULING})"):
            touched.add("taiwan")
            log.append(f"{cid}: note on Hong Kong's finalist")

    # ---- 4. socal ----
    s89 = by_id["socal-1989"]
    for s in s89["sites"]:
        if s.get("name") == "The California State University" and s.get("type") != "administrative":
            s.pop("location", None)
            s["type"] = "administrative"
            s["note"] = "the regional contest director's employer and mailing address, not a venue"
            add_prov(s89, "site 'The California State University' (CMS record 9898) marked administrative: it is the "
                          f"director's address on {DIR90} — 'Marc Furon, Director, ACM Southern California Region, "
                          "Office of the Chancellor ... The California State University' — which the backfill took for "
                          f"the site; the contest was at the University of Nevada, Las Vegas ({RULING})")
            touched.add("socal")
            log.append("socal-1989: CMS site marked administrative")
    for cid in ("socal-1990", "socal-1991"):
        c = by_id[cid]
        if c.get("location") == "San Diego State (Pacific-southern slot)":
            del c["location"]
            add_prov(c, "location 'San Diego State (Pacific-southern slot)' removed: it had no source, and the same "
                        f"string on socal-1989 was wrong (UNLV). HQ's 1990 directors sheet leaves the region's date and "
                        f"site blank ({RULING})")
            touched.add("socal")
            log.append(f"{cid}: unsourced location removed")

    # ---- awc-2023 ----
    a23 = by_id["awc-2023"]
    if not any(s.get("location") == "pk-topi-gik" for s in a23.get("sites") or []):
        a23["location"] = "GIK Institute, Topi, Pakistan; GLA University, Mathura, India; BUBT, Dhaka, Bangladesh"
        a23["sites"] = [{"type": "administrative"}, {"location": "pk-topi-gik"}, {"location": "in-mathura-gla"},
                        {"location": "bd-dhaka-bubt"}]
        add_source(a23, GIKI23, "report")
        add_prov(a23, "sites (was the CMS's one site, 'The 2023 ICPC Asia -West Continent Final Contest', placed in "
                      "Kolkata, and the location text 'Kolkata, India and Tehran, Iran'): GIK Institute's event report "
                      "has the contest 'held simultaneously across three' locations on 29-30 March 2024 — GIK "
                      "Institute, Topi (the Topi site's teams; Tehran's and Kabul's were to sit there and could not "
                      "come), GLA University, Mathura (the Indian sites' teams) and BUBT, Dhaka (the Dhaka site's "
                      f"teams); 72 teams ({GIKI23}, read {DAY})")
        touched.add("awc")
        log.append("awc-2023: three sites from GIK Institute's event report")

    # ---- locations ----
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    ldoc = yaml.safe_load(text)
    L = ldoc["locations"]
    have = {n["id"] for n in L}
    new_nodes = []
    for nid, name, typ, parent, gid, aliases, code in NEW_NODES:
        if nid in have:
            continue
        node = {"id": nid, "name": name, "type": typ, "parent": parent}
        if code:
            node["code"] = code
        if gid:
            node["geonameid"] = gid
        if aliases:
            node["aliases"] = aliases
        par = {n["id"]: n.get("parent") for n in L}

        def under(x, top):
            while x:
                if x == top:
                    return True
                x = par.get(x)
            return False
        pi = next(i for i, n in enumerate(L) if n["id"] == parent)
        end = pi + 1
        while end < len(L) and under(L[end]["id"], parent):
            end += 1
        at = next((i for i in range(pi + 1, end) if L[i].get("parent") == parent and L[i]["id"] > nid), end)
        L.insert(at, node)
        have.add(nid)
        new_nodes.append(nid)

    # ---- problem sets ----
    new_sets = [s for s in SETS if not (ROOT / "problemsets" / f"{s['id']}.yaml").exists()]

    # ---- the source description of the renamed contest ----
    sd_old = ROOT / "data" / "source-descriptions" / "mausa" / "mausa-1990.yaml"
    sd_new = ROOT / "data" / "source-descriptions" / "capital" / "capital-1990.yaml"

    print(len(log), "changes;", len(touched), "series;", len(new_nodes), "new nodes;", len(new_sets), "new sets;",
          "source description to move" if sd_old.exists() else "")
    for x in log:
        print(" ", x)
    if not write:
        return 0
    if new_nodes:
        p.write_text(hdr + yaml.dump(ldoc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    for s in new_sets:
        (ROOT / "problemsets" / f"{s['id']}.yaml").write_text(dump_set(s))
    if sd_old.exists():
        sd_new.parent.mkdir(exist_ok=True)
        sd_new.write_text(sd_old.read_text().replace("contest: mausa-1990\n", "contest: capital-1990\n", 1))
        sd_old.unlink()
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
