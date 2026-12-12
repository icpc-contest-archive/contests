#!/usr/bin/env python3
"""Problem sets from the Bills Archive scans (Fredrik, 2026-12-12: "Yes. please!" to filing the remaining
problem-set scans of Bill Poucher's papers in the problem archive and listing their problems here).

The scans are the ICPC history project's sources/bills-archive/lidia-bin-scans/1505_Bin3_Container<X> (paper from
ICPC headquarters' storage, scanned in 2026). They are not public: each is cited by its container name in
`provenance`, never as a source address. This pass covers the 31 sets for which no statement was held; the scans
of sets already held, the collections of single problems, the local contests and the scans not yet identified are
listed in reports/bills-archive-scans-2026-12-12.md.

SPEC is also read by the one-off script that cut the pages and filed them in icpc-problem-archive.

Idempotent. Usage: python3 tools/apply_bills_scans_2026_12_12.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import make_set, pid, reorder  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_bills_scans_2026_12_12.py"
MARK = f"({TOOL})"
SO = "icpc-problem-archive/statement-only"
UNTITLED = "the document gives the problem no title"


def S(sid, scan, pages, problems, head, **kw):
    """One set: id (also the contest id), scan container, pages cut, problems, what the document is headed."""
    return dict(sid=sid, scan=scan, pages=pages, problems=problems, head=head, **kw)


SPEC = [
    S("scusa-1986", "BBB_0001", "1-6", [("1", "Domino Solitaire"), ("2", "Hamming Characters"),
      ("3", "Pascal's Triangle"), ("4", "Polynomial Composition"), ("5", "Radix Conversion")],
      "Fall 1986 ACM South Central Region Scholastic Programming Contest",
      name="Fall 1986 ACM South Central Region Scholastic Programming Contest"),
    S("scusa-1989", "EEE_0001", "1-9", [("1", "Network Grid"), ("2", "Image Connectivity"), ("3", "Exam Schedule"),
      ("4", "Tree Problem"), ("5", "Evaluating an Equations Board"), ("6", "Sparse Elimination")],
      "ACM Regional Scholastic Programming Contest, Fall 1989",
      doubt="the pages do not name the region: they are laid out and footed exactly as the South Central set of "
            "fall 1988 ('ACM Regional Scholastic Programming Contest, Fall 1988', with its 'SCR' errata sheet), "
            "whose director's papers these are"),
    S("scusa-1994", "JJJ_0010", "1-14", [("1", "Spreadsheet"), ("2", "Probe"), ("3", "I Got It!"), ("4", "Rainman"),
      ("5", "Finite State Machines"), ("6", "Softball")], "1994 ACM South Central Region Programming Contest",
      name="1994 ACM South Central Region Programming Contest"),
    S("rmc-1989", "EEE_0002", "1-9", [("1", "Recursive Functions"), ("2", "KWIC Index"), ("3", "Egyptian Fractions"),
      ("4", "Signal Triangulation"), ("5", "Partitioning an Integer"), ("6", "Special Pythagorean Triples"),
      ("7", "Happy Melvin's Auto Rental")], "1989 ACM Mountain Region Contest",
      name="1989 ACM Mountain Region Contest"),
    S("rmc-1991", "GGG_0001", "1-38", [("1", "What Time Is It?"), ("2", "Where's the Fire?"),
      ("3", "Left in the Lurch"), ("4", "The Next Permutation"), ("5", "Finite State Automaton"),
      ("6", "Medusoid Addition"), ("7", "The Jelly Bean Sort"), ("8", "The Personhood of the Newton")],
      "The ACM Scholastic Programming Contest, 1991 Mountain Region Programming Contest, Problem Set",
      name="1991 Mountain Region Programming Contest",
      extra="38 pages with the general instructions; problem 3 comes with a 15-page program listing and sample "
            "runs that were part of the hand-out"),
    S("rmc-1992", "HHH_0003", "1-16", [("1", "Connected Cities"), ("2", "Majority Rules"),
      ("3", "The CIA's Ear Bug Finding Machine"), ("4", "Operation Desert Search"),
      ("5", "Merging the Strands of Time"), ("7", "Really Big Numbers"), ("8", "Conditional Text Output")],
      "The ACM Scholastic Programming Contest, 1992 Mountain Region Programming Contest, Problem Set",
      name="1992 Mountain Region Programming Contest",
      extra="seven problems numbered 1 to 8: the sheet for problem 6 says it was deleted"),
    S("socal-1983", "AAA_0001", "9-18", [("1", "Foreign Exchange"), ("2", "Swamp County Assessor"),
      ("3", "Missile Command"), ("4", "Software Time Estimator"), ("5", "Automatic Program Constructor"),
      ("6", "Bridge Play Evaluator")], "1983/84 ACM Southern California Regional Computer Programming Contest",
      name="1983/84 ACM Southern California Regional Computer Programming Contest", rot180=[2, 3, 7, 8, 9],
      extra="the pages were scanned at all angles: five upside-down pages are turned, pages 1 and 5 are still "
            "sideways. The scan's first eight pages are another contest, CSUN's own of 1983, and are not filed"),
    S("socal-1991", "GGG_0009", "1-8", [("1", "Go See Kal"), ("2", "Swamp County Escrow"),
      ("3", "CD Dubbing Optimization"), ("4", "Kana to Romaji"), ("5", "Mystery Box"), ("6", "Lucky Digit")],
      "1991/92 ACM Southern California Regional Scholastic Programming Contest",
      name="1991/92 ACM Southern California Regional Scholastic Programming Contest"),
    S("socal-1993", "III_0010", "1-10", [("1", "Fifth Bank of Swamp County"), ("2", "Aliquot Series"),
      ("3", "House Fathers Of America"), ("4", "Morse Code Timing"), ("5", "Bonds for Education"),
      ("6", "Password Security")],
      "1993/94 Southern California Regional, ACM International Collegiate Programming Contest",
      name="1993/94 Southern California Regional ACM International Collegiate Programming Contest",
      extra="with the sample problem, 'Problem 0 (Sample): Gung Hei Fat Choy'",
      setnote="the hand-out opens with a sample problem, 'Problem 0 (Sample): Gung Hei Fat Choy', not counted"),
    S("socal-1994", "JJJ_0002", "1-14", [("1", "FlatLand Piano Movers"), ("2", "California Highway Distances"),
      ("3", "Word Transformation"), ("4", "Overlay Trees"), ("5", "Concurrent Tape Drive Usage"),
      ("6", "StealthSeismo")], "1994/95 Southern California Regional, ACM International Collegiate Programming Contest",
      name="1994/95 Southern California Regional ACM International Collegiate Programming Contest"),
    S("ncna-1989", "EEE_0004", "1-12", [("1", "Wild Thing"), ("2", "Keyed Up"), ("3", "Stellar Speller"),
      ("4", "Tempus Fugit"), ("5", "Bit Twiddler"), ("6", "Fractured Fractions")],
      "1989 ACM North Central Regional Programming Contest",
      name="1989 ACM North Central Regional Programming Contest", repo="ncna-1989", records="13-30",
      extra="the scan also has the judges' input files and correct output as print-outs (pages 13 to 25) and the "
            "judging tips (26 to 30)"),
    S("ncna-1990", "FFF_0001", "1-14", [("1", "Joker Poker"), ("2", "Arboretum"), ("3", "Letter Lexicon"),
      ("4", "Cogswell's Cogs"), ("5", "Triskaidekaphobia"), ("6", "Call Me James"), ("7", "In the Mail")],
      "1990 ACM Regional Programming Contest (the data sheets: '1990 ACM North Central Regional Programming "
      "Contest')", repo="ncna-1990", records="15-33",
      extra="the scan also has the judges' input files and correct output as print-outs (pages 15 to 33)",
      new=dict(season=1991, name="1990 ACM North Central Regional Programming Contest", parent="wf-1991",
               after="ncna-1989", next="ncna-1991")),
    S("ncna-1991", "GGG_0010", "1-14", [("1", "The Kickoff Problem"), ("2", "Mirror Mirror"),
      ("3", "Sorcerer's Apprentice"), ("4", "Syncing Signals"), ("5", "Where's the Bee?"), ("6", "Cross Words"),
      ("7", "Relative Ananagrammatics")], "1991 ACM North Central Regional Programming Contest",
      new=dict(season=1992, name="1991 ACM North Central Regional Programming Contest", parent="wf-1992",
               after="ncna-1990", next="ncna-1992")),
    S("pacnw-1990", "FFF_0003", "1-9", [("A", "Pyramids"), ("B", "Odometer Triple Palindromes"),
      ("C", "The Next Permutation"), ("D", "Big Fractions"), ("E", "The Schedule Maker"),
      ("F", "Little Cubes / Big Cube")], "no printed heading; '1990 Pacific' is written on the first page",
      doubt="the contest is named only by the handwritten '1990 Pacific'; the problems are credited to judges at "
            "CSU Stanislaus, CSU Sacramento and Pacific Lutheran University, all in ACM's Pacific region",
      new=dict(season=1991, parent="wf-1991", after="pacnw-1989", next="pacnw-1992")),
    S("pacnw-1994", "JJJ_0001", "1-12", [("A", "Robot Random Walk"), ("B", "Crossword Puzzle Grid"),
      ("C", "Resistor Networks"), ("D", "Columnar Tabulation"), ("E", "Difference Sets"), ("F", "BUSBOL"),
      ("G", "Nodes and Wires"), ("H", "Knight's Path")], "no heading: the pages carry only the problem letters",
      doubt="the pages do not name the contest: the University of Washington's page '1994 ACM Student Programming "
            "Contest, Pacific Region' lists the same eight problems under the same letters "
            "(https://homes.cs.washington.edu/~lazowska/contest/index.html, read 2026-12-12)",
      extra="problem B's pages are bound after problem H's"),
    S("nena-1989", "GGG_0003", "1-10", [("1", "Word Splicing"), ("2", "Chameleon Chess"), ("3", "Dollars and Cents"),
      ("4", "Rank the Scores"), ("5", "Problem #5", UNTITLED), ("6", "Who are the insiders?"),
      ("7", "Computing the binomial coefficient")],
      "Association for Computing Machinery Northeast Regional Computer Programming Contest (Eastern Site - WNEC), "
      "November 4, 1989"),
    S("nena-1993", "III_0009", "1-11", [("1", "Persist until the End!"), ("2", "Math Maze!"),
      ("3", "Format String Interpreter"), ("4", "DOS Directory Structure"), ("5", "Good Fences Make Good Neighbors"),
      ("6", "Number Puzzle"), ("7", "Cut, Cut, Cut!")],
      "The Northeast Regional Competition of the 1993-1994 ACM International Programming Contest, Championship "
      "Site: Western New England College, Springfield, MA, November 6, 1993",
      date="1993-11-06", location="Western New England College, Springfield, MA",
      site="us-springfield-ma-western-new-england"),
    S("nena-1994", "JJJ_0007", "1-10", [("1", "A Taxing Problem!"), ("2", "Backwards and Forwards"),
      ("3", "The new order of things"), ("4", "Problem #4", UNTITLED), ("5", "Candlepin Bowling Scoring"),
      ("6", "Amazing Rays"), ("7", "Art Appreciation")],
      "The Northeast Regional Competition, 1994-1995 ACM International Collegiate Programming Contest, Eastern "
      "Site: Western New England College; Central Site: Westfield State College; Western Site: SUNY Oswego; "
      "November 20, 1994", date="1994-11-20"),
    S("seusa-1991", "GGG_0006", "1-15", [("1", "Our Programming Language"), ("2", "Mandelblocks"),
      ("3", "Four Hands Full"), ("4", "Permalex"), ("5", "The Cash Register"), ("6", "In Close Proximity"),
      ("7", "A Lotta Bull"), ("8", "Bin Tin Tin"), ("9", "Efficient Encoding")],
      "1991 Southeast Regional ACM Programming Contest, Problems",
      name="1991 Southeast Regional ACM Programming Contest", numbered="the problems are not numbered: they are "
      "numbered here in the order of the cover's list, which is the order of the pages",
      extra="with the cover and the list of organisers"),
    S("seusa-1993", "III_0004", "1-14", [("1", "Map Orienting"), ("2", "Investment Calendar"), ("3", "Hangperson"),
      ("4", "Secret Message"), ("5", "Oil Spill Containment"), ("6", "Pick-up Sticks"), ("7", "The Bicycle Shop"),
      ("8", "I Think You Lost Your Marbles"), ("9", "Great Circle Distance")],
      "Southeast Regional Problem Set, Fall 1993"),
    S("seusa-1994", "JJJ_0009", "1-20", [("1", "Air Travel Routing"), ("2", "Any Friend of Yours is a Friend of Mine"),
      ("3", "Converting Numeric Values to English"), ("4", "Count the Anagrams"), ("5", "Factory Figures"),
      ("6", "The Information Dirt Road"), ("7", "Interval Calculator"), ("8", "Palindrome Blocks"),
      ("9", "Pompeiian Numerals"), ("10", "To Tell the Truth")], "1994 Southeast Regional Programming Contest, Problem Set",
      name="1994 Southeast Regional Programming Contest", numbered="the problems are not numbered: they are "
      "numbered here in the order of the cover's list (alphabetical), which is the order of the pages"),
    S("gny-1992", "HHH_0004", "1-12", [("1", "Pixellations"), ("2", "Real Estate Investment in the Big Easy"),
      ("3", "Lazy Knight's Phone Number"), ("4", "Point Inclusion"), ("5", "Fractured Parcel Service"),
      ("6", "Baseball Scheduling")], "1992 Greater New York ACM Programming Contest",
      name="1992 Greater New York ACM Programming Contest"),
    S("gny-1993", "III_0003", "1-14", [("1", "A Whole Lot of Nothing"), ("2", "Too Much Coconut Milk"),
      ("3", "Collecting the Rent"), ("4", "On a Long Car Trip"), ("5", "Inside Putters"), ("6", "Hang It All Up"),
      ("7", "What Halmos Realized While Riding in a Taxi ...."), ("8", "Stringing You Along")],
      "1993 Greater New York ACM Regional Collegiate Programming Contest, November 14, 1993",
      name="1993 Greater New York ACM Regional Collegiate Programming Contest", date="1993-11-14",
      extra="problem 5's page is bound before problem 4's"),
    S("gny-1994", "JJJ_0008", "1-11", [("1", "Max Factor"), ("2", "In the Name of Pseudo-Science"),
      ("3", "Knowing When to Fold"), ("4", "It's the Connections that Count"), ("5", "Problem 5", UNTITLED),
      ("6", "Up Down, Down Up"), ("7", "Frequent Flyer")],
      "1994 Greater New York ACM Regional Collegiate Programming Contest, November 12, 1994",
      name="1994 Greater New York ACM Regional Collegiate Programming Contest"),
    S("mausa-1993", "III_0002", "1-16", [("A", "Bird's Eye View"), ("B", "Factorial"), ("C", "Czar Trek"),
      ("D", "Poker"), ("E", "Triangles"), ("F", "Acronyms"), ("G", "Expressing Expressions")],
      "1993 ACM Mid-Atlantic Regional Programming Contest, hosted by Virginia Tech, Blacksburg, VA, Problem Set",
      name="1993 ACM Mid-Atlantic Regional Programming Contest", location="Virginia Tech, Blacksburg, VA",
      site="us-blacksburg-virginia-tech"),
    S("mausa-1994", "JJJ_0005", "1-18", [("1", "Testing for Concavity"), ("2", "Majors"), ("3", "QuiltLang"),
      ("4", "Postfix Expressions"), ("5", "Handwriting Recognition"), ("6", "Acronyms"), ("7", "Rescue Vehicles"),
      ("8", "Beware of Falling Rocks")], "ACM Regional Programming Contest, Mid-Atlantic Region, October 1994"),
    S("seerc-1994", "JJJ_0011", "1-10", [("A", "Logic Simulator"), ("B", "Knight's Path"), ("C", "Perfect Squares"),
      ("D", "Morse Message Decoding"), ("E", "Nodes and wires"), ("F", "PERMALEX")],
      "ACM Eastern European Regional Programming Contest, Bucharest, Romania, October 21, 1994", date="1994-10-21",
      setnote="the six problems were also the ETH-internal contest of 5 November 1994 (scan JJJ_0013), and three "
              "of them appear in North American regionals too: Permalex (Southeast 1991), Knight's Path and Nodes "
              "and Wires (Pacific, November 1994)"),
    S("ncna-1976", "UU_0001", "1-4", [("1", "Freight"), ("2", "Bingo"), ("3", "Bridge Deals"),
      ("4", "Surveying Lots")],
      "Second Annual ACM North Central Regional Programming Contest, University of Missouri - Rolla, April 17th, "
      "1976", extra="the lower half of the fourth page is problem 4 of the 1978 contest; the scan's fifth page is "
      "Rolla's own team selection contest of 1976 and is not filed",
      new=dict(season=1977, name="Second Annual ACM North Central Regional Programming Contest", date="1976-04-17",
               location="University of Missouri - Rolla", site="us-rolla-umr", parent=None, first=True,
               next="ncna-1977")),
    S("ncna-1977", "VV_0001", "1", [("1", "Problem One", UNTITLED), ("2", "Problem Two", UNTITLED),
      ("4", "Problem Four", UNTITLED)],
      "Third Annual North Central Regional Programming Contest, Washington University, April 9, 1977",
      complete=False, extra="one page with problems One, Two and Four; problem Three is not on it",
      new=dict(season=1978, name="Third Annual North Central Regional Programming Contest", date="1977-04-09",
               location="Washington University, St. Louis", site="us-st-louis", parent=None, after="ncna-1976",
               next="ncna-1978")),
    S("ncna-1978", "WW_0001", "1-2", [("1", "Number Crosses"), ("2", "Unusual Canceling"),
      ("3", "Insipid Integers"), ("4", "Alphabetize Numbers")],
      "5th North Central Regional Programming Contest - 1978", complete=False, addpage=("UU_0001", "4"),
      extra="problems 1 to 3 on two pages, and problem 4 on the lower half of a third page whose upper half is "
            "problem Four of the 1976 contest (scan UU_0001); whether the set had more problems is not known",
      new=dict(season=1979, name="5th North Central Regional Programming Contest", parent="wf-1979",
               pnote="parent wf-1979: the Finals that followed 1978; the contest's day is not known, so the "
                     "season is taken from the year", after="ncna-1977", next="ncna-1980")),
]
SCUSA91 = dict(scan="GGG_0002", pages="1-6", label="2", name="Español",
               head="1991 ACM South Central Region Scholastic Programming Contest, Texas A&M University")
WHY = ("the Bills Archive's problem-set scans may go into the problem archive and their problems into the "
       "catalogue (Fredrik, 2026-12-12: 'Yes. please!')")


def container(scan):
    return f"1505_Bin3_Container{scan}"


def set_doc(e):
    repo = f"icpc-problem-archive/{e['repo']}" if e.get("repo") else SO
    held = (f"statement held in {repo}/statements/{e['sid']}.pdf" if e.get("repo")
            else f"statement held as {SO}/{e['sid']}.pdf")
    why = [f"labels and titles read from a scan in Bill Poucher's papers (ICPC history project, "
           f"sources/bills-archive/lidia-bin-scans/{container(e['scan'])}, pages {e['pages']}), headed: "
           f"{e['head']} {MARK}"]
    for k in ("doubt", "numbered", "setnote"):
        if e.get(k):
            why.append(e[k])
    why.append(f"{held}; {WHY}")
    extra = {"repo": repo}
    if e.get("complete") is False:
        extra["complete"] = False
    return make_set(e["sid"], e["sid"], e["problems"], why, **extra)


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    touched, log = set(), []
    for e in SPEC:
        sid = e["sid"]
        ser = sid.rsplit("-", 1)[0]
        doc = series[ser]
        c = next((x for x in doc["contests"] if x["id"] == sid), None)
        line = (f"problem set: a scan in Bill Poucher's papers ({container(e['scan'])}), headed '{e['head']}'"
                + (f"; {e['doubt']}" if e.get("doubt") else "") + f" {MARK}")
        if c is None:
            n = e["new"]
            c = {"id": sid, "season": n["season"], "cms_ids": []}
            for k in ("name", "date", "location"):
                if n.get(k):
                    c[k] = n[k]
            if n.get("site"):
                c["sites"] = [{"location": n["site"]}]
            if n.get("parent"):
                c["parent"] = n["parent"]
            c["next"] = n["next"]
            c["provenance"] = [f"ran: its problem set is held, {line[13:]}"]
            if "parent" in n and n["parent"] is None:
                c["provenance"].append(
                    "parent not entered: a spring contest from before the regionals fed a national final in a "
                    "fixed way; which Finals, if any, its winner went to has not been researched. The season is "
                    "the one the series' naming gives the year in the id")
            if n.get("pnote"):
                c["provenance"].append(n["pnote"])
            c["problems"] = {"set": sid}
            if n.get("first"):
                doc["contests"].insert(0, reorder(c))
            else:
                at = next(i for i, x in enumerate(doc["contests"]) if x["id"] == n["after"])
                doc["contests"][at]["next"] = sid
                doc["contests"].insert(at + 1, reorder(c))
            log.append("+" + sid)
            touched.add(ser)
            continue
        if any(MARK in p for p in c.get("provenance") or []):
            continue
        c["problems"] = {"set": sid}
        if e.get("name") and not c.get("name"):
            c["name"] = e["name"]
        facts = []
        if e.get("date") and c.get("date") != e["date"]:
            facts.append(f"date {e['date']}" + (f", was {c['date']}" if c.get("date") else "") + ": the day printed on the set")
            c["date"] = e["date"]
        if e.get("location") and not c.get("location"):
            c["location"] = e["location"]
            c["sites"] = [{"location": e["site"]}]
            facts.append("place: as printed on the set")
        c.setdefault("provenance", []).append(line)
        if facts:
            c["provenance"].append("; ".join(facts) + f" {MARK}")
        doc["contests"][doc["contests"].index(c)] = reorder(c)
        log.append(sid)
        touched.add(ser)

    sets = {}
    for e in SPEC:
        p = ROOT / "problemsets" / f"{e['sid']}.yaml"
        new = set_doc(e)
        if p.exists():
            old = yaml.safe_load(p.read_text())
            if any(MARK in x for x in old.get("provenance") or []):
                continue
            new["provenance"] = (old.get("provenance") or []) + new["provenance"] + [
                f"was: count {old.get('count')}, no names; corrected to the document {MARK}"]
        sets[p] = new
    # scusa-1991: the scan has the problem the set lacked
    p91 = ROOT / "problemsets" / "scusa-1991.yaml"
    s91 = yaml.safe_load(p91.read_text())
    if not any(MARK in x for x in s91.get("provenance") or []):
        row = {"id": pid("scusa-1991", SCUSA91["label"], SCUSA91["name"]), "name": SCUSA91["name"]}
        s91["problems"].insert(1, row)
        letters = s91["contests"][0]["letters"]
        letters[SCUSA91["label"]] = row["id"]
        s91["contests"][0]["letters"] = dict(sorted(letters.items()))
        s91["count"] = len(s91["problems"])
        s91.pop("complete", None)
        s91.setdefault("provenance", []).append(
            f"problem 2, 'Español', added and the set complete at six: the whole hand-out is a scan in Bill "
            f"Poucher's papers ({container(SCUSA91['scan'])}), headed '{SCUSA91['head']}', now "
            f"icpc-problem-archive/scusa-1991/statements/scusa-1991.pdf {MARK}")
        sets[p91] = s91
    print(len(log), "contests:", ", ".join(log), "|", len(sets), "sets")
    if not write:
        return 0
    for p, d in sets.items():
        p.write_text(dump_set(d))
    for ser in sorted(touched):
        dump_series(ser, series[ser], TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
