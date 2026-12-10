#!/usr/bin/env python3
"""Apply the ICPC history project's corrections and additions for the catalogue (FOR-THE-CATALOGUE.md, prepared
2026-12-10 from their conflicts pass over our 2026-12-09/10 scan). Fredrik, 2026-12-10: "Sanity check and apply
these changes."

Every value below was read against the history archive's own copy of the document the item cites (the ACM rosters
of 1992-93, 1993-94 and 1994-95; Poucher's report on the 1990 contest; the CACM programme of Feb 1985; Felix 728;
the Daily Nebraskan of 22 Feb 1983; the GIKI report; the sppcontests.org 2024 page; Verhoeff's 1989 call; the
1996-97 ACM regionals page) and against the catalogue's current value. Rosters drawn up before the contests give
the planned day and site: a date taken from one says the contest day is not confirmed. Documents with an address
become sources (role `report`: an announcement made before a contest counts, ruling 2026-12-05); a document with no
address (the Bills Archive report, the interviews) is named in the provenance only. Regional contest directors and
team counts have no field of their own and go into `notes`.

Not applied here (see reports/history-corrections-2026-12-10.md): full Finals standings (no field), season sizes
(no field), separate Allegheny and Capital regionals of fall 1989 (a series question), the 1992 Northeast
preliminaries as contests, the structure of the Far East region 1993-95, awc-2022/2023, the problem repo's
status.yaml for wf-1982 (another repo).

Usage: python3 tools/apply_history_corrections_2026_12_10.py [--write]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, add_source, dump_series, load_locations, load_series  # noqa: E402

TOOL = "apply_history_corrections_2026_12_10.py"
HP = "ICPC history project, corrections of 2026-12-10"

R92 = {"url": "http://www.acm.org/contest/archive/regional_info/_1992/regional_directors.txt", "as_of": "19961229235807"}
R93 = {"url": "http://www.acm.org/contest/archive/regional_info/_1993/dirs_dates_sites.txt", "as_of": "19961229235815"}
R94 = {"url": "http://www.acm.org/contest/archive/regional_info/regional_directors.txt", "as_of": "19961229201353"}
RG96 = {"url": "http://www.acm.org/contest/current/regionals/index.html", "as_of": "19961221001455"}
CACM = {"url": "https://archive.org/details/sim_association-for-computing-machinery-communications_1985-02_28_2"}
FELIX728 = {"url": "https://issues.felixonline.co.uk/felix_728.pdf", "as_of": "20250110100129"}
NEB83 = {"url": "https://nebnewspapers.unl.edu/lccn/sn96080312/1983-02-22/ed-1/seq-1/"}
BRUIN83 = {"url": "https://archive.org/details/ucladailybruin91losa"}
HQ95 = {"url": "http://icpc.baylor.edu/past/icpc95/Report.html", "as_of": "20020327071453"}
GIKI = {"url": "https://giki.edu.pk/2022/12/26/event-report-the-icpc-asia-west-continent-finals-2021/", "as_of": "20230605023207"}
SPP24 = {"url": "https://sppcontests.org/archive/2024-icpc-results/"}
VANB = {"url": "http://seusa.vanb.org/"}

RN = {id(R92): "ACM's list of the 1992-93 regional contest directors, dates and sites as of 6 Oct 1992",
      id(R93): "ACM's list of the 1993-94 regional contest directors, dates and sites",
      id(R94): "ACM's list of the 1994-95 regional contest directors, dates and sites as of 27 Oct 1994"}


def cite(r):
    return f"{RN[id(r)]} ({r['url']}, Wayback {r['as_of'][:4]}-{r['as_of'][4:6]}-{r['as_of'][6:8]})"


def planned_date(r, d):
    return f"date {d}: the planned day in {cite(r)}; the contest day is not confirmed ({HP})"


def planned_site(r, what):
    return f"location {what}: the planned site in {cite(r)}; the list gives what was planned, so the place is not confirmed ({HP})"


CR90 = ("Bill Poucher's report on the 1990 contest (dated 30 Aug 1990; the Bills Archive, held by the ICPC history "
        "project as sources/bills-archive/wf1991/91 Finals/ContestReport.txt; no address)")

NEW_NODES = [  # (id, name, type, parent, geonameid, aliases)
    ("us-northridge", "Northridge", "city", "us-ca", 5377985, None),
    ("us-northridge-csun", "California State University, Northridge", "institution", "us-northridge", None,
     ["CSUN", "Cal State Northridge"]),
    ("us-sacramento", "Sacramento", "city", "us-ca", 5389489, None),
    ("us-sacramento-csus", "California State University, Sacramento", "institution", "us-sacramento", None,
     ["CSU Sacramento", "Cal State Sacramento", "CSUS"]),
    ("us-ogden", "Ogden", "city", "us-ut", 5779206, None),
    ("us-ogden-weber-state", "Weber State University", "institution", "us-ogden", None, ["Weber State"]),
    ("us-portsmouth", "Portsmouth", "city", "us-oh", 4521816, None),
    ("us-portsmouth-shawnee-state", "Shawnee State University", "institution", "us-portsmouth", None, None),
    ("us-gettysburg", "Gettysburg", "city", "us-pa", None, None),
    ("us-gettysburg-college", "Gettysburg College", "institution", "us-gettysburg", None, None),
    ("us-grantham", "Grantham", "city", "us-pa", None, None),
    ("us-grantham-messiah", "Messiah College", "institution", "us-grantham", None, ["Messiah University"]),
    ("us-norfolk", "Norfolk", "city", "us-va", 4776222, None),
    ("us-norfolk-odu", "Old Dominion University", "institution", "us-norfolk", None, ["ODU"]),
    ("us-camden", "Camden", "city", "us-nj", 4501018, None),
    ("us-camden-rutgers", "Rutgers University–Camden", "institution", "us-camden", None,
     ["Rutgers-Camden", "Rutgers University at Camden"]),
    ("us-college-park", "College Park", "city", "us-md", 4351977, None),
    ("us-college-park-umd", "University of Maryland, College Park", "institution", "us-college-park", None,
     ["UMD College Park", "University of Maryland College Park"]),
    ("us-jacksonville", "Jacksonville", "city", "us-fl", 4160021, None),
    ("us-jacksonville-unf", "University of North Florida", "institution", "us-jacksonville", None, ["UNF"]),
    ("us-san-diego-sdsu", "San Diego State University", "institution", "us-san-diego", None, ["SDSU"]),
    ("us-lubbock", "Lubbock", "city", "us-tx", 5525577, None),
    ("us-lubbock-ttu", "Texas Tech University", "institution", "us-lubbock", None, ["Texas Tech"]),
    ("us-san-luis-obispo", "San Luis Obispo", "city", "us-ca", 5392323, None),
    ("us-san-luis-obispo-cal-poly", "California Polytechnic State University", "institution", "us-san-luis-obispo", None,
     ["Cal Poly", "Cal Poly San Luis Obispo"]),
    ("bg-varna", "Varna", "city", "bg", 726050, None),
    ("au-bundoora", "Bundoora", "city", "au-vic", 8349381, None),
    ("au-bundoora-pit", "Phillip Institute of Technology", "institution", "au-bundoora", None, None),
    ("au-gold-coast", "Gold Coast", "city", "au-qld", 2165087, None),
    ("au-gold-coast-bond", "Bond University", "institution", "au-gold-coast", None, None),
    ("au-perth-curtin", "Curtin University", "institution", "au-perth", None, None),
]


def rcd(r, text):
    """A notes clause naming a regional contest director from a roster."""
    season = {id(R92): "1992-93", id(R93): "1993-94", id(R94): "1994-95"}[id(r)]
    return f"regional contest director {text} (ACM's {season} list)"


def cr90(site, date, director, size):
    return (f"ran: {CR90} lists the region's contest of fall 1989 — site {site}, {date}, {director}, {size} ({HP})")


# --- new contests: series -> (contest to insert after, entry) ------------------------------------------------
NEW_CONTESTS = {
    "nena": ("nena-1988", {
        "id": "nena-1989", "season": 1990, "date": "1989-11-04", "location": "Western New England College, Springfield, MA",
        "sites": [{"location": "us-springfield-ma-western-new-england"}], "cms_ids": [], "parent": "wf-1990",
        "next": "nena-1992",
        "provenance": [cr90("Western New England College", "Nov. 4", "director Jim Carabetta", "35 teams from 35 schools")],
        "notes": "35 teams from 35 schools; regional contest director Jim Carabetta (Poucher's 1990 report)"}),
    "gny": (None, {
        "id": "gny-1989", "season": 1990, "date": "1989-11-19", "location": "Manhattan College, Riverdale, NY",
        "sites": [{"location": "us-manhattan-college"}], "cms_ids": [], "parent": "wf-1990", "next": "gny-1992",
        "provenance": [cr90("Manhattan College", "Nov. 19", "director Andrew Farber", "23 teams from 20 schools")],
        "notes": "23 teams from 20 schools; regional contest director Andrew Farber (Poucher's 1990 report)"}),
    "ncna": ("ncna-1985", {
        "id": "ncna-1989", "season": 1990, "date": "1989-11-04", "location": "a number of satellite sites",
        "cms_ids": [], "parent": "wf-1990", "next": "ncna-1992",
        "provenance": [cr90("'A number of satellite sites'", "Nov. 4", "director Brian Rudolph", "92 teams from 63 schools")],
        "notes": "92 teams from 63 schools, the largest region that season; regional contest director Brian Rudolph "
                 "(Poucher's 1990 report)"}),
    "pacnw": (None, {
        "id": "pacnw-1989", "season": 1990, "date": "1989-11-18",
        "location": "University of Portland; California State University, Sacramento",
        "sites": [{"location": "us-portland-university"}, {"location": "us-sacramento-csus"}], "cms_ids": [],
        "parent": "wf-1990", "next": "pacnw-1992",
        "provenance": [cr90("U. Portland and Cal State @Sacramento", "Nov 18", "directors Edward Epp and John Clevenger",
                            "39 teams from 22 schools")],
        "notes": "the Pacific Region of the time; 39 teams from 22 schools; regional contest directors Edward Epp and "
                 "John Clevenger (Poucher's 1990 report)"}),
}
NEXT_FIX = {"nena-1988": "nena-1989", "ncna-1985": "ncna-1989"}

S = "src"  # shorthand keys of an edit
E: dict[str, dict] = {}


def ed(cid, **kw):
    e = E.setdefault(cid, {"prov": [], "src": [], "ops": [], "notes": []})
    for k, v in kw.items():
        if k in ("prov", "src", "ops", "notes"):
            e[k] += v
        else:
            e[k] = v


# --- World Finals ----------------------------------------------------------------------------------------------
ed("wf-1985", date="1985-03-12",
   prov_sub=("date: NOT from a primary source",
             "date 1985-03-12: the CSC '85 programme in Communications of the ACM 28(2), Feb 1985, says the contest 'is to "
             "be held Tuesday' (12 March 1985) and lists '5:00 PM Scholastic Programming Contest' before the riverboat "
             f"reception ({CACM['url']}); the organisers' own schedule, so it outweighs CLIST's 13 March, and Felix 692 "
             f"(18 Jan 1985, 'on March 13') is a student note written before the event ({HP})"),
   src=[(CACM, "report", {}), (FELIX728, "report", {"note": "Imperial College London came eleventh in the 1985 Finals "
                                                       "(Felix 728, 24 Jan 1986)"})],
   prov=[f"Imperial College London placed 11th: Felix 728 (24 Jan 1986) says O'Connor and Sherlock 'were part of the team "
         f"which came eleventh in last year's world final' ({HP})"])
ed("wf-1983", notes=["24 teams; six problems"],
   src=[(NEB83, "report", {}), (BRUIN83, "report", {"note": "UCLA Daily Bruin, 9 Mar 1983: held 'Feb. 16 in Melbourne, "
                                                    "Florida', teams from 24 universities; not yet captured"})],
   prov=["24 teams: Daily Nebraskan, 22 Feb 1983 ('The 24 competing teams were given six problems'; its 'in Orlando' is "
         "the travel city); UCLA Daily Bruin, 9 Mar 1983, gives Feb. 16, Melbourne, Florida, and 24 universities, and says "
         f"only UCLA and Nebraska completed all six problems ({HP})"])
ed("wf-1995", src=[(HQ95, "report", {})],
   prov=[f"HQ's 1995 Final Report: 38 teams advanced; 780 teams in 16 regionals, over 900 with preliminaries ({HP})"])

# --- North America, fall 1989 ----------------------------------------------------------------------------------
ed("ecna-1989", notes=["62 teams from 54 schools; regional contest director Nancy Thibeault (Poucher's 1990 report)"],
   prov=[cr90("Wright State University", "Nov. 4", "director Nancy Thibeault", "62 teams from 54 schools")])
ed("seusa-1989", date="1989-11-18", location="Florida International University, Miami, FL",
   ops=[("add", "us-miami-fiu")],
   notes_sub=("Date, host and full results not found yet", "Full results not found yet"),
   notes=["42 teams from 32 schools; regional contest director Masoud Milani (Poucher's 1990 report)"],
   prov=[cr90("Florida International University", "Nov. 18", "director Masoud Milani", "42 teams from 32 schools")])
ed("scusa-1989", date="1989-11-17", location="SCR Conference, Tulsa, OK", ops=[("add", "us-tulsa")],
   notes=["held with the SCR conference; 55 teams from 37 schools; contact Jim Nolen (Poucher's 1990 report)"],
   prov=[cr90("SCR Conference, Tulsa, OK", "Nov. 17", "contact Jim Nolen", "55 teams from 37 schools")])
ed("rmc-1989", date="1989-11-04", location="UC-Colorado Springs, Weber State and U. of Calgary",
   ops=[("add", "us-colorado-springs-uccs"), ("add", "us-ogden-weber-state"), ("add", "ca-calgary-university")],
   notes=["33 teams from 22 schools; regional contest director Ron Halbgewachs (Poucher's 1990 report)"],
   prov=[cr90("UC-Colorado Springs, Weber State and U. of Calgary", "Nov. 4", "director Ron Halbgewachs",
              "33 teams from 22 schools")])
ed("socal-1989", date="1989-11-18", location="University of Nevada, Las Vegas", ops=[("add", "us-las-vegas-nevada")],
   notes=["22 teams from 16 schools; regional contest director Marc Furon (spelled Mark in Poucher's 1990 report)"],
   prov=[cr90("UNLV", "Nov. 18", "director 'Mark Furon' (Marc Furon)", "22 teams from 16 schools") +
         "; replaces the location 'San Diego State (Pacific-southern slot)', which had no source"])
ed("erc-1989", date="1989-12-02", ops=[("set", "nl-eindhoven", "nl-eindhoven-tue")],
   prov_sub=("date read from https://chipcie.wisv.ch/archive/1989/nwercpc/problemset.pdf",
             "date 1989-12-02: the European final was on Saturday 2 December 1989 at TU Eindhoven — Verhoeff's call "
             "(news:768@ecrcvax.UUCP, 12 Sep 1989: 'Saturday December 2nd, 1989, at Eindhoven University of Technology'), "
             "the results posted on 5 Dec 1989 (news:1304@eutrc3.urc.tue.nl), Cursor of 24 Nov and 8 Dec 1989, and "
             "Poucher's 1990 report ('Eindhoven University of Technology, Dec. 2'); 10 November 1989, the date on the "
             f"CHipCie problem set, was the TU/e preliminary ({HP})"),
   notes=["23 teams from 20 schools; regional contest director Tom Verhoeff (Poucher's 1990 report)"],
   src=[({"url": "news:768@ecrcvax.UUCP"}, "report", {})],
   prov=[cr90("Eindhoven University of Technology", "Dec. 2", "director Tom Verhoeff", "23 teams from 20 schools")])

# --- North America, fall 1992 (R92) ------------------------------------------------------------------------------
R92ROWS = {  # contest: (date, location string, ops, director clause, extra note)
    "ecna-1992": ("1992-11-07", "Shawnee State University, Portsmouth, OH", [("add", "us-portsmouth-shawnee-state")],
                  "Brian A. Rudolph, Shawnee State University", None),
    "gny-1992": ("1992-11-08", "Manhattan College, Riverdale, NY", [("add", "us-manhattan-college")],
                 "Carol Hurwitz, Manhattan College", None),
    "mausa-1992": ("1992-11-14", "seven sites: Gettysburg College; Messiah College; Old Dominion University; Rutgers "
                   "University at Camden; University of Delaware; University of Maryland, College Park; Virginia Tech",
                   [("add", x) for x in ("us-gettysburg-college", "us-grantham-messiah", "us-norfolk-odu", "us-camden-rutgers",
                                         "us-newark-delaware", "us-college-park-umd", "us-blacksburg-virginia-tech")],
                   "Larry Wilson, Old Dominion University (contact addresses at cs.umd.edu)",
                   "the July 1992 post names Olafur Gudmundsson as RCD; the October list names Larry Wilson"),
    "mcpc-1992": ("1992-11-07", "six sites: University of Illinois at Urbana-Champaign; University of Illinois at Chicago; "
                  "University of Missouri - Kansas City; Middle Tennessee State University; Harding University; Southwest "
                  "Missouri State University",
                  [("add", x) for x in ("us-urbana-uiuc", "us-chicago-uic", "us-kansas-city-missouri",
                                        "us-murfreesboro-middle-tennessee", "us-searcy-harding", "us-springfield-smsu")],
                  "Joseph W. Trigg, Southwest Missouri State University", None),
    "rmc-1992": ("1992-11-14", "University of Colorado at Boulder; University of Saskatchewan",
                 [("drop", "us-denver-metropolitan"), ("add", "us-boulder-colorado"), ("add", "ca-saskatoon-saskatchewan")],
                 "Charles P. Howerton, Metropolitan State College of Denver",
                 "Metropolitan State College of Denver is the director's school, not a site"),
    "ncna-1992": ("1992-11-07", "distributed sites", [], None, None),
    "nena-1992": ("1992-11-07", "Western New England College, Springfield, MA",
                  [("add", "us-springfield-ma-western-new-england")], "Jim Carabetta, Western New England College",
                  "preliminaries on 17 Oct 1992 at Providence College (eastern), SUNY Albany (central) and SUNY Oswego "
                  "(western); the championship on 7 Nov at Western New England College"),
    "pacnw-1992": ("1992-11-21", "California State University, Chico (Northern California); Western Washington University "
                   "(Pacific Northwest)", [("add", "us-chico-csu"), ("add", "us-bellingham-wwu")], None, None),
    "scusa-1992": ("1992-11-14", "Texas A&M University, College Station, TX", [("add", "us-college-station-tamu")],
                   "Walter C. Daugherity, Texas A&M University", None),
    "seusa-1992": ("1992-11-07", "University of North Florida, Jacksonville, FL", [("add", "us-jacksonville-unf")],
                   "Robert F. Roggio, University of North Florida", None),
    "socal-1992": ("1992-11-21", "San Diego State University", [("add", "us-san-diego-sdsu")], "Marc K. Furon, Unocal", None),
    "seerc-1992": ("1992-10-07", "Varna, Bulgaria", [("add", "bg-varna")], "Nickolay Ivanov, ACMBUL, Varna", None),
    "south-pacific-1992": ("1992-12-05", "Auckland Institute of Technology (Wellesley campus), Auckland; Phillip Institute "
                           "of Technology (Bundoora campus), Victoria",
                           [("add", "nz-auckland-aut"), ("add", "au-bundoora-pit")],
                           "Raewyn Boersen, Auckland Institute of Technology", None),
}
for cid, (d, loc, ops, who, extra) in R92ROWS.items():
    kw = {"date": d, "location": loc, "ops": ops, "src": [(R92, "report", {})], "prov": []}
    if cid == "seerc-1992":
        kw["prov"].append(f"date 1992-10-07: the list gives the span 10/4/92 - 10/8/92 at Varna; the second to last day "
                          f"of a span of four days or more (DEFINITIONS.md); {cite(R92)}; the contest day is not confirmed ({HP})")
        kw["notes_sub"] = ("no document about the contest itself (date, place, results) was found",
                           "ACM's list of 6 Oct 1992 gives its planned span and site; no results found")
    else:
        kw["prov"].append(planned_date(R92, d))
    if ops:
        kw["prov"].append(planned_site(R92, loc))
    notes = []
    if who:
        notes.append(rcd(R92, who))
    if extra:
        notes.append(extra)
    kw["notes"] = notes
    ed(cid, **kw)
ed("taiwan-1992", src=[(R92, "report", {})], notes=[rcd(R92, "C. J. Hwang, Southwest Texas State University") +
                                                    "; date and site 'To Be Announced' in that list"])
ed("werc-1992", ops=[("set", "be-gent", "be-gent-university")], src=[(R92, "report", {})],
   notes=[rcd(R92, "Sven Neirynck")],
   prov=[f"site University of Ghent and planned date 11/14/92 (a Saturday) in {cite(R92)}: the first day of a two-day "
         f"event; the contest day 15 November is the problem set's ({HP})"])

# --- fall 1993 (R93) ---------------------------------------------------------------------------------------------
ed("ecna-1993", src=[(R93, "report", {})], notes=[rcd(R93, "Jo C. Ebergen, University of Waterloo")],
   prov_sub=("date 1993-11-06: the last day of the span",
             f"date 1993-11-06 confirmed: 'Saturday November 6, 1993' at the University of Waterloo in {cite(R93)} "
             f"({HP})"))
ed("scusa-1993", date="1993-11-13", location="Texas Tech University, Lubbock, TX",
   ops=[("drop", "us-college-station-tamu"), ("add", "us-lubbock-ttu")], src=[(R93, "report", {})],
   notes=[rcd(R93, "Donald J. Bagert, Texas Tech University")],
   prov=[planned_date(R93, "1993-11-13"),
         planned_site(R93, "Texas Tech University") + "; replaces 'Texas A&M (site TAMU)', read off the 1994 Finals "
         "results, probably a qualifier's school"])
ed("seusa-1993", date="1993-11-06", src=[(R93, "report", {})],
   notes=[rcd(R93, "Dewey Rundus, University of South Florida") + "; the site 'To Be Announced' there, so the University "
          "of North Florida on record may be carried over from 1992"],
   prov=[planned_date(R93, "1993-11-06")])
ed("socal-1993", date="1993-11-20", location="Cal Poly, San Luis Obispo", ops=[("add", "us-san-luis-obispo-cal-poly")],
   src=[(R93, "report", {})], notes=[rcd(R93, "Marc K. Furon")],
   prov=[planned_date(R93, "1993-11-20"), planned_site(R93, "Cal Poly, San Luis Obispo")])
ed("mcpc-1993", date="1993-10-30", location="satellite sites (not named)", src=[(R93, "report", {})],
   notes=[rcd(R93, "Joseph W. Trigg, Southwest Missouri State University")],
   prov=[planned_date(R93, "1993-10-30"), planned_site(R93, "'Satellite Sites TBA'")])
ed("rmc-1993", date="1993-11-06", location="Utah State University; University of Calgary",
   ops=[("drop", "us-denver-metropolitan"), ("add", "us-logan-utah"), ("add", "ca-calgary-university")],
   src=[(R93, "report", {})],
   notes=[rcd(R93, "Charles P. Howerton, Metropolitan State College of Denver") + "; Shub's results post adds a "
          "Colorado site"],
   prov=[planned_date(R93, "1993-11-06"), planned_site(R93, "Utah State University, University of Calgary")])
ed("ncna-1993", date="1993-11-06", location="distributed sites", src=[(R93, "report", {})],
   notes=[rcd(R93, "Stan Wileman, University of Nebraska at Omaha")], prov=[planned_date(R93, "1993-11-06")])
ed("gny-1993", location="Manhattan College, Riverdale, NY", ops=[("add", "us-manhattan-college")], src=[(R93, "report", {})],
   notes=[rcd(R93, "Carol Hurwitz, Manhattan College") + "; date 'To Be Announced' there"],
   prov=[planned_site(R93, "Manhattan College")])
ed("mausa-1993", src=[(R93, "report", {})],
   notes=[rcd(R93, "Sallie Henry, Virginia Tech") + "; date and site 'To Be Announced' there"])
for cid, who in (("nena-1993", "Jim Carabetta, Western New England College"),
                 ("pacnw-1993", "John Clevenger, California State University at Sacramento"),
                 ("seerc-1993", "Nikolay Ivanov, ACMBUL, Varna")):
    ed(cid, src=[(R93, "report", {})], notes=[rcd(R93, who) + "; date and site 'To Be Announced' there"])
ed("werc-1993", src=[(R93, "report", {})], notes=[rcd(R93, "Robin O'Leary, University of Swansea")])
ed("taiwan-1993", src=[(R93, "report", {})], notes=[rcd(R93, "C. J. Hwang, Southwest Texas State University")],
   prov=[f"the same list gives 'November 24' at Nat'l Tsing-Hua University, Taiwan ({HP})"])
ed("south-pacific-1993", date="1993-12-04",
   location="Perth (site not named); Royal Melbourne Institute of Technology; Bond University, Gold Coast",
   ops=[("add", "au-perth"), ("add", "au-melbourne-rmit"), ("add", "au-gold-coast-bond")], src=[(R93, "report", {})],
   notes=[rcd(R93, "Raewyn Boersen, Auckland Institute of Technology")],
   prov=[planned_date(R93, "1993-12-04"), planned_site(R93, "Perth ('location to be announced'), RMIT, Bond University")])

# --- fall 1994 (R94) ---------------------------------------------------------------------------------------------
for cid, who in (("ecna-1994", "Jo C. Ebergen, University of Waterloo"), ("gny-1994", "Carol Hurwitz, Manhattan College"),
                 ("mausa-1994", "Larry Wilson, Old Dominion University"),
                 ("mcpc-1994", "Joseph W. Trigg, Southwest Missouri State University"),
                 ("rmc-1994", "Charles P. Howerton, Metropolitan State College of Denver"),
                 ("ncna-1994", "Stanley Wileman, University of Nebraska at Omaha"),
                 ("nena-1994", "Jim Carabetta, Western New England College"),
                 ("pacnw-1994", "John Clevenger, California State University at Sacramento"),
                 ("scusa-1994", "Donald J. Bagert, Texas Tech University"),
                 ("seusa-1994", "Brendan Machado, Mercer University"), ("socal-1994", "Marc K. Furon"),
                 ("nwerc-1994", "Matty Huntjens, Vrije Universiteit Amsterdam (the call for participation is signed by the "
                                "local organisers)"),
                 ("swerc-1994", "Frank Moehle, VIS, ETH Zürich"),
                 ("seerc-1994", "Nicolae Tapus, Politehnica University of Bucharest"),
                 ("taiwan-1994", "C. J. Hwang, Southwest Texas State University"),
                 ("south-pacific-1994", "Raewyn Boersen, Auckland Institute of Technology")):
    ed(cid, src=[(R94, "report", {})], notes=[rcd(R94, who)])
ed("seusa-1994", prov=[f"a second source for site and date: {cite(R94)} gives Mercer University, November 19, 1994 ({HP})"])
ed("nena-1994", location="Westfield State College/Western New England College; SUNY Oswego",
   ops=[("add", "us-westfield-state-university"), ("add", "us-oswego-suny")],
   prov=[planned_site(R94, "Westfield State College/Western New England College and SUNY Oswego") +
         "; the MIT News article names Oswego only"])
ed("pacnw-1994", location="University of San Francisco; University of Washington", ops=[("add", "us-seattle-washington")],
   prov=[planned_site(R94, "University of San Francisco and University of Washington")])
ed("south-pacific-1994", location="Auckland Institute of Technology; Curtin University, Perth; Bond University, Gold Coast; "
                                  "RMIT, Melbourne",
   ops=[("add", "au-perth-curtin"), ("add", "au-gold-coast-bond"), ("add", "au-melbourne-rmit")],
   prov=[planned_site(R94, "AIT (Auckland), Curtin University (Perth), Bond University (Gold Coast), RMIT (Melbourne)")])

# --- other North America -------------------------------------------------------------------------------------------
ed("nac-2020", date="2020-02-22",
   prov=["date 2020-02-22: the contest day within the event of 20-22 February 2020 (https://nac.icpc.global/history/year2020/); "
         "the University of Texas copy of the scoreboard is filed as https://www.cs.utexas.edu/~utpc/scoreboards/2020-02-22.pdf; "
         f"the 2020-02-23 on record had no source and looks like the end of the CMS contest window ({HP})"])
ed("socal-1979", location="California State University, Northridge", ops=[("add", "us-northridge-csun")],
   prov=["location CSUN: the Daily Sundial of 9 Nov 1979 has CSUN's Computer Science Association hosting the 1979 regional, and "
         "that of 14 Nov 1980 says 1980 is 'the second year CSUN has entered the competition and the second year it has hosted "
         f"it' (https://digital-collections.csun.edu/digital/collection/Sundial/id/20282) ({HP})"])
ed("socal-1980", date="1980-11-16", location="California State University, Northridge", ops=[("add", "us-northridge-csun")],
   prov=["date 1980-11-16 and location CSUN: the Daily Sundial of Friday 14 Nov 1980, 'Programming competition to be held at CSUN "
         "Sunday' (https://digital-collections.csun.edu/digital/collection/Sundial/id/20282); a newspaper's announcement, so "
         f"the contest day is not confirmed ({HP})"])
for y in (1984, 1985, 1986, 1987):
    ed(f"socal-{y}", prov=["recollection: Marc Furon (SoCal RCD 1983-1999, email to Fredrik Niemelä 2026-06-03) wrote a CDC/NOS "
                           "contest system in 1984 that was 'only used in Southern California for four years--two years at CSU "
                           "Fullerton, two more at CSU Dominguez Hills', after three years on VAXes; which year was where is not "
                           f"stated ({HP})"])
ed("seusa-1995", location="University of South Alabama, Mobile, AL",
   ops=[("drop", "us-macon-mercer"), ("add", "us-mobile-south-alabama")], src=[(VANB, "report", {})],
   prov=["location University of South Alabama, Mobile (was 'Mercer Univ', no source): the region's own list of past contests "
         "gives '1995 SE USA Regional, University of South Alabama, Mobile, Alabama' (http://seusa.vanb.org/); one source, so "
         f"the place is not confirmed ({HP})"])

# --- Europe --------------------------------------------------------------------------------------------------------
ed("seerc-1994", prov=[])  # director only (above)
for y in (1983, 1984, 1985, 1986, 1987):
    ed(f"erc-{y}", prov=["recollection: Tom Verhoeff (European RCD 1988-1990, email of 2026-06-09) — before 1988 the regionals "
                         "were 'at least twice in London, probably Imperial College or Southbank'; the director before 1988 was "
                         f"Kirit Joshi, who 'did this for several years'; Luc Boullart (State University of Ghent) 'played a role' ({HP})"])
ed("erc-1983", prov=["the first European regional: Verhoeff's call for the 1989 contest is titled 'THE 7th EUROPEAN REGIONAL "
                     f"SCHOLASTIC PROGRAMMING CONTEST' (news:768@ecrcvax.UUCP, 12 Sep 1989), so 1983 was the 1st ({HP})"])
ed("erc-1986", location="London", ops=[("add", "gb-london")],
   prov=["location London: Verhoeff coached a TU Eindhoven team 'in London in the regionals' that qualified for the 1987 Finals "
         f"in Saint Louis (his email of 2026-06-09 and his 2025 IOI paper) ({HP})"])
ed("erc-1988", notes=["24 teams (Verhoeff's call of 12 Sep 1989, after the event; Cursor's preview said 25 teams from eight "
                      "countries)"])
ed("nkp-1991", prov=["the NKP was founded in 1991 'als nationale voorronde' for the ACM contests, and GEWIS in 1996 called it "
                     "'traditionally the preparation and selection contest for the ACM Northwest European Regional'; no NKP "
                     f"was held in 1999 (the history project's notes/benelux-nkp-bapc-history.md §1) ({HP})"])

# --- Asia, South Pacific -------------------------------------------------------------------------------------------
ed("taiwan-1996", location="National Sun Yat-Sen University, Kaohsiung", ops=[("set", "tw-taipei", "tw-kaohsiung-nsysu")],
   src=[(RG96, "report", {})],
   notes=["regional contest director C. J. Hwang, co-directors Shian-Shyong Tseng and I-Peng Lin (ACM's 1996-97 regionals page)"],
   prov=["location National Sun Yat-Sen University, Kaohsiung (was 'Taipei'): ACM's 1996-97 regionals page, 'Region 1 (Kaohsiung,"
         f"Taiwan)', 'Location: National Sun Yat-Sen University, Kaohsiung, Taiwan' ({RG96['url']}, Wayback 1996-12-21) ({HP})"])
ed("taiwan-1994", prov=["the Hong Kong finalist was HKUST, not the University of Hong Kong: the 1995 Finals results list 'Hong "
                        "Kong UST' and 'Tsing Hua Univ', and Radev's earlier list (news:3en647$mi8@play.cs.columbia.edu, 7 Jan "
                        f"1995) marks 'U. of Hong Kong' with 'PLEASE VERIFY THIS' ({HP})"])
ed("taiwan-1995", src=[], notes=[])
ed("awc-2021", location="Dhaka, Bangladesh; Gwalior and Pune, India; Topi, Pakistan (led by GIK Institute)",
   ops=[("set", "in-kolkata", "pk-topi-gik"), ("add", "bd-dhaka"), ("add", "in-gwalior"), ("add", "in-pune")],
   src=[(GIKI, "report", {})],
   prov=["location: GIKI's report of 26 Dec 2022 — the final (23-25 Dec 2022) was led by GIK Institute and run 'in parallel at "
         "three different international sites including Bangladesh (Dhaka), India (Gwalior-Pune) and Pakistan (Topi)'; the "
         f"CMS's Kolkata site is its stale site string ({HP})"])
ed("south-pacific-2024", location="UNSW Sydney", src=[(SPP24, "report", {})],
   prov=["location UNSW Sydney (was 'UWA'): 'to be held on October 20, 2024, at UNSW Sydney' "
         f"(https://sppcontests.org/archive/2024-icpc-results/) ({HP})"])

# --- notes on single sources ---------------------------------------------------------------------------------------
SOURCE_NOTES = {
    ("wf-1990", "http://icpc.baylor.edu/Past/icpc91/finals/Standings.html"):
        "headed '1991 ACM Programming Contest Finals sponsored by AT&T' but lists the 1990 order (Otago, Maryland, Stanford, "
        "...; 24 teams): filed here by its content, and its header dates nothing; the address later served the real 1991 "
        "standings ('corrected 11 Sep 2008 by wbp')",
}


def put(c, key, value, after):
    if key in c:
        c[key] = value
        return
    items = list(c.items())
    at = next((i + 1 for k in after for i, (kk, _) in enumerate(items) if kk == k), len(items))
    items.insert(at, (key, value))
    c.clear()
    c.update(items)


def apply_ops(c, ops):
    done = []
    if ops and "sites" not in c:
        put(c, "sites", [], after=("location", "date", "season"))
    sites = c.get("sites") or []
    phys = [s for s in sites if not s.get("type")]
    for op in ops:
        if op[0] == "add":
            if op[1] not in {s.get("location") for s in sites if not s.get("type")}:
                sites.append({"location": op[1]})
                done.append(f"add {op[1]}")
        elif op[0] == "set":
            hit = [s for s in sites if s.get("location") == op[1] and s.get("type") != "administrative"]
            if not hit:
                continue
            assert len(hit) == 1, (c["id"], op)
            hit[0]["location"] = op[2]
            done.append(f"set {op[1]} -> {op[2]}")
        elif op[0] == "drop":
            hit = [s for s in phys if s.get("location") == op[1]]
            for s in hit:
                sites.remove(s)
                done.append(f"drop {op[1]}")
    if "sites" in c and not c["sites"]:
        del c["sites"]
    return done


def join_notes(c, extra, sub):
    n = c.get("notes") or ""
    if sub and sub[0] in n:
        n = n.replace(sub[0], sub[1])
    for x in extra:
        if x and x not in n:
            n = f"{n}; {x}" if n else x
    if n:
        put(c, "notes", n, after=("provenance", "problems", "sources", "next"))


def set_wf1982(write):
    p = ROOT / "problemsets" / "wf-1982.yaml"
    t = p.read_text()
    if "unused:" in t:
        return False
    new = t.replace("count: 8\n", "count: 6\n", 1).replace("    '8': p-c22b73ca\n", "", 1)
    prob = "- id: p-c22b73ca\n  name: Microcomputer Switch Controller\n"
    assert prob in new
    new = new.replace(prob, "", 1).replace("provenance:\n", "unused:\n" + prob + "provenance:\n", 1)
    line = ("problem 8, Microcomputer Switch Controller, is hand-marked 'not used' on page 12 of our copy of the booklet "
            "(wf/wf-1982/problemset/20261116-live-27ed65b1/1982.pdf, seen 2026-12-10), as problems 7 and 8 of the 1983 "
            "booklet are: listed under unused; problem 7 is not in the scan, so count 6 (7 if a used problem 7 turns up) "
            "(ICPC history project, corrections of 2026-12-10)")
    new = new.rstrip("\n") + "\n" + yaml.dump([line], Dumper=Dumper, allow_unicode=True, width=100)
    if write:
        p.write_text(new)
    return True


def registry(write):
    p = ROOT / "registry" / "cms-triage.yaml"
    t = p.read_text()
    n = t
    for cid in (924, 1470, 1834):
        n = re.sub(rf"(- cms_id: {cid}\n  reason: )camp\n",
                   r'\1minor\n  reason_note: "history project 2026-12-10: filed as camp by a name pattern; Campeche is a '
                   r'Mexican state, so a contest, not a training camp; no mainline sign"\n', n)
    for cid in (5861, 7535):
        n = re.sub(rf"(- cms_id: {cid}\n  reason: )challenge\n((?:  (?!family)[a-z_]+: .*\n)*)",
                   lambda m: m.group(1) + "special\n" + m.group(2) + "  family: girls-special\n", n)
    if write and n != t:
        p.write_text(n)
    return n != t


def definitions(write):
    p = ROOT / "DEFINITIONS.md"
    t = p.read_text()
    n = t.replace("`wf-2022` ran in Luxor on 2024-04-19", "`wf-2022` ran in Luxor on 2024-04-18")
    if write and n != t:
        p.write_text(n)
    return n != t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    LOC = load_locations()
    new_ids = {x[0] for x in NEW_NODES}
    series = load_series()
    where = {c["id"]: (sid, c) for sid, d in series.items() for c in d["contests"]}
    log, touched = [], set()
    for cid, e in E.items():
        assert cid in where, cid
        for op in e["ops"]:
            for x in op[1:]:
                assert x in LOC or x in new_ids, (cid, op)
    # new contests
    for sid, (after, c) in NEW_CONTESTS.items():
        d = series[sid]
        if c["id"] in where:
            continue
        ids = [x["id"] for x in d["contests"]]
        at = ids.index(after) + 1 if after else 0
        d["contests"].insert(at, json.loads(json.dumps(c)))
        touched.add(sid)
        log.append({"contest": c["id"], "change": ["new contest"]})
    for cid, nxt in NEXT_FIX.items():
        sid, c = where[cid]
        if c.get("next") != nxt:
            c["next"] = nxt
            touched.add(sid)
    for cid, e in E.items():
        sid, c = where[cid]
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        ch = []
        if "date" in e and c.get("date") != e["date"]:
            ch.append(f"date {c.get('date')} -> {e['date']}")
            put(c, "date", e["date"], after=("name", "season"))
        if "location" in e and c.get("location") != e["location"]:
            ch.append(f"location {c.get('location')!r} -> {e['location']!r}")
            put(c, "location", e["location"], after=("date", "name", "season"))
        ch += apply_ops(c, e["ops"])
        for src, role, extra in e["src"]:
            _, changed = add_source(c, src["url"], role, **({"as_of": src["as_of"]} if src.get("as_of") else {}), **extra)
            if changed:
                ch.append(f"source {role} {src['url']}")
        prov = c.get("provenance") or []
        if e.get("prov_sub"):
            old, new = e["prov_sub"]
            hit = [i for i, p in enumerate(prov) if p.startswith(old)]
            if hit and prov[hit[0]] != new:
                prov[hit[0]] = new
                ch.append("provenance line replaced")
            elif not hit and new not in prov:
                prov.append(new)
        for line in e["prov"]:
            if line not in prov:
                prov.append(line)
        if prov:
            put(c, "provenance", prov, after=("problems", "sources", "next"))
        join_notes(c, e["notes"], e.get("notes_sub"))
        if json.dumps(c, sort_keys=True, ensure_ascii=False) != before:
            touched.add(sid)
            log.append({"contest": cid, "change": ch or ["provenance/notes"]})
    for (cid, url), note in SOURCE_NOTES.items():
        sid, c = where[cid]
        s = next(s for s in c["sources"] if s["url"] == url)
        if s.get("note") != note:
            s["note"] = note
            touched.add(sid)
            log.append({"contest": cid, "change": [f"note on {url}"]})
    s82, reg, defs = set_wf1982(a.write), registry(a.write), definitions(a.write)
    new_nodes = [x for x in NEW_NODES if x[0] not in LOC]
    print(len(log), "contest changes;", len(touched), "series;", len(new_nodes), "new nodes;",
          "wf-1982 set" if s82 else "", "registry" if reg else "", "DEFINITIONS" if defs else "")
    if not a.write:
        for x in log:
            print(" ", x["contest"], "|", "; ".join(x["change"]))
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    have = {n["id"] for n in L}
    for nid, name, typ, parent, gid, aliases in NEW_NODES:
        if nid in have:
            continue
        node = {"id": nid, "name": name, "type": typ, "parent": parent}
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
    new_text = hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
    if new_text != text:
        p.write_text(new_text)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    out = ROOT / "data" / "history-corrections-2026-12-10.json"
    out.write_text(json.dumps({"applied": log, "new_nodes": [x[0] for x in new_nodes]}, indent=1, ensure_ascii=False) + "\n")
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
