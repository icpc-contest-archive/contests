#!/usr/bin/env python3
"""Place the contests whose place exists only as free text (Fredrik, 2026-12-11): 143 contests that ran have a
free-text `location` and no placed site. Those whose text names real places get them as sites; the rest are listed
in the report with the reason.

Each row below was read against the contest's `location` text, its sites on record and, where the text was
ambiguous or in conflict, the contest's own sources (the copies in ../archive). The operations:
  add   the place the text names becomes a physical site (appended; nothing on record corresponds to it); an
        optional third field is the site's name, kept when it says more than the node's name;
  set   the unplaced site on record with that name (no location, no type) is placed at the node; its name is
        dropped unless the fourth field says to keep it (a CMS label that says more than the node's name).
A multi-site text gives one site per named place, at the most specific node known (institution, else city). Sites
on record are never removed, administrative and online entries never touched, the free-text `location` is left
as it is. New institutions go under the city they are in (new cities carry their GeoNames id). Each placed contest
gets one provenance line saying the place was read from the catalogue's own location text. Not placed, in the
report with the reason: placeholders that name no place, CMS bookkeeping labels, online contests, croatia-2021 to
2025 (online or at the universities: not known), and what a look into the sources did not confirm. Idempotent.

Usage: python3 tools/place_from_text_2026_12_11.py [--write]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import Dumper, dump_series, load_locations, load_series  # noqa: E402

TOOL = "place_from_text_2026_12_11.py"
DAY = "2026-12-11"
REPORT = ROOT / "reports" / "place-from-text-2026-12-11.md"

NEW = [  # (id, name, type, parent, geonameid, aliases)
    ("ca-antigonish-stfx", "St. Francis Xavier University", "institution", "ca-antigonish", None,
     ["Saint Francis Xavier University", "StFX"]),
    ("ca-halifax-saint-marys", "Saint Mary's University", "institution", "ca-halifax", None, None),
    ("hu-budapest-elte", "Eötvös Loránd University", "institution", "hu-budapest", None, ["ELTE", "ELTE Faculty of Informatics"]),
    ("us-bourbonnais", "Bourbonnais", "city", "us-il", 4885342, None),
    ("us-bourbonnais-olivet-nazarene", "Olivet Nazarene University", "institution", "us-bourbonnais", None, ["Olivet Nazarene"]),
    ("us-carbondale", "Carbondale", "city", "us-il", 4235193, None),
    ("us-carbondale-siu", "Southern Illinois University Carbondale", "institution", "us-carbondale", None, None),
    ("us-cedar-rapids", "Cedar Rapids", "city", "us-ia", 4850751, None),
    ("us-cedar-rapids-coe", "Coe College", "institution", "us-cedar-rapids", None, None),
    ("us-denver-ucd", "University of Colorado Denver", "institution", "us-denver", None, ["University of Colorado at Denver"]),
    ("us-durango", "Durango", "city", "us-co", 5420241, None),
    ("us-durango-fort-lewis", "Fort Lewis College", "institution", "us-durango", None, None),
    ("us-iowa-city", "Iowa City", "city", "us-ia", 4862034, None),
    ("us-iowa-city-uiowa", "University of Iowa", "institution", "us-iowa-city", None, None),
    ("us-patchogue-st-josephs", "St. Joseph's College", "institution", "us-patchogue", None, None),
    ("us-point-lookout", "Point Lookout", "city", "us-mo", 4404079, None),
    ("us-point-lookout-ozarks", "College of the Ozarks", "institution", "us-point-lookout", None, ["School of the Ozarks"]),
    ("us-villanova", "Villanova", "city", "us-pa", 5217246, None),
    ("us-villanova-university", "Villanova University", "institution", "us-villanova", None, None),
]
ALIASES = {  # other spellings seen in the texts, each unique across the tree
    "au-melbourne-rmit": ["Royal Melbourne Institute of Technology"],
    "ca-calgary-university": ["U. of Calgary"],
    "nz-auckland-aut": ["Auckland Institute of Technology"],
    "us-fargo-ndsu": ["North Dakota State"],
    "us-lincoln-unl": ["University of Nebraska - Lincoln"],
    "us-maryville-northwest-missouri": ["Northwest Missouri State"],
    "us-murray-state-university": ["Murray State"],
    "us-potsdam-clarkson": ["Clarkson"],
    "us-rapid-city-south-dakota-mines": ["South Dakota School of Mines & Technology"],
    "us-searcy-harding": ["Harding"],
    "us-shippensburg-university": ["Shippensburg State"],
    "us-waco-baylor": ["Baylor"],
    "us-winona-state-university": ["Winona State"],
}

A = lambda *nodes: [("add", n) for n in nodes]  # noqa: E731
SUSU, TTU, BAYLOR, CSUN = "ru-chelyabinsk-susu", "us-lubbock-ttu", "us-waco-baylor", "us-northridge-csun"
SE4 = A("se-linkoping", "se-lund", "se-stockholm", "se-umea")
USENET_1994 = "the post 'Re: ACM contest finals list' to comp.org.acm, 7 Jan 1995 (news:3en647$mi8@play.cs.columbia.edu)"

# contest: (operations, note for the provenance line and the report (None: the text alone))
PLACE = {
    "croatia-2026": (A("hr-zagreb-university", "hr-rijeka-university"), None),
    "ecna-1992": (A("us-portsmouth-shawnee-state"), None),
    "erc-1986": (A("gb-london"), "the city only; no venue named"),
    "gny-1992": (A("us-the-bronx-manhattan"), "Riverdale is in the Bronx"),
    "gny-1993": (A("us-the-bronx-manhattan"), "Riverdale is in the Bronx"),
    "gny-2008": ([("set", "St. Joseph's College", "us-patchogue-st-josephs")],
                 "the campus from the contest's own site, http://acmgnyr.org/year2008/: 'St. Joseph's College, Patchogue, NY'"),
    "hungary-2026": (A("hu-budapest-elte"), None),
    "korea-2000": ([("set", "Seoul-Taejon", "kr-daejeon-kaist", True)],
                   "the contest's call for participation (http://cs.kaist.ac.kr/~acmicpc/, our website copy): '5-6 November 2000, "
                   "Korea Advanced Institute of Science and Technology, Taejon, South Korea'; 'Seoul-Taejon' is the CMS's name of the site"),
    "mausa-1992": (A("us-gettysburg-college", "us-grantham-messiah", "us-norfolk-odu", "us-camden-rutgers", "us-newark-de-delaware",
                     "us-college-park-umd", "us-blacksburg-virginia-tech"), None),
    "mausa-1994": (A("us-norfolk-odu", "us-blacksburg-virginia-tech", "us-villanova-university", "us-shippensburg-university"), None),
    "mcpc-1992": (A("us-urbana-uiuc", "us-chicago-uic", "us-kansas-city-missouri", "us-murfreesboro-middle-tennessee",
                    "us-searcy-harding", "us-springfield-smsu"), None),
    "mcpc-1994": (A("us-point-lookout-ozarks", "us-maryville-northwest-missouri", "us-urbana-uiuc", "us-bourbonnais-olivet-nazarene",
                    "us-searcy-harding", "us-murray-state-university", "us-carbondale-siu", "us-kansas-city-missouri"),
                  "which University of Illinois and which Southern Illinois from the text's source, " + USENET_1994 + ": 'University of "
                  "Illinois (Urbana, IL)', 'Southern Illinois University (Carbondale, IL)'; it gives the School of the Ozarks at Branson "
                  "and Olivet Nazarene at Kankakee, whose campuses are in Point Lookout and Bourbonnais"),
    "ncna-1994": (A("us-cedar-rapids-coe", "us-vermillion-south-dakota", "us-lincoln-unl")
                  + [("add", "us-kenosha-wisconsin", "University of Wisconsin - Parkside")]
                  + A("us-winona-state-university", "us-sault-ste-marie-lssu", "us-iowa-city-uiowa", "us-northfield-carleton",
                      "us-fargo-ndsu", "us-oskaloosa-william-penn", "us-appleton-lawrence", "us-rapid-city-south-dakota-mines",
                      "us-manhattan-ks-kansas-state"),
                  "the cities as in the text's source, " + USENET_1994 + ", which gives each site's address"),
    "nena-1992": (A("us-springfield-ma-western-new-england"), None),
    "nena-1994": (A("us-oswego-suny"), "SUNY Oswego only (MIT News of 1994-12-07 has the regional in Oswego); the text's other site, "
                  "'Westfield State College/Western New England College', is one planned site under two institutions' names and is not placed"),
    "nena-atlantic-2010": ([("set", "Saint Mary's University", "ca-halifax-saint-marys")], None),
    "nena-atlantic-2011": ([("set", "Saint Francis Xavier University", "ca-antigonish-stfx")],
                           "the site on record ('Saint Francis Xavier University'), not the text's 'Saint Mary's University', which is "
                           "the CMS's leftover of the 2010 edition: Science Atlantic's page of the contest has 'ACM ICPC Preliminary Round "
                           "October 14, 2011 – St. Francis Xavier University', local organizers from StFX (our website copy of "
                           "scienceatlantic.ca)"),
    "nena-north-2011": ([("set", "Clarkson", "us-potsdam-clarkson")], None),
    "nena-north-2012": ([("set", "Clarkson", "us-potsdam-clarkson")], None),
    "nena-north-2013": ([("set", "Clarkson", "us-potsdam-clarkson")], None),
    "nordic-2002": (SE4, "the four Swedish cities the text names, no venue named; the sites in Norway and Denmark are not in the text"),
    "nordic-2003": (SE4, "the four Swedish cities the text names, no venue named; the sites in Norway and Denmark are not in the text"),
    "north-russia-2007": (A("ru-saint-petersburg"), "the city only; no venue named"),
    "pacnw-1992": (A("us-chico-california", "us-bellingham-wwu"), None),
    "poland-2018": (A("pl-wroc-aw"), "the city only; no venue named"),
    "rmc-1989": (A("us-colorado-springs-uccs", "us-ogden-weber-state", "ca-calgary-university"), None),
    "rmc-1994": (A("ca-saskatoon-saskatchewan", "us-denver-ucd", "us-durango-fort-lewis"), None),
    "scusa-1988": (A(BAYLOR), "the text is the 1988 contest's note (11 Nov 1988)"),
    "scusa-1989": (A("us-tulsa"), "the city only; the SCR conference's venue is not named"),
    "scusa-1992": (A("us-college-station-tamu"), None),
    "scusa-1994": (A(TTU), None),
    "scusa-1995": (A(TTU), "the text alone; no source on record names the site"),
    "scusa-1996": (A(BAYLOR), "Sam Houston State's news of 5 Nov 1996 has 'the South Central Regional Computer Programming Contest held at "
                   "Baylor University' (https://todayatsam.shsu.edu/T@S/1996/computerwin.html)"),
    "scusa-1997": (A(BAYLOR), "the text alone; no source on record names the site"),
    "seerc-1992": (A("bg-varna"), "the city only; no venue named"),
    "seusa-1989": (A("us-miami-fiu"), None),
    "seusa-1992": (A("us-jacksonville-unf"), None),
    "shanghai-1996": (A("cn-shanghai-university"), None),
    "socal-1979": (A(CSUN), None),
    "socal-1980": (A(CSUN), None),
    "socal-1992": (A("us-san-diego-sdsu"), None),
    "socal-1993": (A("us-san-luis-obispo-cal-poly"), None),
    "south-pacific-1992": (A("nz-auckland-aut", "au-bundoora-pit"), None),
    "south-pacific-1993": (A("au-perth", "au-melbourne-rmit", "au-gold-coast-bond"), "Perth at city level: its site is not named"),
    "swerc-1994": (A("ch-zurich-eth"), None),
    "taiwan-2016": ([("set", "Asia Chung-Li On Site Regional Contest", "tw-taoyuan", True)],
                    "the text is 'xxxx'; the place is in the site's name, 'Asia Chung-Li On Site Regional Contest': Chung-Li "
                    "(Zhongli) is a district of Taoyuan City (GeoNames has the district as an administrative division, not as a "
                    "populated place), so the site is at the city of Taoyuan. The contest's site (https://icpc2016.cse.yzu.edu.tw/) "
                    "says it was held 'by Yuan Ze University, Chung-Li, Taoyuan, Taiwan'; the university is not in the text or the "
                    "site's name and is not placed"),
    "urals-round-1-2002": (A(SUSU), None),
    "urals-round-1-2003": (A(SUSU), None),
    "urals-round-2-2002": (A(SUSU), None),
    "urals-round-2-2003": (A(SUSU), None),
}
BASIS = {"nena-atlantic-2011": "the name of the site on record", "taiwan-2016": "the name of the site on record"}

# not placed: group -> contests; NOTE adds what a look into the sources found
NOT = {
    "placeholders that name no place": (
        "mcpc-1993 mcpc-1995 mcpc-1996 mcpc-1997 ncna-1989 ncna-1992 ncna-1993 ncna-1995 ncna-1996 ncna-1997 pacnw-1995 rmc-1990 "
        "rmc-1996 rmc-1997 seusa-1988 socal-1981 socal-1982 socal-1983 socal-1984 socal-1985 socal-1986 socal-1987 socal-1988 "
        "socal-1995 socal-1996 socal-1997 taiwan-1994").split(),
    "CMS bookkeeping labels (region, championship and division names, codes)": (
        "acpc-2022 acpc-2023 acpc-2025 apc-2024 apc-2026 ethiopia-2016 ethiopia-2017 ethiopia-2018 ethiopia-2019 ivory-coast-2017 "
        "kanpur-2023 kanpur-2024 nadc-2021 nena-atlantic-2014 nena-central-2014 nena-central-2016 nena-north-2014 oman-capital-2025 "
        "oman-capital-2026 oman-coastline-2025 oman-coastline-2026 oman-midland-2025 oman-midland-2026 oman-oriental-2026 "
        "oman-southern-2025 poland-2016 poland-2017 senegal-2017 south-pacific-2008").split(),
    "online contests (nothing changed)": (
        "bapc-2020 brazil-2020 coimbatore-online-2005 gny-2020 gny-2021 hungary-2008 hungary-2010 hungary-2011 hungary-2012 "
        "hungary-2014 hungary-2015 hungary-2016 hungary-2017 hungary-2018 hungary-2019 kanpur-2020 kanpur-2021 nena-2020 nena-2021 "
        "vietnam-2021 vietnam-2022 vietnam-2023 vietnam-2024 vietnam-2025").split(),
    "croatia-2021 to 2025: online or at the universities is not known": (
        "croatia-2021 croatia-2022 croatia-2023 croatia-2024 croatia-2025").split(),
    "looked into, not confirmed or in conflict": (
        "nena-1997 nigeria-2020 nigeria-2021 scusa-1987 seusa-1993 seusa-1996 socal-1990 socal-1991").split(),
}
NOTE = {
    "mcpc-1993": "ACM's 1993-94 list says 'Satellite Sites TBA'; no source on record names them",
    "rmc-1990": "the problem set on record (mountain.txt) names no site",
    "nena-1997": "'run from' names the director's college, not the contest's site; the region's page on record (cs.wsc.ma.edu, "
                 "the 1998-99 copy) lists several contest sites and names none for 1997",
    "nigeria-2020": "'Nigiria' is at most the country; the CMS site is 'ncpc'; whether the contest (21 Jan 2021) ran on site or "
                    "online was not found (the standings on record and a web search say nothing about a venue)",
    "nigeria-2021": "'Nigiria' is at most the country; the CMS site is 'ncpc'; whether the contest ran on site or online was not "
                    "found (the standings on record and a web search say nothing about a venue)",
    "scusa-1987": "the text is the 1988 contest's note ('11 Nov 1988'); no source on record names the 1987 site (the Rice history "
                  "page lists Rice's placings only)",
    "seusa-1993": "CONFLICT: the text says 'Univ. of North Florida (UNF)', the contest's own scoreboard (news:2bv89p$7n6@"
                  "suntan.eng.usf.edu, posted from USF on 12 Nov 1993) is headed '1993 Southeast Regional … University of South "
                  "Florida'; the contest's notes already doubt UNF ('may be carried over from 1992'). Not placed here: the text was "
                  "corrected and the contest placed at the University of South Florida, Tampa, by tools/fix_places_2026_12_11.py",
    "seusa-1996": "the text 'UCF' is from the progress sheet, whose hosts for this series ran a year late in 1993, 1994 and 1995; "
                  "nothing on record or found by a web search names the 1996 site. Placed at first, taken back out the same day "
                  "(Fredrik, 2026-12-11; tools/fix_places_2026_12_11.py)",
    "socal-1990": "'(Pacific-southern slot)' marks a guess; the Daily Aztec items in the provenance are unread ('Unverified') "
                  "and a web search found nothing naming the 1990 site",
    "socal-1991": "'(Pacific-southern slot)' marks a guess; nothing on record or found by a web search names the 1991 site",
}
FLAGS = """\
- Placed on the text alone, with no source on record that names the site: scusa-1995 (Texas Tech), scusa-1997 (Baylor).
  The text of seusa-1993, of the same bare form, turned out wrong (see above), so these two are the weakest placements
  (kept: Fredrik, 2026-12-11); seusa-1996 (UCF), of the same kind and from a sheet that was a year late for its series,
  was taken back out. shanghai-1996 (Shanghai Univ.) has no source for the site either, but the editions of 1998 to 2001
  are at Shanghai University and its problem-set page was kept there.
- Many of the placed texts are the *planned* site of ACM's lists of 1992-93, 1993-94 and 1994-95 (the contests' own
  provenance says "the list gives what was planned, so the place is not confirmed"): ecna-1992, gny-1992, gny-1993, mausa-1992,
  mausa-1994, mcpc-1992, mcpc-1994, ncna-1994, nena-1992, pacnw-1992, rmc-1994, scusa-1992, scusa-1994, seerc-1992, seusa-1992,
  socal-1992, socal-1993, south-pacific-1992, south-pacific-1993, swerc-1994.
- taiwan-2016: placed at the city (Taoyuan). Its site names the host, Yuan Ze University; an institution node for it and a
  re-pointing of the site is a follow-up if wanted.
- korea-2000 is at `kr-daejeon-kaist`; korea-2001 and korea-2002 sit at `kr-daejeon-kaist-taejon` ("KAIST-Taejon"), a
  duplicate node of the same institute.
- Existing nodes used as they are, whose parent city is wrong in the tree (not changed here): `us-newark-delaware`
  (University of Delaware, under Newark, New Jersey; it is in Newark, Delaware), `us-manhattan-kansas` (Kansas State
  University, under Manhattan, New York; it is in Manhattan, Kansas). `us-kenosha-wisconsin` is named "University of
  Wisconsin" and is UW-Parkside, so the ncna-1994 site keeps the name "University of Wisconsin - Parkside" (as ncna-1999
  does). Manhattan College has two nodes (`us-manhattan-college` under Manhattan, `us-the-bronx-manhattan` under The Bronx);
  the Bronx one is used, since the text says Riverdale.
- nena-atlantic-1998 and nena-atlantic-2001 are still at city level (Halifax, Antigonish) though their text names Saint
  Mary's and St. Francis Xavier, which now have nodes; they have placed sites, so they were not in this task's list.
"""


def put(c, key, value, after):
    """c[key] = value; a new key goes right after the first of `after` the entry has (in place)."""
    if key in c:
        c[key] = value
        return
    items = list(c.items())
    at = next((i + 1 for k in after for i, (kk, _) in enumerate(items) if kk == k), len(items))
    items.insert(at, (key, value))
    c.clear()
    c.update(items)


def apply(c, ops):
    """Apply the operations to contest c in place; the list of what changed."""
    if "sites" not in c:   # a new sites list goes after the free-text location, as elsewhere
        put(c, "sites", [], after=("location", "date"))
    sites = c["sites"]
    phys = lambda: [s for s in sites if not s.get("type")]  # noqa: E731
    done = []
    for op in ops:
        kind, node = op[0], (op[1] if op[0] == "add" else op[2])
        if kind == "add":
            name = op[2] if len(op) > 2 else None
            if node not in {s.get("location") for s in phys()}:
                sites.append({"location": node, **({"name": name} if name else {})})
                done.append(f"add {node}")
        elif kind == "set":
            name, keep = op[1], len(op) > 3 and op[3]
            hit = [s for s in phys() if not s.get("location") and s.get("name") == name]
            if not hit and node in {s.get("location") for s in phys()}:
                continue
            assert len(hit) == 1, (c["id"], op, sites)
            rest = {k: v for k, v in hit[0].items() if keep or k != "name"}
            hit[0].clear()
            hit[0].update({"location": node, **rest})   # key order location, name, date
            done.append(f"set {name!r} -> {node}")
        else:
            raise ValueError(op)
    if not sites:
        del c["sites"]
    return done


def nodes_of(ops):
    return [op[1] if op[0] == "add" else op[2] for op in ops]


def report(where, names) -> str:
    n_sites = sum(len(ops) for ops, _ in PLACE.values())
    n_not = sum(len(v) for v in NOT.values())
    out = [f"# Places from the catalogue's own location text ({DAY})", "",
           f"`tools/{TOOL}` went through the 143 contests that ran, have a free-text `location` and had no placed site. "
           f"**{len(PLACE)} contests placed, {n_sites} sites** ({sum(1 for o, _ in PLACE.values() for x in o if x[0] == 'set')} of "
           f"them unplaced entries already on record that got their location, the rest appended); **{n_not} not placed**. "
           f"{len(NEW)} nodes added to `locations.yaml` ({sum(1 for n in NEW if n[2] == 'city')} cities with their GeoNames id, "
           f"{sum(1 for n in NEW if n[2] == 'institution')} institutions), {sum(len(v) for v in ALIASES.values())} aliases added to "
           "existing nodes. The free-text `location` is unchanged everywhere; each placed contest has one provenance line.", "",
           "## Placed", "", "| contest | location text | sites | note |", "|---|---|---|---|"]
    esc = lambda s: str(s).replace("|", "\\|")  # noqa: E731
    for cid, (ops, note) in PLACE.items():
        text = where[cid][1].get("location") or ""
        ns = "; ".join(f"{names[n]} (`{n}`)" for n in nodes_of(ops))
        out.append(f"| {cid} | {esc(text)} | {esc(ns)} | {esc(note or '')} |")
    out += ["", "## Nodes added", "", "| id | name | type | parent | geonameid | aliases |", "|---|---|---|---|---|---|"]
    for nid, name, typ, parent, gid, aliases in NEW:
        out.append(f"| `{nid}` | {name} | {typ} | `{parent}` | {gid or ''} | {', '.join(aliases or [])} |")
    out += ["", "GeoNames ids were read from the GeoNames dump (cities500.txt and US.txt, downloaded 2026-12-11) by name and state.",
            "", "Aliases added to existing nodes: " + "; ".join(f"`{k}`: {', '.join(v)}" for k, v in ALIASES.items()) + ".", "",
            "## Not placed"]
    for group, ids in NOT.items():
        out += ["", f"### {group[0].upper() + group[1:]} ({len(ids)})", ""]
        for cid in ids:
            text = where[cid][1].get("location") or ""
            out.append(f"- {cid}: “{text}”" + (f" — {NOTE[cid]}" if cid in NOTE else ""))
    out += ["", "## To know", "", FLAGS.rstrip(), ""]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    held = [cid for ids in NOT.values() for cid in ids]
    assert len(held) == len(set(held)) and not set(PLACE) & set(held)
    LOC = load_locations()
    new_ids = {n[0] for n in NEW}
    for nid, _, typ, parent, gid, _ in NEW:
        assert parent in LOC or parent in new_ids, parent
        assert (typ == "city") == bool(gid), nid
    seen = {s.casefold(): n["id"] for n in LOC.values() for s in [n["name"]] + (n.get("aliases") or [])}
    for nid, extra in list(ALIASES.items()) + [(n[0], n[5] or []) for n in NEW]:
        assert nid in LOC or nid in new_ids, nid
        for x in extra:   # unique across the tree
            assert seen.get(x.casefold(), nid) == nid, (nid, x, seen.get(x.casefold()))
    names = {**{k: v["name"] for k, v in LOC.items()}, **{n[0]: n[1] for n in NEW}}
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    for cid in held:
        assert cid in where, cid
    done, touched = [], set()
    for cid, (ops, note) in PLACE.items():
        for n in nodes_of(ops):
            assert n in LOC or n in new_ids, (cid, n)
        sid, c = where[cid]
        text = c.get("location") or ""
        assert text, cid
        before = json.dumps(c, sort_keys=True, ensure_ascii=False)
        changed = apply(c, ops)
        placed = ", ".join(dict.fromkeys(names[n] for n in nodes_of(ops)))
        basis = BASIS.get(cid, "the catalogue's own location text") + (f" '{text}'" if len(text) <= 120 and cid not in BASIS else "")
        line = (f"site{'s' if len(ops) > 1 else ''} {placed}: read from {basis} (tools/{TOOL}, placed {DAY})"
                + (f"; {note}" if note else ""))
        if changed and line not in (c.get("provenance") or []):
            c.setdefault("provenance", []).append(line)
        if json.dumps(c, sort_keys=True, ensure_ascii=False) == before:
            continue
        touched.add(sid)
        done.append((cid, changed))
    new_nodes = [n for n in NEW if n[0] not in LOC]
    new_aliases = {k: [x for x in v if x not in (LOC[k].get("aliases") or [])] for k, v in ALIASES.items()}
    new_aliases = {k: v for k, v in new_aliases.items() if v}
    print(len(done), "contests placed now;", sum(len(ch) for _, ch in done), "sites;", len(PLACE), "in the table;", len(held),
          "not placed;", f"{len(touched)} series files;", len(new_nodes), "new nodes;", sum(map(len, new_aliases.values())), "new aliases")
    if not a.write:
        for cid, changed in done:
            print(" ", cid, "|", "; ".join(changed))
        for n in new_nodes:
            print("  new", n[0], "|", n[1], "|", n[3], "|", n[4] or "")
        for k, v in new_aliases.items():
            print("  alias", k, "|", ", ".join(v))
        return 0
    p = ROOT / "locations.yaml"
    text = p.read_text()
    hdr = "".join(l for l in text.splitlines(True) if l.startswith("#"))
    doc = yaml.safe_load(text)
    L = doc["locations"]
    ids = {n["id"] for n in L}
    for nid, name, typ, parent, gid, aliases in NEW:   # tree order: before the first later sibling, else after the parent's subtree
        if nid in ids:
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
        ids.add(nid)
    for nid, extra in ALIASES.items():
        n = next(n for n in L if n["id"] == nid)
        add = [x for x in extra if x not in (n.get("aliases") or [])]
        if add:
            n["aliases"] = (n.get("aliases") or []) + add
    new_text = hdr + yaml.dump(doc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100)
    if new_text != text:
        p.write_text(new_text)
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    rep = report(where, names)
    wrote_rep = not REPORT.exists() or REPORT.read_text() != rep
    if wrote_rep:
        REPORT.write_text(rep)
    print(f"written: {'locations.yaml, ' if new_text != text else ''}{len(touched)} series files"
          + (f", {REPORT.relative_to(ROOT)}" if wrote_rep else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
