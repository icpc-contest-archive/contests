#!/usr/bin/env python3
"""Open issues of the Hong Kong chapter series (Fredrik, 2026-12-12: "Can we do the open issues next").

The chapter's own pages, read in the Wayback Machine in Fredrik's browser on 2026-12-12:
- its Scholastic Programming Contest page at the Chinese University (snapshot of 2002, still showing the 1999 contest):
  the 1999 contest's day, place and first three, and the 1998 contest's day, host, size and winner;
- the 1998 problem set (PostScript) it links, now held in icpc-problem-archive/hong-kong-chapter-1998;
- the 1997 contest page and Contestant Guide at the University of Hong Kong;
- the pages of 2017, 2019 and 2023.
The parent lists were read through: every parent's results name at least one Hong Kong university by its full name.

Idempotent. Usage: python3 tools/apply_followups_2026_12_12e.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import make_set, reorder  # noqa: E402
from catalogue import Dumper, add_source, dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_followups_2026_12_12e.py"
DAY = "2026-12-12"
SPC = "http://www.cs.cuhk.edu.hk/~acm-hk/activity/pc/spc/index.html"
PC99 = "http://www.cs.cuhk.edu.hk/~acm-hk/activity/pc/index.html"
SPC98 = "http://www.comp.hkbu.edu.hk/~jamesk/spc/spc98.ps"
GUIDE97 = "http://www.cs.hku.hk/~kao/spc/regulation.html"
PAGE97 = "http://www.cs.hku.hk/~kao/spc/prog_con.html"
P2017, P2019, P2023 = ("http://acmhk.cs.cityu.edu.hk/contest/2017", "http://acmhk.cs.cityu.edu.hk/contest/2019",
                       "http://acmhk.cse.cuhk.edu.hk/contest/2023/")
READ = f"read in the Wayback Machine, {DAY}"
NODE = ("hk-hong-kong-cityu", "City University of Hong Kong")
SET98 = make_set("hong-kong-chapter-1998", "hong-kong-chapter-1998", [
    ("1", "Quick Exponentiation"), ("2", "CPU Scheduling"), ("3", "Good Explanation"), ("4", "Tiling"),
    ("5", "Cryptanalysis"), ("6", "Elevator Scheduling")],
    [f"numbers and titles read from the PostScript problem set the chapter's contest page links as 'contest 98'' "
     f"({SPC98}, Wayback 20050517203735), held in icpc-problem-archive/hong-kong-chapter-1998; the file itself does "
     f"not name the contest ({TOOL})"],
    repo="icpc-problem-archive/hong-kong-chapter-1998")


def e1997(c):
    c["name"] = "ACM Hong Kong Scholastic Programming Contest 1997"
    add_source(c, PAGE97, "web", as_of="19970521160432")
    add_source(c, GUIDE97, "report", as_of="19970522204914")
    return f"the chapter's contest page and its 'Contestant Guide for the ACM Hong Kong Scholastic Programming Contest 1997' ({GUIDE97}, {READ}); neither gives the day or the host"


def e1998(c):
    c["name"] = "Seventh Scholastic Programming Contest"
    c["provenance"] = [p for p in c["provenance"] if "address was not kept" not in p]
    add_source(c, SPC, "report", as_of="20020907025750")
    add_source(c, SPC98, "problemset", as_of="20050517203735", contains=["statement"])
    c["problems"] = {"set": "hong-kong-chapter-1998"}
    return ("date, host, size and winner: the chapter's contest page of the following year says the Seventh Scholastic "
            "Programming Contest was held on 27 June 1998 at the Hong Kong Baptist University, with 13 teams from seven "
            f"universities in Hong Kong and Macao, and that a City University team won ({SPC}, snapshot of 2002, {READ}); "
            f"it links the 1998 problem set ({SPC98})")


def e1999(c):
    c.update(name="1999 Scholastic Programming Contest", date="1999-06-19", location="City University of Hong Kong",
             sites=[{"location": "hk-hong-kong-cityu"}])
    add_source(c, PC99, "web", as_of="19991130085828")
    add_source(c, SPC, "winners", as_of="20020907025750", scope="top 3")
    c["notes"] = ("champion: The Chinese University of Hong Kong (Department of Computer Science); second: Hong Kong "
                  "University of Science and Technology; third: The Chinese University of Hong Kong (Department of "
                  "Information Engineering)")
    c["provenance"] = [p for p in c["provenance"] if p != "date and host are not known"]
    return (f"date and place: the chapter's contest page has the contest on 19 June 1999 at the City University of Hong "
            f"Kong, 2:45 to 6:15 pm ({PC99}, snapshot of 1999-11-30, {READ}); the first three are on its Scholastic "
            f"Programming Contest page ({SPC}, snapshot of 2002)")


def e2017(c):
    c["name"] = "ACM-HK Programming Contest 2017"
    add_source(c, P2017, "web", as_of="20220624192253")
    return f"the chapter's page of the contest ({P2017}, snapshot of 2022, {READ}); day and host not read from it"


def e2019(c):
    c.update(name="The 29th Annual ACM-HK Programming Contest", date="2019-06-22",
             location="Hong Kong University of Science and Technology", sites=[{"location": "hk-hong-kong-hkust"}])
    add_source(c, P2019, "web", as_of="20200718014614")
    c["provenance"] = [p for p in c["provenance"] if p != "date and host are not known"]
    return ("date and place: the chapter's page announces the 29th Annual ACM-HK Programming Contest for Saturday 22 June "
            f"2019 at the Hong Kong University of Science and Technology ({P2019}, snapshot of 2020, {READ}); written "
            "before the contest, so the day and the place are the planned ones and not confirmed")


def e2023(c):
    c.update(name="ACM-HK Programming Contest 2023", date="2023-06-10", location="The Chinese University of Hong Kong",
             sites=[{"location": "hk-hong-kong-cuhk"}])
    add_source(c, P2023, "web", as_of="20240707050534")
    c["provenance"] = [p for p in c["provenance"] if p != "date and host are not known"]
    return ("date and place: the chapter's page of the contest has 'Date: 10 June 2022 (Saturday)', Ho Sin-Hang "
            f"Engineering Building, The Chinese University of Hong Kong ({P2023}, snapshot of 2024, {READ}). 10 June was "
            "a Saturday in 2023, not in 2022, and the page is the 2023 contest's with its final standings, so 2023-06-10 "
            "is entered; the page also links a picture of the final standings, the awards and a problem analysis, not "
            "yet sources")


EDITS = {1997: e1997, 1998: e1998, 1999: e1999, 2017: e2017, 2019: e2019, 2023: e2023}
MARK = f"({TOOL})"


def main() -> int:
    write = "--write" in sys.argv
    series = load_series()
    hk = series["hong-kong-chapter"]
    log = []
    for i, c in enumerate(hk["contests"]):
        y = int(c["id"][-4:])
        if y in EDITS and not any(MARK in p for p in c.get("provenance") or []):
            line = EDITS[y](c)
            c["provenance"].append(f"{line} {MARK}")
            hk["contests"][i] = reorder(c)
            log.append(c["id"])
    lp = ROOT / "locations.yaml"
    text = lp.read_text()
    ldoc = yaml.safe_load(text)
    L = ldoc["locations"]
    need_node = NODE[0] not in {n["id"] for n in L}
    sp = ROOT / "problemsets" / "hong-kong-chapter-1998.yaml"
    print(len(log), "contests:", ", ".join(log), "| node" if need_node else "", "| set" if not sp.exists() else "")
    if not write:
        return 0
    if need_node:
        sib = [i for i, n in enumerate(L) if n.get("parent") == "hk-hong-kong"]
        at = next((i for i in sib if L[i]["id"] > NODE[0]), sib[-1] + 1)
        L.insert(at, {"id": NODE[0], "name": NODE[1], "type": "institution", "parent": "hk-hong-kong"})
        hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
        lp.write_text(hdr + yaml.dump(ldoc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
    if not sp.exists():
        sp.write_text(dump_set(SET98))
    if log:
        dump_series("hong-kong-chapter", hk, TOOL)
    print("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
