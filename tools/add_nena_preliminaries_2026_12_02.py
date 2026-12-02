#!/usr/bin/env python3
"""The preliminaries of the Northeast North America regional, 1998 to 2007 (ruling of 2026-12-02).

43 contests, read from copies we hold (reports/nena-preliminaries-2026-12-02.md): the regional's
standings pages on icpc.baylor.edu (2000 to 2007) list each preliminary with its teams, and the
regional's own site names the preliminaries of 1998 and 1999. Series by line of descent; the RPI
"Central" preliminary of 1998 gets a series of its own. The RIT preliminary's problem sets move from
the regional to nena-west. Run once from the contests repo root.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series, normalise_contest  # noqa: E402

TOOL = "add_nena_preliminaries_2026_12_02.py"
BAYLOR = {   # season start -> (address as the regional cites it, time)
    2000: ("http://icpc.baylor.edu/past/icpc2001/regionals/ViewRegionalStandings.asp?ContestID=439", "20011222222939"),
    2001: ("http://icpc.baylor.edu/past/icpc2002/regionals/ViewRegionalStandings.asp?ContestID=504", "20020701110157"),
    2002: ("http://icpc.baylor.edu/past/icpc2003/regionals/Reports/icpc.baylor.edu/icpc/regionals/ViewRegionalStandings00fd.html?ContestID=572", "20060115021848"),
    2003: ("http://icpc.baylor.edu/icpc/regionals/ViewRegionalStandings.asp?ContestID=646", "20071012205913"),
    2004: ("http://icpc.baylor.edu/icpc/regionals/ViewRegionalStandings.asp?ContestID=688", "20071012162900"),
    2005: ("http://icpc.baylor.edu/icpc/regionals/ViewRegionalStandings.asp?ContestID=722", "20090103065030"),
    2006: ("http://icpc.baylor.edu/icpc/regionals/ViewRegionalStandings.asp?ContestID=764", "20071011185717"),
    2007: ("http://icpc.baylor.edu/icpc/regionals/ViewRegionalStandings.asp?ContestID=847", "20080915032317"),
}
LINE = {   # series -> (the name the regional's site of 1998 to 2004 used, a remark on the names)
    "nena-west": ("Western", ""),
    "nena-central": ("Eastern", "the regional called this preliminary 'Eastern' (WPI to 2000, Western New England College from 2001); "
                                "it is the line the catalogue has as nena-central from 2008"),
    "nena-east": ("Boston", "the regional called this preliminary 'Boston' (BOSPRE); it is the line the catalogue has as nena-east from 2008"),
    "nena-atlantic": ("Atlantic", ""),
    "nena-north": ("Northern", ""),
    "nena-rpi": ("Central", "the 'Central Preliminary' at RPI ran in 1998 only (the regional's dates page of 1999 says 'none'); it is not the "
                            "line that became nena-central"),
}
# (series, year, date, host as text, location node, heading of the section on the Baylor page, teams, standings?)
ROWS = [
    ("nena-west", 1998, "1998-10-10", "Rochester Institute of Technology", "us-rochester-rit", None, None, False),
    ("nena-central", 1998, "1998-10-17", "Worcester Polytechnic Institute", "us-worcester-polytechnic-institute", None, None, False),
    ("nena-atlantic", 1998, "1998-10-16", "Saint Mary's University, Halifax", "ca-halifax", None, None, False),
    ("nena-rpi", 1998, "1998-10-10", "Rensselaer Polytechnic Institute, Troy, NY", "us-troy-rpi", None, None, False),
    ("nena-west", 1999, None, "Rochester Institute of Technology", "us-rochester-rit", None, None, False),
    ("nena-central", 1999, None, "Worcester Polytechnic Institute", "us-worcester-polytechnic-institute", None, None, False),
    ("nena-atlantic", 1999, None, "Memorial University of Newfoundland", "ca-st-johns-memorial-newfoundland", None, None, False),
    ("nena-west", 2000, "2000-10-21", "Rochester Institute of Technology", "us-rochester-rit", "Rochester Institute of Technology", 15, False),
    ("nena-central", 2000, "2000-10-21", "Worcester Polytechnic Institute", "us-worcester-polytechnic-institute", "Worcester Polytechnic Institute", 24, False),
    ("nena-east", 2000, "2000-10-21", "Harvard University", "us-cambridge-harvard", "Harvard University", 10, False),
    ("nena-atlantic", 2000, "2000-10-20", "Dalhousie University", "ca-halifax-dalhousie", "Dalhousie University", 21, False),
    ("nena-west", 2001, "2001-10-20", "SUNY Oswego", "us-oswego-suny", "SUNY-Oswego", 15, False),
    ("nena-central", 2001, "2001-10-13", "Western New England College", "us-springfield-ma-western-new-england", "Western New England College", 18, False),
    ("nena-east", 2001, "2001-10-13", "Boston (distributed)", "us-boston-bospre", "Boston (distributed)", 13, False),
    ("nena-atlantic", 2001, "2001-10-19", "St. Francis Xavier University", "ca-antigonish", "St. Francis Xavier", 16, False),
    ("nena-west", 2002, "2002-10-12", "SUNY Oswego", "us-oswego-suny", "SUNY-Oswego", 12, False),
    ("nena-central", 2002, "2002-10-19", "Western New England College", "us-springfield-ma-western-new-england", "Western New England College", 14, False),
    ("nena-east", 2002, "2002-10-26", "Boston (distributed)", "us-boston-bospre", "Boston (distributed)", 16, False),
    ("nena-atlantic", 2002, "2002-10-18", "Mount Allison University", "ca-sackville-mount-allison", "Mount Allison University", 16, False),
    ("nena-west", 2003, "2003-10-18", "Rochester Institute of Technology", "us-rochester-rit", "Rochester Institute of Technology", 16, False),
    ("nena-central", 2003, "2003-10-25", "Western New England College", "us-springfield-ma-western-new-england", "Western New England College", 14, False),
    ("nena-east", 2003, "2003-10-25", "Boston (distributed)", "us-boston-bospre", "Boston (distributed)", 18, False),
    ("nena-atlantic", 2003, "2003-10-17", "University of Prince Edward Island", "ca-charlottetown-prince-edward-island", "University of Prince Edward Island", 18, False),
    ("nena-west", 2004, "2004-10-09", "SUNY Oswego", "us-oswego-suny", "SUNY-Oswego", 8, True),
    ("nena-central", 2004, "2004-10-30", "Western New England College", "us-springfield-ma-western-new-england", "Western New England College", 17, False),
    ("nena-east", 2004, "2004-10-23", "Boston (distributed)", "us-boston-bospre", "Boston (distributed)", 17, False),
    ("nena-atlantic", 2004, "2004-10-15", "University of New Brunswick-Saint John", "ca-saint-john-new-brunswick", "University of New Brunswick-Saint John", 22, True),
    ("nena-north", 2004, "2004-10-23", "McGill University", "ca-montreal-mcgill", "McGill", 5, True),
    ("nena-west", 2005, "2005-10-29", "SUNY Oswego", "us-oswego-suny", "SUNY-Oswego", 14, True),
    ("nena-central", 2005, "2005-10-29", "Western New England College", "us-springfield-ma-western-new-england", "Western New England College", 19, True),
    ("nena-east", 2005, "2005-10-22", "Boston (distributed)", "us-boston-bospre", "Boston (distributed)", 15, True),
    ("nena-atlantic", 2005, "2005-10-21", "Acadia University", "ca-wolfville-acadia", "Acadia University", 20, True),
    ("nena-north", 2005, "2005-10-22", "McGill University", "ca-montreal-mcgill", "McGill University", 8, True),
    ("nena-west", 2006, "2006-10-14", "SUNY Oswego", "us-oswego-suny", "Western Preliminary (Oswego)", 12, True),
    ("nena-central", 2006, "2006-10-14", "Western New England College", "us-springfield-ma-western-new-england", "Northeast Preliminary (WNEC)", 13, True),
    ("nena-east", 2006, "2006-10-14", "Fitchburg State College", "us-fitchburg-state-college", "Eastern Preliminary (Fitchburg)", 18, True),
    ("nena-atlantic", 2006, "2006-10-13", "Cape Breton University", "ca-sydney-cape-breton", "Atlantic Preliminary (Cape Breton)", 18, True),
    ("nena-north", 2006, "2006-10-21", "McGill University", "ca-montreal-mcgill", "Northern Preliminary (McGill)", 14, True),
    ("nena-west", 2007, "2007-10-06", "SUNY Oswego", "us-oswego-suny", "SUNY-Oswego", 16, True),
    ("nena-central", 2007, "2007-10-20", "Western New England College", "us-springfield-ma-western-new-england", "Western New England College", 18, True),
    ("nena-east", 2007, "2007-10-13", "Boston (distributed)", "us-boston-bospre", "Boston (distributed)", 18, True),
    ("nena-atlantic", 2007, "2007-10-12", "University of New Brunswick", "ca-fredericton-new-brunswick", "University of New Brunswick", 21, True),
    ("nena-north", 2007, "2007-10-13", "McGill University", "ca-montreal-mcgill", "McGill University", 8, True),
]
SITE = "http://cs.wsc.ma.edu/acm/"
LARRY = "http://cs.wsc.ma.edu/~larry/acm/"
# result pages of single preliminaries on the regional's own site: (series, year) -> (address, time, roles, scope)
PAGES = {
    ("nena-west", 2000): (SITE + "western_prelim_results.html", "20010517033223", ["scoreboard"], None),
    ("nena-east", 2001): (SITE + "boston_prelim_results.html", "20020107180112", ["scoreboard"], None),
    ("nena-central", 2001): (SITE + "eastern_prelim_results.html", "20020221175829", ["scoreboard"], None),
    ("nena-atlantic", 2001): (SITE + "nova_scotia_prelim_results.html", "20020223103507", ["rankings"], "the three winning teams"),
    ("nena-east", 2002): (LARRY + "boston_prelim_results.html", "20021210003232", ["scoreboard"], None),
    ("nena-central", 2002): (LARRY + "eastern_prelim_results.html", "20021210000947", ["scoreboard"], None),
    ("nena-atlantic", 2002): (LARRY + "nova_scotia_prelim_results.html", "20021210000219", ["rankings"], "the winning teams"),
    ("nena-west", 2003): (LARRY + "western_prelim_results.html", "20040219033222", ["scoreboard"], None),
    ("nena-central", 2003): (LARRY + "eastern_prelim_results.html", "20040207010649", ["scoreboard"], None),
}
SETS = {   # the RIT preliminary's problem sets, as the regional's later site lists them
    ("nena-west", 1998): "https://www.cs.rit.edu/~icpc/questions/RIT_1998.pdf",
    ("nena-west", 1999): "https://www.cs.rit.edu/~icpc/questions/RIT_1999.pdf",
    ("nena-west", 2000): "https://www.cs.rit.edu/~icpc/questions/RIT_2000.pdf",
    ("nena-west", 2003): "https://www.cs.rit.edu/~icpc/questions/RIT_2003.pdf",
}
EARLY = {
    1998: "host and date from the regional's rules page of the 1998-99 season (cs.wsc.ma.edu/acm/rules.html, snapshot of 1999-04-22): a "
          "'two-tier format, with a 4-site Preliminary Round Competition', where 'each Preliminary Round competition represents a different "
          "competition with different problem sets and judges'; no results of it are held",
    1999: "known from the regional's sites page (cs.wsc.ma.edu/acm/sites.html, updated February 2000) and the final's results page ('ALL of the "
          "teams listed here were winners in preliminary contests'); no date and no results of it are held",
}


def main() -> int:
    ser = load_series()
    if "nena-rpi" not in ser:
        ser["nena-rpi"] = {"series": {"id": "nena-rpi", "name": "Northeast North America Central Preliminary (RPI)", "tier": "subregional",
                                      "region": "North America", "naming": "season-start"}, "contests": []}
    new_ids = []
    for sid, year, date, host, node, heading, teams, full in ROWS:
        doc = ser[sid]
        cid = f"{sid}-{year}"
        assert all(c["id"] != cid for c in doc["contests"]), cid
        label, remark = LINE[sid]
        if sid == "nena-atlantic" and year <= 2001:
            label = "Northeastern"
        c = {"id": cid, "season": year + 1, "name": f"{year} Northeast North America {label} Preliminary"}
        if date:
            c["date"] = date
        c["location"] = host
        c["sites"] = [{"location": node}]
        c["parent"] = f"nena-{year}"
        srcs, prov = [], []
        if heading:
            url, ts = BAYLOR[year]
            srcs.append({"url": url, "roles": ["standings" if full else "rankings"], "scope": f"Preliminary Site: {heading}", "as_of": ts})
            prov.append(f"date, host and results from the regional's standings page on icpc.baylor.edu, section 'Preliminary Site: {heading}': "
                        f"{teams} teams, " + ("ranked with problems solved and time" if full else "ranked, no scores"))
        else:
            prov.append(EARLY[year])
        if (sid, year) == ("nena-atlantic", 1999):
            prov.append("host from Science Atlantic's own list of its programming competitions ('1999 MUN'); the regional's sites page names "
                        "Dalhousie University, its organiser's institution")
        if (sid, year) in PAGES:
            url, ts, roles, scope = PAGES[(sid, year)]
            s = {"url": url, "roles": roles, "as_of": ts}
            if scope:
                s["scope"] = scope
            srcs.append(s)
        if (sid, year) in SETS:
            srcs.append({"url": SETS[(sid, year)], "roles": ["problemset"], "contains": ["statement"]})
            prov.append("problem set: the regional's later site lists it as the RIT preliminary's set of this year (cs.rit.edu/~icpc/prob.html)")
        if remark:
            prov.append(remark)
        prov.append("entered 2026-12-02 (ruling on the preliminaries of the Northeast North America regional before 2008; "
                    "reports/nena-preliminaries-2026-12-02.md)")
        if srcs:
            c["sources"] = srcs
        c["provenance"] = prov
        doc["contests"].append(c)
        new_ids.append(cid)
    for sid in LINE:
        cs = sorted(ser[sid]["contests"], key=lambda x: int(x["id"].rsplit("-", 1)[1]))
        for a, b in zip(cs, cs[1:]):
            if a["id"] in new_ids:
                a["next"] = b["id"]
        ser[sid]["contests"] = [normalise_contest(c) if c["id"] in new_ids else c for c in cs]
        dump_series(sid, ser[sid], TOOL)
    # the RIT sets leave the regional
    moved = {"nena-1998": [SETS[("nena-west", 1998)], SETS[("nena-west", 1999)]], "nena-1999": [SETS[("nena-west", 1999)]],
             "nena-2000": [SETS[("nena-west", 2000)]]}
    n = 0
    for c in ser["nena"]["contests"]:
        if c["id"] in moved:
            keep = [s for s in c["sources"] if s["url"] not in moved[c["id"]]]
            n += len(c["sources"]) - len(keep)
            c["sources"] = keep
            c.setdefault("provenance", []).append(
                "the RIT preliminary's problem set that was filed here is a source of nena-west now (ruling of 2026-12-02: a round's "
                "problems belong to the round's own contest)")
    dump_series("nena", ser["nena"], TOOL)
    p = ROOT / "data" / "removed-sources.json"
    d = json.loads(p.read_text())
    for cid, urls in moved.items():
        d.setdefault(cid, [])
        d[cid] += [u for u in urls if u not in d[cid]]
    p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(new_ids)} contests entered; {n} problem-set sources moved off the regional")
    return 0


if __name__ == "__main__":
    sys.exit(main())
