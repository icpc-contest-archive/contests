#!/usr/bin/env python3
"""Fredrik's rulings of 2027-01-01 on reports/held-sites-and-hunts-2027-01-01.md.

1. A university's own page that gives its team first place names the champion: a winners source ("yes").
   With them, held reports that name a winner: hungary-2005, ecna-1997, palestine-2018, hong-kong-chapter-2025, swiss-subregional-2025.
2. "yes, add all of them": scusa-1984, ncna-1975, bolivia-national-2007 and the Texas championship of 1971; the last goes into the
   non-mainline registry beside texas-1974 (ruling of 2026-12-09).
A second run changes nothing.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

UCF = "team-record-icpc"
RICE = "greiner/icpc.html"
SAY = "(ruling of 2027-01-01: a university's page that gives its own team first place names the champion)"
WIN = {  # contest: (part of the address, scope, why)
    **{f"seusa-{y}": (UCF, "champion, and UCF's other teams", f"UCF 1st {SAY}") for y in (1984, 1986, 1989, 1990, 1991, 1996, 1997)},
    **{f"scusa-{y}": (RICE, "champion, and Rice's other teams", f"Rice 1st {SAY}") for y in (1980, 1983, 1985, 1988)},
    "rmc-1997": ("cheng/icpc.html", "champion", f"the University of Alberta 1st {SAY}"),
    "palestine-2018": ("birzeit-teams-claim", "champion, 3rd to 6th and 9th", f"Birzeit University 1st {SAY}"),
    "hong-kong-chapter-2025": ("e-bulletin.um.edu.mo", "champion", f"an observer team of the University of Macau was awarded the championship {SAY}"),
    "hungary-2005": ("sg.hu/cikkek/40507", "top 3", "the news item names ELTE, BME and ELTE as the first three of 37 teams (2027-01-01)"),
    "ecna-1997": ("1997Nov10.010005", "1st, 3rd, 6th, 7th and 12th", "Toronto's post gives Waterloo's teams 1st and 3rd beside its own (2027-01-01)"),
    "swiss-subregional-2025": ("entry/148104", "the five winners, by Codeforces login", "the setters' post congratulates five winners (2027-01-01)"),
}
BO = "http://www.icpc-bolivia.edu.bo/"
BAT = "https://newspaper.library.tamu.edu/lccn/sn86088544/"
NEB = "https://nebnewspapers.unl.edu/lccn/sn96080312/1976-04-22/ed-1/seq-6.pdf"
HELD = "held in the website copy of bolivia-national-2009"
NEW = [  # (series, the contest it comes before, contest)
    ("scusa", "scusa-1985", {
        "id": "scusa-1984", "season": 1985, "name": "1984 ACM South Central Regional Scholastic Programming Competition", "date": "1984-11-16",
        "location": "Austin, TX", "sites": [{"location": "us-austin"}], "cms_ids": [], "parent": "wf-1985", "next": "scusa-1985",
        "sources": [
            {"url": BAT + "1984-11-19/ed-1/seq-4.pdf", "roles": ["winners", "report"], "scope": "top 4",
             "note": "The Battalion, 19 November 1984, page 4: Texas A&M, Texas Tech, UT Austin, UT San Antonio; 44 teams from 34 schools; read 2027-01-01"},
            {"url": BAT + "1984-11-21/ed-1/seq-5.pdf", "roles": ["winners", "report"], "scope": "champion, and Texas A&M's other team",
             "note": "The Battalion, 21 November 1984, page 5: the name, the day, Austin, Baylor University as host, two divisions; read 2027-01-01"}],
        "provenance": ["ran: two articles in The Battalion, 19 and 21 November 1984 (ruling of 2027-01-01)"],
        "notes": "hosted by Baylor University in Austin; the venue is not named"}),
    ("ncna", "ncna-1976", {
        "id": "ncna-1975", "season": 1976, "cms_ids": [], "next": "ncna-1976",
        "sources": [{"url": NEB, "roles": ["report"], "scope": "one team's placing",
                     "note": "Daily Nebraskan, 22 April 1976, page 6: two of Nebraska-Lincoln's team were on the team that was fifth in the regionals of the year before; read 2027-01-01"}],
        "provenance": [f"ran: {NEB} names the regionals of the year before; the contest of 17 April 1976 is headed 'Second Annual', so this is the first (ruling of 2027-01-01)",
                       "parent not entered: from before the first Finals in the catalogue, wf-1977"],
        "notes": "date, host and results not found"}),
    ("bolivia-national", "bolivia-national-2009", {
        "id": "bolivia-national-2007", "season": 2008, "name": "Competencia Sudamericana de Programación - Primera Fase Bolivia 2007",
        "date": "2007-09-29", "unconfirmed": ["date"], "location": "La Paz",
        "sites": [{"location": "bo-la-paz-mayor-san-andres", "name": "Universidad Mayor de San Andrés - CCBOL"},
                  {"location": "bo-la-paz-militar-ingenieria", "name": "Escuela Militar de Ingeniería"}],
        "cms_ids": [], "parent": "south-america-2007", "next": "bolivia-national-2009",
        "sources": [
            {"url": BO + "summary_General.html", "roles": ["scoreboard"], "as_of": "20090905202553",
             "note": f"'Resultado General Consolidado', the two sites together; {HELD} (2027-01-01)"},
            {"url": BO + "summary_UMSA.html", "roles": ["scoreboard"], "scope": "Universidad Mayor de San Andrés", "note": f"one site's scoreboard; {HELD} (2027-01-01)"},
            {"url": BO + "summary_EMI.html", "roles": ["scoreboard"], "scope": "Escuela Militar de Ingeniería", "note": f"one site's scoreboard; {HELD} (2027-01-01)"}],
        "provenance": ["ran: the consolidated scoreboard and those of two sites on the organisers' site (ruling of 2027-01-01)",
                       "date 2007-09-29: the scoreboards were last updated on Saturday 29 September 2007, 10:00 and 10:43 by a clock set to CEST; "
                       "by Bolivian time that is before dawn, so the contest may have been on the 28th"]}),
]
TEXAS = {
    "id": "texas-1971", "name": "2nd Annual Texas Computer Programming Championships", "date": "1971-04-17", "cms_ids": [],
    "sources": [{"url": BAT + "1971-04-22/ed-1/seq-5.pdf", "roles": ["winners", "report"], "scope": "top 4",
                 "note": "The Battalion, 22 April 1971, page 5: Rice, UT Austin, Texas A&M, Southwest Texas State; 20 teams from 14 colleges; read 2027-01-01"}],
    "reason": "a Texas championship from before the ICPC's first finals (1977), held at Texas A&M and run by its Upsilon Pi Epsilon chapter, so outside "
              "the advancement hierarchy, as texas-1974 (rulings of 2026-12-09 and 2027-01-01). The article of Thursday 22 April 1971 says 'weekend'; "
              "the Saturday before is taken as the day. The first championship was held there in 1970"}


def main() -> int:
    series = load_series()
    where = {c["id"]: (k, c) for k, d in series.items() for c in d["contests"]}
    touched, n, new = set(), 0, 0
    for cid, (part, scope, why) in WIN.items():
        k, c = where[cid]
        s = next(s for s in c["sources"] if part in s["url"])
        if "winners" in s["roles"]:
            continue
        s["roles"] = ["winners"] + list(s["roles"])
        keys = [x for x in s if x != "scope"]
        s2 = {}
        for x in keys:
            s2[x] = s[x]
            if x == "roles":
                s2["scope"] = scope
        s.clear()
        s.update(s2)
        add_line(c, f"{s['url']}: report -> winners ({scope}): {why}")
        touched.add(k)
        n += 1
    for k, before, c in NEW:
        cs = series[k]["contests"]
        if c["id"] in where:
            continue
        i = next(i for i, x in enumerate(cs) if x["id"] == before)
        if i and cs[i - 1].get("next") == before:
            cs[i - 1]["next"] = c["id"]
        cs.insert(i, c)
        touched.add(k)
        new += 1
    sa = where["south-america-south-2009"]
    if not any(s["url"] == BO + "summary.html" for s in sa[1]["sources"]):
        sa[1]["sources"].append({"url": BO + "summary.html", "roles": ["scoreboard"], "scope": "Bolivia", "as_of": "20091028070247",
                                 "note": f"'Latin America Programming Contest', last updated 24 October 2009, the contest day; {HELD} (2027-01-01)"})
        touched.add(sa[0])
        n += 1
    for k in sorted(touched):
        dump_series(k, series[k], Path(__file__).name)
    f = ROOT / "registry" / "non-mainline.yaml"
    t = f.read_text()
    if "- id: texas-1971\n" not in t:
        import yaml
        block = yaml.safe_dump([TEXAS], sort_keys=False, allow_unicode=True, width=108)
        at = t.index("- id: texas-1974\n")
        f.write_text(t[:at] + block + t[at:])
        new += 1
    print(n, "sources,", new, "contests,", len(touched), "series files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
