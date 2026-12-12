#!/usr/bin/env python3
"""Hong Kong chapter contests, second pass on the open issues (Fredrik, 2026-12-12: "Continue on the still open
issues").

Read on 2026-12-12:
- the chapter's contest pages of 2001 to 2008 on its earlier hosts (the Polytechnic University's www.comp /
  www4.comp ~acm-hk, City University's ~acm-hk), in the Wayback Machine: each year's page gives that year's plan and
  says where and when the contest of the year before was held, and the pages of 2002, 2004, 2006 and 2007 have
  results;
- IT Contest 2001's winners page, the University of Hong Kong's press releases of 2003 and 2004 and its news of 2006,
  HKUST's news of 2009, the chapter's 2012 pages and its invitation letter of 2013;
- the chapter's live pages of 2022 to 2026 (acmhk.comp.polyu.edu.hk) with the 2022 problem set, analysis, final
  standings and problem package, and the 2023 analysis;
- the Hong Kong regional's own site of 2000 (www.cintec.cuhk.edu.hk/icpc2000).

What changes:
- hong-kong-chapter-2000 goes: the chapter's lists of winners up to 2007 label that row "2000 Regional", and its pages
  say that in 2000 the regional was the contest. It was entered from the later list, which drops the label.
- hong-kong-2000 is dated 2000-10-28 (the organisers' call, press release, standings and the set's cover).
- days, hosts, names and first three for 2001-2009, 2011-2013, 2022; the 2002 and 2022 problem sets, the 2023
  problem names; new editions 2024, 2025 and 2026.

Idempotent. Usage: python3 tools/apply_followups_2026_12_12g.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import make_set, reorder  # noqa: E402
from catalogue import add_source, dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_followups_2026_12_12g.py"
MARK = f"({TOOL})"
DAY = "2026-12-12"
WB = f"read in the Wayback Machine, {DAY}"
LIVE = f"live, read {DAY}"
P4 = "http://www4.comp.polyu.edu.hk/~acm-hk/activity/pc"
PC = "http://www.comp.polyu.edu.hk/~acm-hk/activity/pc"
CITYU = "http://www.cs.cityu.edu.hk/~acm-hk"
NEW = "https://acmhk.comp.polyu.edu.hk/contest"
CUHK23 = "http://acmhk.cse.cuhk.edu.hk/contest/2023"
UST12 = "http://acmhk.cse.ust.hk/programming_contest.php"
WINNERS07 = f"{P4}/winner.html"
ICPC2000 = "http://www.cintec.cuhk.edu.hk/icpc2000"
NEXT_YEAR = "the chapter's page of the following year says the contest"

SETS = [
    make_set("hong-kong-chapter-2002", "hong-kong-chapter-2002", [
        ("1", "Event Scheduling Problem"), ("2", "Road Project"), ("3", "Lazy Picker"), ("4", "Crazy Round-Trip Bus"),
        ("5", "String Transformation"), ("6", "A Faulty Channel")],
        [f"numbers and titles read from the organisers' PostScript problem set ({P4}/cpc2003/02.ps, Wayback "
         "20030902112613), held in icpc-problem-archive/hong-kong-chapter-2002: its cover has the Hong Kong Scholastic "
         f"Programming Competition 2002, the Chinese University of Hong Kong, 8 June 2002, six questions {MARK}"],
        repo="icpc-problem-archive/hong-kong-chapter-2002"),
    make_set("hong-kong-chapter-2022", "hong-kong-chapter-2022", [
        ("A", "Ramen"), ("B", "Rectangle Placement"), ("C", "Infectious Disease"), ("D", "Maximum Range"),
        ("E", "Rotate Sum 2"), ("F", "Smaller LCA"), ("G", "Positive String")],
        [f"letters and titles read from the problem set on the contest's page ({NEW}/2022/ACMHK2022Problems.pdf, "
         f"{LIVE}); statement, analysis and the organisers' package (test data, checkers, the judges' solutions) are "
         f"held in icpc-problem-archive/hong-kong-chapter-2022 {MARK}"],
        repo="icpc-problem-archive/hong-kong-chapter-2022", data="full", solutions="full"),
    make_set("hong-kong-chapter-2023", "hong-kong-chapter-2023", [
        ("A", "Putata Strikes Back"), ("B", "Xor is Add"), ("C", "Permutation Compression II"),
        ("D", "Simple Calculation"), ("E", "Surreal Number"), ("F", "Yet Another Modify and Query Problem"),
        ("G", "Tag Game")],
        [f"letters and titles read from the contest analysis ({CUHK23}/ACM_HK_Programming_Contest_2023_Analysis.pdf, "
         "Wayback 20240707061519), held in icpc-problem-archive/hong-kong-chapter-2023; it covers A to G, and no "
         f"statement is held, so the set is not marked complete {MARK}"],
        repo="icpc-problem-archive/hong-kong-chapter-2023", statement="none", complete=False),
]


def place(c, name, date, location, node):
    c.update(name=name, date=date, location=location, sites=[{"location": node}])
    c["provenance"] = [p for p in c["provenance"] if p != "date and host are not known"]
    c["provenance"] = [p.replace("; date and host are not known", "") for p in c["provenance"]]


def e2001(c):
    place(c, "Collegiate Programming Contest 2001", "2001-06-02", "The Hong Kong Polytechnic University",
          "hk-hong-kong-polyu")
    add_source(c, f"{PC}/cpc2001/index.html", "web", as_of="20010825190316")
    add_source(c, "http://itcontest2001.polyu.edu.hk/CPCwinner.htm", "winners", as_of="20020120120814", scope="top 3")
    add_source(c, f"{PC}/spc2002/index.html", "report", as_of="20020628233850")
    c["notes"] = ("champion: The Chinese University of Hong Kong; second and third: The University of Hong Kong (two "
                  "teams)")
    return ("date, place and size: the contest was part of IT Contest 2001 at the Polytechnic University; "
            f"{NEXT_YEAR} was held on 2 June 2001 there, with 18 teams ({PC}/spc2002/index.html, {WB}); the first "
            "three are on IT Contest 2001's winners page. The chapter's pages link the 2001 problem set as "
            f"problem01.ps ({PC}/problems/problem01.ps and three later addresses): no archived copy was found at any "
            "of them")


def e2002(c):
    place(c, "Hong Kong Scholastic Programming Competition 2002", "2002-06-08", "The Chinese University of Hong Kong",
          "hk-hong-kong-cuhk")
    add_source(c, f"{PC}/spc2002/index.html", "web", as_of="20020628233850")
    add_source(c, f"{P4}/spc2002/result02.html", "report", as_of="20030126171303")
    add_source(c, f"{P4}/spc2002/result02.html", "winners", scope="top 3")
    add_source(c, f"{P4}/cpc2003/02.ps", "problemset", as_of="20030902112613", contains=["statement"],
               held_in="icpc-problem-archive/hong-kong-chapter-2002")
    c["problems"] = {"set": "hong-kong-chapter-2002"}
    c["notes"] = ("champion: The Chinese University of Hong Kong (Information Engineering); second and third: The "
                  "University of Hong Kong (Computer Science and Information Systems, teams 1 and 2)")
    return ("name, date and place from the cover of the problem set; the chapter's results page says the contest was "
            f"completed on 2002-06-08 at the Chinese University with twenty teams, and gives the first three "
            f"({P4}/spc2002/result02.html, {WB})")


def e2003(c):
    add_source(c, f"{P4}/cpc2003/index.html", "web", as_of="20030901172958")
    add_source(c, f"{P4}/cpc2003/index.html", "winners", scope="top 3")
    add_source(c, "http://www.cs.hku.hk/~clyip/ACM/2003/media/PressRelease-CPCCCC-20030624-Bilingual.html", "report",
               as_of="20050312214206")
    c["notes"] = ("champion: The Chinese University of Hong Kong (Information Engineering); second: The University of "
                  "Hong Kong (Computer Science and Information Systems); third: The Chinese University of Hong Kong "
                  "(Computer Science and Engineering)")
    return ("the chapter's page of the contest and the press release of 24 June 2003 give the first three and 20 "
            f"teams, in Loke Yew Hall of the University of Hong Kong ({P4}/cpc2003/index.html, {WB})")


def e2004(c):
    place(c, "Collegiate Programming Contest 2004", "2004-06-12", "Hong Kong Baptist University", "hk-hong-kong-hkbu")
    add_source(c, f"{P4}/cpc2004/index.html", "web", as_of="20040514180947")
    add_source(c, f"{P4}/cpc2004/teamscore.html", "standings", as_of="20050420001115")
    press = "http://www.csis.hku.hk/~clyip/ACM/2004/PressRelease-CPCCCC-20040612-Bilingual.html"
    add_source(c, press, "report", as_of="20040815183842")
    add_source(c, press, "winners", scope="top 3")
    c["notes"] = ("champion: Hong Kong University of Science and Technology; second and third: The University of Hong "
                  "Kong (Computer Science and Information Systems, two teams)")
    return ("date, place and results: the press release of Saturday 2004-06-12 says the contest was completed that "
            f"day at the Baptist University with 20 teams and six questions ({press}, {WB}); the chapter's page has "
            "the 20 teams' scores")


def e2005(c):
    place(c, "Collegiate Programming Contest 2005", "2005-07-14", "The University of Hong Kong", "hk-hong-kong-hku")
    add_source(c, f"{P4}/cpc2005/index.html", "web", as_of="20061010180134")
    add_source(c, f"{P4}/cpc2006/index.html", "report", as_of="20060823045700")
    return (f"date and place: the contest's page plans it for Thursday 14 July 2005 in Loke Yew Hall, and {NEXT_YEAR} "
            f"was held on that day at the University of Hong Kong ({P4}/cpc2006/index.html, {WB})")


def e2006(c):
    place(c, "Collegiate Programming Contest 2006", "2006-07-29", "The Hong Kong Polytechnic University",
          "hk-hong-kong-polyu")
    add_source(c, f"{P4}/cpc2006/index.html", "web", as_of="20060823045700")
    add_source(c, f"{P4}/cpc2006/contest_results.htm", "report", as_of="20061010094444")
    add_source(c, f"{P4}/cpc2006/contest_results.htm", "winners", scope="top 3")
    add_source(c, "http://www.cs.hku.hk/news/2006/0729_acm.jsp", "report", as_of="20061019143200")
    c["notes"] = ("champion: The University of Hong Kong (Computer Science), 4 of 6 problems; second and third: Hong "
                  "Kong University of Science and Technology (two teams)")
    return ("date, place and results: the chapter's results page says the contest was completed on Saturday "
            f"2006-07-29 at the Polytechnic University and gives the first three ({P4}/cpc2006/contest_results.htm, "
            f"{WB})")


def e2007(c):
    place(c, "Collegiate Programming Contest 2007", "2007-07-07", "The Chinese University of Hong Kong",
          "hk-hong-kong-cuhk")
    add_source(c, f"{P4}/cpc2007/index.html", "web", as_of="20070618131027")
    add_source(c, f"{P4}/cpc2007/contest_results.htm", "report", as_of="20070821002840")
    add_source(c, f"{P4}/cpc2007/contest_results.htm", "winners", scope="top 3")
    c["notes"] = ("champion: City University of Hong Kong (Computer Science), 3 of 6 problems; second and third: The "
                  "University of Hong Kong (two teams)")
    return ("date, place and results: the chapter's results page says the contest was completed on Saturday 7 July "
            f"2007, sponsored by the Chinese University's department, and gives the first three "
            f"({P4}/cpc2007/contest_results.htm, {WB})")


def e2008(c):
    place(c, "Collegiate Programming Contest 2008", "2008-07-05", "City University of Hong Kong", "hk-hong-kong-cityu")
    add_source(c, f"{CITYU}/prog_08.htm", "web", as_of="20100216140626")
    return ("date and place: the chapter's page announces the contest for Saturday 5 July 2008 at the City University "
            f"of Hong Kong ({CITYU}/prog_08.htm, {WB}); written before the contest, so the day and the place are the "
            "planned ones and the contest day is not confirmed")


def e2009(c):
    c.update(name="ACM Collegiate Programming Contest (Hong Kong) 2009", date="2009-06-20")
    c["provenance"] = [p.replace("; the day is not entered", "") for p in c["provenance"]]
    c["notes"] = ("champion: The Chinese University of Hong Kong; second: Hong Kong University of Science and "
                  "Technology")
    return ("date: HKUST's news page says the contest was held 'last Saturday (June 20)' on its campus, with 17 "
            f"regular and 10 observing teams (https://cse.hkust.edu.hk/News/ACM_ICPC_HK2009/, read {DAY})")


def e2011(c):
    c.update(date="2011-07-16", location="Caritas Institute of Higher Education and Caritas Bianchi College of "
             "Careers, Hong Kong")
    c["provenance"] = [p for p in c["provenance"] if p != "date and host are not known"]
    add_source(c, UST12, "report", as_of="20120519015417")
    return (f"date and place: {NEXT_YEAR} was held on 16 July 2011 at the Caritas Institute of Higher Education and "
            f"Caritas Bianchi College of Careers ({UST12}, snapshot of May 2012, {WB}); the place has no node of its "
            "own in locations.yaml")


def e2012(c):
    place(c, "ACM-HK Programming Contest 2012", "2012-06-16", "The Chinese University of Hong Kong",
          "hk-hong-kong-cuhk")
    add_source(c, UST12, "web", as_of="20120519015417")
    return ("date and place: the chapter's page says the contest is 'confirmed to be held' on Saturday 16 June 2012 "
            f"at the Chinese University of Hong Kong ({UST12}, snapshot of May 2012, {WB}); written before the "
            "contest, so the contest day is not confirmed")


def e2013(c):
    place(c, "ACM-HK Collegiate Programming Contest 2013", "2013-06-22", "The University of Hong Kong",
          "hk-hong-kong-hku")
    form = "http://acmhk.cse.ust.hk/forms/ACM-HK-programming-contest-2013.doc"
    add_source(c, form, "report", as_of="20130702170950")
    return ("date and place: the chapter's invitation letter of 26 March 2013 has the contest on Saturday 22 June "
            f"2013 at the University of Hong Kong ({form}, {WB}); written before the contest, so the contest day is "
            "not confirmed")


def e2017(c):
    add_source(c, "http://acmhk.cs.cityu.edu.hk/contest/2017/scoreboard", "scoreboard", as_of="20180212151600")
    return ("the chapter's scoreboard page of the contest, with the observer teams marked "
            f"(http://acmhk.cs.cityu.edu.hk/contest/2017/scoreboard, {WB})")


def e2018(c):
    add_source(c, "http://acmhk.cs.cityu.edu.hk/contest/2018", "web", as_of="20180522233639")
    return f"the chapter's page of the contest (http://acmhk.cs.cityu.edu.hk/contest/2018, snapshot of May 2018, {WB})"


def e2019(c):
    add_source(c, "http://acmhk.cs.cityu.edu.hk/rundown_2019.pdf", "report", as_of="20190711073004")
    return ("the contest's rundown, 'The 29th Annual ACM-Hong Kong Programming Contest @ HKUST', Saturday June 22, "
            f"2019 (http://acmhk.cs.cityu.edu.hk/rundown_2019.pdf, {WB}); also written before the contest")


def e2022(c):
    place(c, "ACM-HK Programming Contest 2022", "2022-06-26", "The Chinese University of Hong Kong",
          "hk-hong-kong-cuhk")
    add_source(c, f"{NEW}/2022/", "web")
    add_source(c, f"{NEW}/2022/Scoreboard-ACMHK2022.pdf", "scoreboard")
    add_source(c, f"{NEW}/2022/awards.html", "winners", scope="top 3")
    add_source(c, f"{NEW}/2022/ACMHK2022Problems.pdf", "problemset", contains=["statement"],
               held_in="icpc-problem-archive/hong-kong-chapter-2022")
    add_source(c, f"{NEW}/2022/acmhk-contest-2022.tar.bz2", "problemset", contains=["data", "solutions"],
               held_in="icpc-problem-archive/hong-kong-chapter-2022")
    add_source(c, f"{NEW}/2022/ACM_HK_Programming_Contest_2022_Analysis.pdf", "editorial")
    c["problems"] = {"set": "hong-kong-chapter-2022"}
    c["notes"] = ("champion: Hong Kong University of Science and Technology; second: The University of Hong Kong; "
                  "third: The Chinese University of Hong Kong. Observer teams of the Hong Kong Olympiad in "
                  "Informatics placed first and third on the scoreboard and are ranked apart")
    return ("date and place: the contest's page has 26 June 2022 (Sunday), Ho Sin-Hang Engineering Building, The "
            f"Chinese University of Hong Kong, and the problem set and the analysis carry the same day ({NEW}/2022/, "
            f"{LIVE}); the page says the problems, data and solutions were made by a team at Zhejiang University")


def e2023(c):
    add_source(c, f"{CUHK23}/ACM_HK_Programming_Contest_2023_Analysis.pdf", "editorial", as_of="20240707061519")
    c["problems"] = {"set": "hong-kong-chapter-2023"}
    c["provenance"] = [p.replace("; the page also links a picture of the final standings, the awards and a problem "
                                 "analysis, not yet sources", "") for p in c["provenance"]]
    return ("the contest analysis is dated 10 June 2023, which settles the year of the day on the page; it is now a "
            "source and gives the problems' names. The picture of the final standings, the awards page and the team "
            "list the page links have no archived copy, and their host no longer answers, so they are not sources")


EDITS = {2001: e2001, 2002: e2002, 2003: e2003, 2004: e2004, 2005: e2005, 2006: e2006, 2007: e2007, 2008: e2008,
         2009: e2009, 2011: e2011, 2012: e2012, 2013: e2013, 2017: e2017, 2018: e2018, 2019: e2019, 2022: e2022,
         2023: e2023}

RULE = ("parent {p} by the rule for Asia's national contests: Hong Kong hosts a regional that season "
        "(DEFINITIONS.md); nothing read says the chapter's contest chose the regional's teams")
ENTERED = f"entered {DAY} (Fredrik: 'Agreed, mainline it', for every edition) {MARK}"


def new_editions():
    c24 = {"id": "hong-kong-chapter-2024", "season": 2025, "name": "ACM-HK Programming Contest 2024",
           "date": "2024-06-08", "location": "The Hong Kong Polytechnic University", "cms_ids": [],
           "sites": [{"location": "hk-hong-kong-polyu"}], "parent": "hong-kong-2024",
           "next": "hong-kong-chapter-2025", "sources": [],
           "provenance": [
               "ran, date and place: the contest's page has 8 June 2024 (Saturday), Block PQ, The Hong Kong "
               f"Polytechnic University, with final standings, awards and the registered teams ({NEW}/2024/, {LIVE}); "
               "the University of Hong Kong's news gives the same day and place",
               RULE.format(p="hong-kong-2024"), ENTERED,
               "seven problems, A to G, on the scoreboard; no problem set or names are published"],
           "notes": "champion: The Chinese University of Hong Kong; second: City University of Hong Kong; third: The "
                    "University of Hong Kong"}
    add_source(c24, f"{NEW}/2024/", "web")
    add_source(c24, f"{NEW}/2024/scoreboard.html", "scoreboard")
    add_source(c24, f"{NEW}/2024/awards.html", "winners", scope="top 3")
    add_source(c24, f"{NEW}/2024/teamlist.html", "teams")
    um = "https://e-bulletin.um.edu.mo/?p=388222"
    cu25 = ("https://www.cse.cuhk.edu.hk/news/achievements/"
            "cuhk-teams-claim-two-of-the-top-three-spots-in-acm-hk-programming-contest-2025/")
    c25 = {"id": "hong-kong-chapter-2025", "season": 2026, "name": "ACM-HK Programming Contest 2025",
           "date": "2025-06-07", "location": "The Hong Kong Polytechnic University", "cms_ids": [],
           "sites": [{"location": "hk-hong-kong-polyu"}], "parent": "hong-kong-2025",
           "next": "hong-kong-chapter-2026", "sources": [],
           "provenance": [
               "ran, date and place: the University of Macau's bulletin says the contest was held on Saturday 7 June "
               f"2025 at The Hong Kong Polytechnic University ({um}, read {DAY}), as the contest's page planned "
               f"({NEW}/2025/); the Chinese University's news of 17 June 2025 has its teams second and third among "
               "about 20 teams",
               RULE.format(p="hong-kong-2025"), ENTERED,
               "the scoreboard, awards and team pages under the 2025 address are byte-for-byte the 2024 contest's "
               "files, put there before the contest, and are not sources; the champion was not found"],
           "notes": "second and third: The Chinese University of Hong Kong (two teams); the champion is not known"}
    add_source(c25, f"{NEW}/2025/", "web")
    add_source(c25, um, "report")
    add_source(c25, cu25, "report")
    cu26 = ("https://www.cse.cuhk.edu.hk/news/achievements/"
            "cuhk-programming-team-wins-acm-hk-programming-contest-2026/")
    c26 = {"id": "hong-kong-chapter-2026", "season": 2027, "name": "ACM-HK Programming Contest 2026",
           "date": "2026-06-14", "location": "The University of Hong Kong", "cms_ids": [],
           "sites": [{"location": "hk-hong-kong-hku"}], "parent": "hong-kong-2026", "sources": [],
           "provenance": [
               "ran, date and place: the contest's page has June 14, 2026 (Sunday), Run Run Shaw Building, The "
               f"University of Hong Kong ({NEW}/2026/, {LIVE}), and the Chinese University's news of 16 June 2026 "
               "says its team won the contest held on June 14, 2026; the Hang Seng University's news has June 13 "
               "(https://cs.hsu.edu.hk/?p=5514), which the two others outweigh",
               RULE.format(p="hong-kong-2026"), ENTERED,
               "the contest's page publishes no results"],
           "notes": "champion: The Chinese University of Hong Kong"}
    add_source(c26, f"{NEW}/2026/", "web")
    add_source(c26, cu26, "report")
    add_source(c26, cu26, "winners", scope="champion")
    return [c24, c25, c26]


NOTE_OLD = "The list has no contest for 2020 or 2021."
NOTE_NEW = ("The list has no contest for 2020 or 2021. There was none in 2000 either: that year the chapter ran the "
            "Hong Kong regional (hong-kong-2000) in its place, and its lists of winners up to 2007 carry the row as "
            "'2000 Regional' (the best Hong Kong team); the later list drops the word. The contest was the Scholastic "
            "Programming Contest to 1999 and in 2002, the Collegiate Programming Contest in 2001 and from 2003, and "
            "is the ACM-HK Programming Contest from 2012.")


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    hk = series["hong-kong-chapter"]
    log = []
    ids = [c["id"] for c in hk["contests"]]
    if "hong-kong-chapter-2000" in ids:
        hk["contests"] = [c for c in hk["contests"] if c["id"] != "hong-kong-chapter-2000"]
        for c in hk["contests"]:
            if c.get("next") == "hong-kong-chapter-2000":
                c["next"] = "hong-kong-chapter-2001"
        log.append("-hong-kong-chapter-2000")
    if NOTE_NEW not in hk["series"]["notes"]:
        assert NOTE_OLD in hk["series"]["notes"]
        hk["series"]["notes"] = hk["series"]["notes"].replace(NOTE_OLD, NOTE_NEW)
        log.append("series notes")
    for i, c in enumerate(hk["contests"]):
        y = int(c["id"][-4:])
        if y in EDITS and not any(MARK in p for p in c.get("provenance") or []):
            line = EDITS[y](c)
            c["provenance"].append(f"{line} {MARK}")
            hk["contests"][i] = reorder(c)
            log.append(c["id"])
    ids = {c["id"] for c in hk["contests"]}
    for n in new_editions():
        if n["id"] not in ids:
            hk["contests"].append(reorder(n))
            log.append("+" + n["id"])
    for c in hk["contests"]:
        if c["id"] == "hong-kong-chapter-2023" and c.get("next") != "hong-kong-chapter-2024":
            c["next"] = "hong-kong-chapter-2024"
            hk["contests"][hk["contests"].index(c)] = reorder(c)

    reg = series["hong-kong"]
    r = next(c for c in reg["contests"] if c["id"] == "hong-kong-2000")
    reg_changed = False
    if not any(MARK in p for p in r.get("provenance") or []):
        r["date"] = "2000-10-28"
        r["location"] = "Hong Kong Convention and Exhibition Centre, Hong Kong"
        for s in r["sites"]:
            s.pop("date", None)
        add_source(r, f"{ICPC2000}/scores.html", "standings", as_of="20010512075632")
        add_source(r, f"{ICPC2000}/press-eng.html", "report", as_of="20011225053148")
        r.setdefault("provenance", []).append(
            "date 2000-10-28, was 2000-10-29: the organisers' call has 'October 28, 2000 Date of Contest' and "
            f"'October 29, 2000 Excursion tour' ({ICPC2000}/cfp.html), their press release of 28 October says the "
            "contest was held that day at the Hong Kong Convention and Exhibition Centre, their standings page was "
            "last updated on Saturday 28 October 2000 at 18:18, and the problem set's cover has the same day; the "
            "ACM Hong Kong Chapter held no contest of its own in 2000 and lists this one among its winners as '2000 "
            f"Regional, University of Hong Kong', the best Hong Kong team, third ({WINNERS07}) ({WB}) {MARK}")
        reg["contests"][reg["contests"].index(r)] = reorder(r)
        reg_changed = True
        log.append("hong-kong-2000")
    new_sets = [s for s in SETS if not (ROOT / "problemsets" / f"{s['id']}.yaml").exists()]
    print(len(log), "changes:", ", ".join(log), "| sets:", ", ".join(s["id"] for s in new_sets))
    if not write:
        return 0
    for s in new_sets:
        (ROOT / "problemsets" / f"{s['id']}.yaml").write_text(dump_set(s))
    if log:
        dump_series("hong-kong-chapter", hk, TOOL)
    if reg_changed:
        dump_series("hong-kong", reg, TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
