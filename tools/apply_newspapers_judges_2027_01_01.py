#!/usr/bin/env python3
"""Newspaper archives searched, and two judges' problem pages found (2027-01-01).

- The Battalion (newspaper.library.tamu.edu) and the Daily Nebraskan (nebnewspapers.unl.edu), searched in full text for 1968 to 1998:
  scusa-1977 (new: 'ninth annual Southwest Regional Programming Contest'), texas-1970 and texas-1972 (new, non-mainline beside texas-1971
  and 1974), texas-1974's articles, ncna-1979 (new), ncna-1980's western half, ncna-1982's second article, scusa-1992's day and place.
- socal-1982: UCLA's Daily Bruin says that UCLA won its regional (the ICPC history project's copy).
- putka-upm.acm.si: the statement of every problem of the Slovenian finals, in English too where there is one
  (data/putka-finals-2027-01-01.json; finals whose statement we hold are left out).
- olymp.krsu.kg: every problem set from 2005 to 2026, and the boards of the qualification rounds: three new ones (2019, 2022, 2026).
A second run changes nothing.
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

R = "read 2027-01-01"
BAT = "https://newspaper.library.tamu.edu/lccn/sn86088544/"
NEB = "https://nebnewspapers.unl.edu/lccn/sn96080312/"
UCLA = "https://archive.org/download/ucladailybruin91losa/page/n627.jpg"
KRSU = "https://olymp.krsu.kg/"
SC78 = {
    "id": "scusa-1977", "season": 1978, "name": "Ninth Annual Southwest Regional Programming Contest", "date": "1978-02-04",
    "location": "Texas A&M University, College Station, TX", "sites": [{"location": "us-college-station-tamu"}], "cms_ids": [],
    "parent": "wf-1978", "next": "scusa-1979",
    "sources": [{"url": BAT + "1978-02-06/ed-1/seq-1.pdf", "roles": ["winners", "report"], "scope": "division I: the one placed team; division II: top 4",
                 "note": "The Battalion, Monday 6 February 1978, page 1: Saturday's contest, 29 teams of 17 schools in two divisions. Division I: Abilene Christian, the "
                         f"only school to get an award. Division II: LeTourneau, Tulsa, East Texas, Baylor; {R}"}],
    "provenance": ["ran: The Battalion, 6 February 1978, page 1 (2027-01-01)",
                   "series: the ACM contest of Texas and its neighbours; the count fits scusa-1979, 'Eleventh Annual South Central Regional Programming Contest' (January 1980)",
                   "parent wf-1978: the Finals of 22 February 1978, 18 days later"],
    "notes": "held in the Remote Computing Center in the Sterling C. Evans Library"}
NC79 = {
    "id": "ncna-1979", "season": 1980, "cms_ids": [], "parent": "wf-1980", "next": "ncna-1980",
    "sources": [{"url": NEB + "1980-11-05/ed-1/seq-6.pdf", "roles": ["report"], "scope": "that it ran",
                 "note": f"Daily Nebraskan, 5 November 1980, page 6: in 1980 UNL hosted the western half 'for the second year in a row'; {R}"}],
    "provenance": [f"ran: {NEB}1980-11-05/ed-1/seq-6.pdf: UNL hosted the western half of the North Central regional in 1979 too (2027-01-01)"],
    "notes": "date and results not found"}
TX = {
    "texas-1970": ("texas-1971", {
        "id": "texas-1970", "name": "1st Annual Texas Computer Programming Championships", "date": "1970-05-02", "cms_ids": [],
        "sources": [{"url": BAT + "1970-05-06/ed-1/seq-7.pdf", "roles": ["winners", "report"], "scope": "top 4",
                     "note": f"The Battalion, 6 May 1970, page 7: Houston, Baylor, TCU, Texas A&M; 11 schools; {R}"},
                    {"url": BAT + "1970-04-30/ed-1/seq-1.pdf", "roles": ["report"],
                     "note": f"The Battalion, Thursday 30 April 1970, page 1: the contest will be held on Saturday, run by Upsilon Pi Epsilon and the student chapters of DPMA and ACM; {R}"}],
        "reason": "the first of the Texas championships at Texas A&M, from before the ICPC's first finals (1977), so outside the advancement hierarchy, as texas-1971 and texas-1974"}),
    "texas-1972": ("texas-1974", {
        "id": "texas-1972", "name": "3rd Annual Regional Programming Contest", "date": "1972-02-05", "cms_ids": [],
        "sources": [{"url": BAT + "1972-02-08/ed-1/seq-3.pdf", "roles": ["winners", "report"], "scope": "top 5",
                     "note": f"The Battalion, Tuesday 8 February 1972, page 3: Rice, SMU, UT Austin, Trinity, Texas A&M; 22 teams of 16 schools in Texas, Louisiana and Arkansas; held on Saturday; {R}"}],
        "reason": "'A&M's Regional Programming Contest', the third annual event, from before the ICPC's first finals (1977), so outside the advancement hierarchy, as texas-1971 and texas-1974"})}
TX74 = [{"url": BAT + "1974-04-05/ed-1/seq-4.pdf", "roles": ["report"],
         "note": f"The Battalion, Friday 5 April 1974, page 4: on Saturday Upsilon Pi Epsilon hosts 'the fifth Southwestern Regional Programming Contest'; {R}"},
        {"url": BAT + "1974-01-24/ed-1/seq-4.pdf", "roles": ["report"],
         "note": f"The Battalion, 24 January 1974, page 4: Texas A&M's own contest for the 'Southwest Regional Programming Contest'; {R}"}]
QUAL = [(2019, 2020, "ICPC Kyrgyzstan Regional 2019 Qualification", "2019-10-19", 243, "kyrgyzstan-2019"),
        (2022, 2023, "The 2022 ICPC Kyrgyzstan Qualification Round", "2022-10-15", 786, "kyrgyzstan-2022"),
        (2023, 0, "", "", 15966, ""), (2024, 0, "", "", 16212, ""), (2025, 0, "", "", 16404, ""),
        (2026, 2027, "The 2026 ICPC Kyrgyzstan Qualification Round", "2026-10-03", 16605, "kyrgyzstan-2026")]
CMS = {2019: 4208, 2022: 5579, 2026: 9805}   # out of the triage registry, as 2023 to 2025 were (2026-11-24)
SETS = {2005: 9, 2006: 26, 2007: 30, 2008: 39, 2009: 46, 2010: 52, 2011: 58, 2012: 62, 2013: 67, 2014: 78, 2015: 99, 2016: 118, 2017: 135, 2018: 177,
        2019: 245, 2020: 313, 2021: 522, 2022: 788, 2023: 15968, 2024: 16214, 2025: 16406, 2026: 16607}


def put(c: dict, s: dict, first: bool = False) -> None:
    src = c.setdefault("sources", [])
    if not any(x["url"] == s["url"] for x in src):
        src.insert(0 if first else len(src), dict(s))


def krsu_set(n: int) -> dict:
    return {"url": f"{KRSU}contest/{n}", "roles": ["problemset"], "contains": ["statement"],
            "note": f"the judge's page of the set; each statement is a file behind a button (HTML or PDF, Russian); {R}"}


def krsu_board(n: int) -> dict:
    return {"url": f"{KRSU}conteststandings/{n}", "roles": ["scoreboard"], "note": f"linked from {KRSU}regionals/icpccontests; {R}"}


def main() -> int:
    series = load_series()
    before = {k: json.dumps(d, default=str) for k, d in series.items()}
    where = {c["id"]: c for d in series.values() for c in d["contests"]}
    for sid, new, nxt in (("scusa", SC78, "scusa-1979"), ("ncna", NC79, "ncna-1980")):
        cs = series[sid]["contests"]
        if new["id"] not in where:
            i = next(i for i, c in enumerate(cs) if c["id"] == nxt)
            if i:
                cs[i - 1]["next"] = new["id"]
            cs.insert(i, json.loads(json.dumps(new)))
    c = where["ncna-1980"]
    put(c, {"url": NEB + "1980-11-05/ed-1/seq-6.pdf", "roles": ["winners", "report"], "scope": "western half: top 3",
            "note": "Daily Nebraskan, 5 November 1980, page 6: 'the University of Washington' (so printed; likely Washington University in St. Louis), South Dakota School of "
                    f"Mines, Kansas; 14 teams in the west, at UNL; the other half in Moline, Illinois; the top two of each go to the Finals; {R}"})
    put(where["ncna-1982"], {"url": NEB + "1983-02-11/ed-1/seq-9.pdf", "roles": ["winners", "report"], "scope": "top 2",
                             "note": "Daily Nebraskan, 11 February 1983, page 9: Washington University in St. Louis, then UNL, last October; 'the Central Region', about 45 "
                                     f"teams; {R}"})
    put(where["socal-1982"], {"url": UCLA, "roles": ["winners", "report"], "scope": "champion",
                              "note": "UCLA Daily Bruin, 9 March 1983, page 4, on the Finals: UCLA had won its regional (held by the ICPC history project as "
                                      f"sources/early-newspaper-coverage/ucla-daily-bruin/1983-03-09_p4_bruins-are-second-in-computer-contest.md); {R}"})
    c = where["scusa-1992"]
    if "unconfirmed" in c:
        del c["unconfirmed"]
        add_line(c, "date and place confirmed: The Battalion, Monday 16 November 1992, page 2, says that the contest was at Texas A&M on Saturday (2027-01-01)")
    for o in json.loads((ROOT / "data" / "putka-finals-2027-01-01.json").read_text()):
        c = where[f"slovenia-{o['year']}"]
        put(c, {"url": o["url"], "roles": ["problem"], "contains": ["statement"], "note": f"{o['name']}, in Slovenian, on the organisers' judge; {R}"})
        if "en" in o["langs"]:
            put(c, {"url": o["url"] + "lang/en/", "roles": ["problem"], "contains": ["statement"], "note": f"{o['name']}, in English, on the organisers' judge; {R}"})
    for y, n in SETS.items():
        put(where[f"kyrgyzstan-{y}"], krsu_set(n))
    put(where["kyrgyzstan-2026"], krsu_board(SETS[2026]))
    cs = series["kyrgyzstan-qualification"]["contests"]
    for y, season, name, date, n, parent in QUAL:
        cid = f"kyrgyzstan-qualification-{y}"
        if cid not in where:
            new = {"id": cid, "season": season, "name": name, "date": date, "cms_ids": [CMS[y]], "parent": parent, "sources": [krsu_board(n), krsu_set(n)],
                   "provenance": [f"ran: the judge's scoreboard, {KRSU}conteststandings/{n}; name and day from the same page (2027-01-01)",
                                  f"ICPC CMS record {CMS[y]}, in the triage registry as a preliminary until 2027-01-01"]}
            i = next((i for i, c in enumerate(cs) if c["id"] > cid), len(cs))
            if i:
                cs[i - 1]["next"] = cid
            if i < len(cs):
                keys = list(new)
                new = {k: v for k in keys for k, v in ([(k, new[k])] + ([("next", cs[i]["id"])] if k == "parent" else []))}
            cs.insert(i, new)
            where[cid] = new
        else:
            put(where[cid], krsu_board(n))
            put(where[cid], krsu_set(n))
    touched = [k for k, d in series.items() if json.dumps(d, default=str) != before[k]]
    for k in touched:
        dump_series(k, series[k], Path(__file__).name)
    f = ROOT / "registry" / "cms-triage.yaml"
    t = f.read_text()
    t2 = t
    for n in CMS.values():
        t2 = re.sub(rf"(?m)^- cms_id: {n}\n(?:  .*\n)+", "", t2)
    if t2 != t:
        f.write_text(t2)
    f = ROOT / "registry" / "non-mainline.yaml"
    t = t0 = f.read_text()
    for cid, (nxt, doc) in TX.items():
        if f"- id: {cid}\n" not in t:
            at = t.index(f"- id: {nxt}\n")
            t = t[:at] + yaml.safe_dump([doc], sort_keys=False, allow_unicode=True, width=108) + t[at:]
    at = t.index("- id: texas-1974\n")
    if "  sources: []\n" in t[at:at + 200]:
        block = "  sources:\n" + "".join("  " + x + "\n" for x in yaml.safe_dump(TX74, sort_keys=False, allow_unicode=True, width=106).rstrip().split("\n"))
        t = t[:at] + t[at:].replace("  sources: []\n", block, 1)
    if t != t0:
        yaml.safe_load(t)
        f.write_text(t)
    print(len(touched), "series files;", "registry changed" if t != t0 else "registry unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
