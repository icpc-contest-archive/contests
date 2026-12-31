#!/usr/bin/env python3
"""Names and venues found in the ICPC history project's archive and in our own held copies (Fredrik, 2026-12-31: "Regarding names,
could you look if we have any info in the ICPC history project?").

Names are as the document prints them. Only documents of the contest itself, or a report of its own time, are used: not the titles of
the ETH problem set archive's index pages, nor the history project's own working titles. Names in another language than English are not
in this pass. H: a file under the history project's archive/sources/ (no public address); else the document is one of the contest's
sources here. A second run changes nothing.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line, put  # noqa: E402
from apply_facts_run8_2026_12_12 import insert_nodes  # noqa: E402
from catalogue import Dumper, dump_series, load_series  # noqa: E402

TOOL = Path(__file__).name
DAY = "2026-12-31"
H = "held by the ICPC history project as sources/"
B = H + "bills-archive/"
SCAN = B + "lidia-bin-scans/1505_Bin3_Container"
SET, SITE, BOARD = "the problem set", "the contest's website", "the contest's scoreboard"
KAR = "the problem set, as copied on karrels.org"

NAME = {
    "wf-1977": ("First Annual National ACM/UPE Student Programming Championship",
                f"Creative Computing, July/August 1977 ({H}papers/creative-computing-1977-acm-national.txt)"),
    "wf-1978": ("Second Annual National Association for Computing Machinery (ACM) Student Programming Contest",
                f"The Tech (MIT), 28 February 1978 ({H}early-newspaper-coverage/mit-the-tech/1978-02-28_v98-no6.md)"),
    "wf-1990": ("Fourteenth Annual ACM Scholastic Programming Contest Finals", f"CACM, February 1990 ({H}papers/cacm-1990-02-fts.md)"),
    "capital-1980": ("1980 ACM Capitol Region Programming Contest", f"a problem of the contest (the Bills Archive, {SCAN}YY_0001, page 17)"),
    "capital-1983": ("1983 ACM Capitol Region Scholastic Programming Contest",
                     f"Washington and Lee's yearbook of 1984 ({H}papers/calyxz1984wash-1984-01-fts.md)"),
    "ecna-1984": ("The 1984 ACM East Central Regional Scholastic Programming Contest",
                  f"a Western Michigan University thesis of 1987 on the contest's system ({H}papers/wmu-proctor-1987.txt)"),
    "ecna-1992": ("1992 ACM East Central Regional Programming Contest", f"the sample problems (the Bills Archive, {SCAN}HHH_0001)"),
    "ecna-1993": ("1993 East-Central Regionals of the ACM International Collegiate Programming Contest", SET),
    "ecna-1994": ("1994 East-Central Regionals of the ACM International Collegiate Programming Contest", KAR),
    "ecna-1995": ("1995 East-Central Regionals, ACM International Collegiate Programming Contest", KAR),
    "ecna-1996": ("ACM East Central Region 1996 Regional Programming Contest", KAR),
    "ecna-1997": ("ACM East Central Region 1997 Regional Programming Contest", KAR),
    "mcpc-1992": ("1992 ACM Mid-Central Regional Programming Contest", f"{SET} (the Bills Archive, {SCAN}HHH_0005)"),
    "mcpc-1994": ("1994 ACM Mid-Central Regional Programming Contest", f"{SET} (the Bills Archive, {SCAN}JJJ_0004)"),
    "mcpc-1995": ("ACM Mid-Central Region 1995 Regional Programming Contest", f"{SET} and {BOARD}"),
    "mausa-1995": ("ACM Mid-Atlantic Regional Programming Contest", "the contest's final results"),
    "mausa-1996": ("1996 ACM Mid Atlantic Regional Programming Contest", "the contest's final standings"),
    "ncna-1995": ("ACM North Central Regional Programming Contest 1995-96", SET),
    "ncna-1996": ("1996 ACM North Central Programming Contest", KAR),
    "ncna-1997": ("The 1997-98 North Central Regionals of The ACM International Collegiate Programming Contest", SET),
    "rmc-1990": ("1990 Mountain Region Programming Contest", SET),
    "scusa-1980": ("Twelfth Annual South Central Regional Programming Contest",
                   f"Comer, Wier and Rinewalt, SIGCSE 1983 ({H}papers/sigcse-1983-comer-wier-rinewalt-panel.md)"),
    "scusa-1988": ("21st Annual ACM South Central Region Scholastic Programming Contest",
                   f"the press release of 11 November 1988 (the Bills Archive, {SCAN}E_0010)"),
    "scusa-1989": ("1989 ACM South Central Region Scholastic Programming Contest", f"the contest's rules (the Bills Archive, {SCAN}E_0010)"),
    "scusa-1995": ("ACM South Central Regional Programming Contest 1995-96", SET),
    "scusa-1997": ("1997 ACM South Central USA Programming Contest", "a problem of the contest, as copied on users.cs.duke.edu"),
    "socal-1980": ("1980 ACM Southern California Regional Computer Programming Contest", f"{SET} (the Bills Archive, {SCAN}YY_0001)"),
    "socal-1988": ("1988-89 ACM Southern California Region Scholastic Programming Contest", f"CACM, March 1989 ({H}papers/cacm-1989-03-fts.md)"),
    "south-pacific-1991": ("South Pacific Contest, 1991", SET),
    "south-pacific-1992": ("South Pacific Contest, 1992", SET),
    "south-pacific-1993": ("South Pacific Contest, 1993", SET),
    "south-pacific-1994": ("South Pacific Regional Programming Competition", SET),
    "south-pacific-1995": ("South Pacific Programming Contest 1995", SET),
    "south-pacific-1996": ("1996 South Pacific Programming Competition", SET),
    "south-pacific-1997": ("1997 ACM South Pacific Regional Finals", SET),
    "neerc-1996": ("ACM NorthEastern European Regional Contest, 1996-97", f"{SITE} ({H}neerc/20030513091700_archive_96_about.htm)"),
    "neerc-1997": ("ACM Northeastern European Regional Contest, 1997-98", f"{SITE} ({H}neerc/20030514121819_archive_97_about.htm)"),
    "swerc-1994": ("1994-95 ACM International Collegiate Programming Contest, Southwestern European Regional Contest", "the call for participation"),
    "swerc-1995": ("ACM International Collegiate Programming Contest, Southwestern European Regional Contest", SET),
    "swerc-1996": ("1996-1997 ACM International Collegiate Programming Contest, Southwestern European Regional Contest", "the practice session's problem set"),
    "swerc-1997": ("ACM Southwestern European Programming Contest 1997", f"{SITE} ({H}contest-series/swerc/ulm-regionals-1997.html)"),
    "nwerc-1995": ("1995-96 ACM International Collegiate Programming Contest, European Division, Northwestern European Regional Contest",
                   "the call for participation"),
    "nwerc-1996": ("North Western European Regional Collegiate Programming Contest 1996", SET),
    "nwerc-1997": ("ACM's North Western European Regional Collegiate Programming Contest", SET),
    "central-america-1997": ("The 1997 ACM Central America Programming Contest", "the ICPC's results, as copied on icpccaribe.org"),
    "bapc-2005": ("Benelux Algorithm Programming Contest 2005", SITE),
    "bapc-prelims-2009": ("BAPC 2009 Preliminaries", SET),
    "ctuo-1995": ("CTU Open Contest 1995", "the contest's results page"),
    **{f"ctuo-{y}": (f"CTU Open Contest {y}", "the contest's pages on contest.felk.cvut.cz") for y in range(1997, 2007)},
    "hungary-2024": ("ICPC Hungary 2024", BOARD), "hungary-2025": ("ICPC Hungary 2025", SET), "hungary-2026": ("ICPC Hungary 2026", BOARD),
    "hong-kong-chapter-1996": ("The Sixth ACM Hong Kong Chapter Scholastic Programming Contest",
                               f"the team registration form ({H}contest-series/hong-kong-chapter/, registration.ps)"),
}
NEW = [
    ("us-detroit-plaza-hotel", "Detroit Plaza Hotel", "institution", "us-detroit", None, None),
    ("us-philadelphia-franklin-plaza", "Franklin Plaza Hotel", "institution", "us-philadelphia", None, None),
    ("us-atlanta-westin-peachtree", "Westin Peachtree Plaza", "institution", "us-atlanta", None, None),
    ("us-louisville-commonwealth-convention", "Commonwealth Convention Center", "institution", "us-louisville", None, None),
    ("us-washington-sheraton", "Sheraton Washington Hotel", "institution", "us-washington", None, None),
    ("us-phoenix-civic-plaza", "Phoenix Civic Plaza", "institution", "us-phoenix", None, None),
    ("us-san-jose-mcenery", "San Jose McEnery Convention Center", "institution", "us-san-jose", None, None),
    ("us-san-antonio-palacio-del-rio", "Hilton Palacio del Rio", "institution", "us-san-antonio", None, None),
]
VENUE = {
    "wf-1978": ("us-detroit", "us-detroit-plaza-hotel", f"The Tech (MIT), 28 February 1978 ({H}early-newspaper-coverage/mit-the-tech/1978-02-28_v98-no6.md)"),
    "wf-1984": ("us-philadelphia", "us-philadelphia-franklin-plaza", "the proceedings of CSC '84, General information (https://doi.org/10.1145/800014.808135)"),
    "wf-1988": ("us-atlanta", "us-atlanta-westin-peachtree", f"the press release of 24 February 1988 ({H}furon-documents/1988-finals-press-release.pdf)"),
    "wf-1989": ("us-louisville", "us-louisville-commonwealth-convention",
                f"the press release ({H}furon-documents/1989-finals-press-release.pdf) and Bill Poucher's report of 1989"),
    "wf-1990": ("us-washington", "us-washington-sheraton",
                f"HQ's announcement: the Cotillion Room of the Sheraton Washington Hotel ({B}finals-archive-1989-1999/originals/Contest Finals 1977-1990.txt)"),
    "wf-1994": ("us-phoenix", "us-phoenix-civic-plaza", f"the letter to the finalists: Phoenix Room, Phoenix Civic Plaza ({B}wf1994/1994 Contest Home/Finalist Letter.txt)"),
    "wf-1997": ("us-san-jose", "us-san-jose-mcenery", f"the Finals rules ({H}acm-org-contest/19961221081610_contest_finals97_finalsrules.html)"),
    "wf-2006": ("us-san-antonio", "us-san-antonio-palacio-del-rio", f"the Finals rules ({B}rules/2004-2006/12-Rules-Finals-2006.txt)"),
}


def main() -> int:
    series = load_series()
    by = {c["id"]: (sid, c) for sid, d in series.items() for c in d["contests"]}
    p = ROOT / "locations.yaml"
    text = p.read_text()
    doc = yaml.safe_load(text)
    if insert_nodes(doc["locations"], NEW):
        hdr = "".join(x for x in text.splitlines(True) if x.startswith("#"))
        p.write_text(hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    names = {n["id"]: n["name"] for n in doc["locations"]}
    touched = set()
    for cid, (name, src) in NAME.items():
        sid, c = by[cid]
        if not c.get("name"):
            put(c, "name", name)
            add_line(c, f"name read from {src} ({DAY})")
            touched.add(sid)
        assert c["name"] == name, (cid, c["name"])
    for cid, (city, node, src) in VENUE.items():
        sid, c = by[cid]
        s, = c["sites"]
        if s["location"] == city:
            s["location"] = node
            add_line(c, f"venue {names[node]}: read from {src} ({DAY})")
            touched.add(sid)
        assert s["location"] == node, cid
    sid, c = by["scusa-1980"]
    if not c.get("date"):
        put(c, "date", "1981-01-24")
        add_line(c, f"date 1981-01-24 read from the SIGCSE 1983 panel paper, which dates the Twelfth Annual contest ({DAY})")
        touched.add(sid)
    sid, c = by["scusa-1988"]
    if not c.get("sites"):
        put(c, "sites", [{"location": "us-waco-baylor"}])
        add_line(c, f"place Baylor University, the host, read from the press release of 11 November 1988 ({DAY})")
        touched.add(sid)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    print(len(NAME), "names,", len(VENUE), "venues;", len(touched), "series written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
