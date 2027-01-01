#!/usr/bin/env python3
"""Two hunts of 2027-01-01 (Fredrik: "start hunts 1 & 2 in subagents"): results for the Gran Premio de México rounds, the Dutch and the
Taiwanese championships, and for North American regionals before 2000; and the results and problem files that the websites we hold link
to but that are not held.

Read on the page: HUNT. Linked from a page we read, the file itself not seen: LINKED (noted "not read yet"). One university's own placings
are left out (ruling of 2026-12-05). A second run changes nothing.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

GP = "gran-premio-mexico-"
WP = "https://en.wikipedia.org/wiki/BAPC"
MCU = "https://codingcontest-mcu.blogspot.com/{}/?m=0"
HUNT, LINKED = [], []  # (contest, url, roles, scope, note, contains)


def add(to, cid, url, roles, scope, note, contains=None):
    to.append((cid, url, roles.split(","), scope, note, contains))


for year, url, rounds, more in [
    ("2015", "http://acm.iteso.mx/share/standings_20151019.pdf",
     {"round-1": "11 April", "premio-1": "9 May", "torneo-1": "22 August", "round-2": "12 September", "round-3": "26 September",
      "premio-2": "10 October", "round-4": "17 October"}, "the seven dates of 2015; its heading is garbled as text, so which columns are which "
     "date is to be checked by eye"),
    ("2016", "http://acm.iteso.mx/share/concentrado_gp2016_20161004.pdf",
     {"round-1": "9 April", "round-2": "30 April", "round-3": "10 September", "round-4": "1 October"}, "273 teams"),
    ("2017", "http://acm.iteso.mx/share/score_acumulado_2017_3_final_1.pdf",
     {"round-1": "1 April", "round-2": "29 April", "round-3": "9 September"}, "404 teams"),
    ("2018", "http://acm.iteso.mx/share/score_acumulado_tercera_fecha_3.pdf",
     {"round-1": "28 April", "round-2": "5 May", "round-3": "15 September"}, "393 teams"),
    ("2019", "http://acm.iteso.mx/share/gp2019_resultados_acumulados_tercera_fecha.pdf",
     {"round-1": "4 May", "round-2": "11 May", "round-3": "14 September"}, "382 teams"),
    ("2021", "https://acm.iteso.mx/share/gp2021_clasificados_preliminar.pdf",
     {"round-1": "28 August", "round-2": "25 September", "round-3": "30 October"}, "the preliminary list of qualified teams, about 225"),
    ("2022", "https://acm.iteso.mx/share/gp2022_03_resultados_acumulados.pdf",
     {"round-1": "14 May", "round-2": "September", "round-3": "8 October"}, "381 teams"),
    ("2023", "https://acm.iteso.mx/share/gp2023_0102_resultados_acumulados_04_1.pdf", {"round-1": "13 May", "round-2": "27 May"}, "400 teams"),
]:
    for r, day in rounds.items():
        add(HUNT, f"{GP}{r}-{year}", url, "standings", "qualified teams" if year == "2021" else None,
            f"the organisers' accumulated table of the year, with points, problems solved and time for each round; this round is the group of {day}; {more}")
for cid, gym in {"round-1-2022": 103708, "round-2-2022": 103940, "repechaje-2022": 104120, "round-1-2023": 104375, "round-2-2023": 104412,
                 "round-1-2024": 105164, "round-2-2024": 105216, "repechaje-2024": 105408, "round-1-2025": 105873, "round-3-2025": 106063,
                 "repechaje-2026": 106710}.items():
    add(HUNT, GP + cid, f"https://codeforces.com/gym/{gym}/standings", "scoreboard", None,
        "the organisers' gym: the teams of the contest are its 'ghost participants'; a row that is not a ghost is practice")
add(LINKED, GP + "round-2-2025", "https://codeforces.com/gym/105979/standings", "scoreboard", None,
    "the organisers' gym; it did not load on 2027-01-01, the gyms of the other rounds hold the contest's board as ghost participants")
for y, who in {"1991": "Patrick Min, Frank van der Neut and Rudy van Vliet (Leiden)", "1992": "Gerton Lunter and Marco Vervoort (Groningen and Amsterdam)",
               "1993": "Gert Beukema, Gerton Lunter and Marco Vervoort (Groningen and Amsterdam)",
               "1994": "Michel Oey, Edo Poll and Sjoerd Schreuder (Vrije Universiteit Amsterdam)", "1995": "m38c (Groningen)",
               "1998": "The Wizards of DOZ (Delft); the company team Quintiq beat all student teams", "2000": "Bug Fiction (Groningen)"}.items():
    add(HUNT, f"nkp-{y}", WP, "winners", "champion", f"the article's table of winners: {who}")
add(HUNT, "nkp-1998", "https://www.utoday.nl/news/41421/nk_programmeren", "report", None,
    "UT-Nieuws, 14 October 1998: a preview of the contest of Saturday 17 October at the Universiteit Twente")
add(HUNT, "nkp-1997", "https://www.computable.nl/1997/10/22/bolesian-wint-nk-programmeren/", "winners,report", "top 3",
    "Computable, 22 October 1997: the company team Bolesian, then Scratch (Groningen) and The Wizards of DOZ (Delft)")
add(HUNT, "nkp-2001", "https://delta.tudelft.nl/article/delftse-nerds-niet-nerd-genoeg", "report", None, "Delta, 10 October 2001, on the contest")
add(HUNT, "taiwan-ncpc-2011", "https://computerworld.netlify.app/2011/11/100", "rankings", "Group A (甲組)",
    "a blog's copy of the award list: 31 teams with place, school, coach and members")
add(HUNT, "taiwan-ncpc-2025", "https://ncpc.nsysu.edu.tw/static/file/62/1062/img/ScoreboardNCPC2025_FINAL-DOMjudge.pdf", "scoreboard", None,
    "'NCPC2025_FINAL final standings', updated 12 October 2025, about 126 teams")
D = "https://www.dropbox.com/s/"
for cid, url in {
    "preliminary-2015": D + "hdp6hqjls2p5sz4/104NCPC-Scoreboard.pdf?dl=0", "preliminary-2016": D + "72j1njuk9i6wq9q/Scoreboard.PDF?dl=0",
    "preliminary-2017": D + "eheg9f3c1gb94df/Scoreboard.pdf?dl=0", "preliminary-2018": D + "yxs7eshtol447ig/Scoreboard.pdf?dl=0",
    "preliminary-2019": D + "lzmfkgwd7uz3vbm/Scoreboard%20-%20DOMjudge.pdf?dl=0",
    "preliminary-2020": "https://drive.google.com/file/d/10PfCL3X-MDkJcrRGd-cpDDuKASkAZwrF/view?usp=sharing",
    "2015": D + "63ekkawrqm0cie2/104%20NCPC%20Final%20Scoreboard.pdf?dl=0", "2016": D + "0t8e5nhsqk70up8/NCPC%202016%20-%20Scoreboard.pdf?dl=0",
    "2017": "http://140.117.6.92/", "2018": "https://ncpc.ntnu.edu.tw/ncpc2018/sb/index.html",
    "2019": "https://ncpc.ntnu.edu.tw/ncpc2019/file/Scoreboard(official).pdf",
    "2020": "https://drive.google.com/file/d/1LjCm-0bdS60RvHxzjj_X2t3Xx5RWxOt0/view?usp=sharing"}.items():
    add(LINKED, f"taiwan-ncpc-{cid}", url, "scoreboard", None, f"'計分表' (scoreboard) of this round on {MCU.format(cid[-4:])}, Ming Chuan University's contest blog")
for cid in ("nena-atlantic-1998", "nena-atlantic-1999"):
    add(HUNT, cid, "https://scienceatlantic.ca/committees/compsci/icpc/", "winners", "top 3" if cid[-1] == "8" else "top 2",
        "the organisers' history page gives the day, the host and the first teams")
add(HUNT, "scusa-1992", "https://newspaper.library.tamu.edu/lccn/sn86088544/1992-11-16/ed-1/seq-2.pdf", "winners", "the two winning teams, order not given",
    "The Battalion, 16 November 1992, page 2: Abilene Christian and Rice won at Texas A&M on Saturday")
add(HUNT, "scusa-1996", "https://todayatsam.shsu.edu/T@S/1996/computerwin.html", "winners", "top 3",
    "Sam Houston State University news, 5 November 1996: Texas Tech, UT Arlington, Sam Houston State, with problems solved; over 70 teams at Baylor")
add(HUNT, "ncna-1976", "https://nebnewspapers.unl.edu/lccn/sn96080312/1976-04-22/ed-1/seq-6.pdf", "winners", "top 3, 5th and 16th",
    "Daily Nebraskan, 22 April 1976, page 6: Nebraska-Lincoln, South Dakota School of Mines, Purdue Calumet")
add(HUNT, "ncna-1994", "https://i.cs.hku.hk/~kao/spc/inter_comp.html", "winners", "top 3",
    "University of Nebraska-Lincoln's team history, season 1994-95: Macalester, Nebraska-Lincoln, Coe")

# linked from the websites we hold
L = "linked from {}"
for cid, url, roles, scope, src, contains in [
    ("nena-west-2008", "http://www.cs.oswego.edu/~mohammad/scoreboard08_FINAL.htm", "scoreboard", None, "the contest's page as 'Final Standings Fall 2008 Contest'", None),
    ("naq-2012", "https://icpc-qual-12.contest.scrool.se/standings/", "scoreboard", None, "the contest's page as the final standings", None),
    ("thailand-national-2024", "https://icpc-chula.github.io/scoreboard-archive/2024", "scoreboard", None, "the contest's site as 'Scoreboard'", None),
    ("hungary-2016", "https://acm.ngg.hu/v.html", "scoreboard", None, "the organisers' notice of 25 October 2016 as the results", None),
    ("hungary-2012", "http://uhunt.felix-halim.net/vcontest/52399f60586abdf49a9566acaddd2935", "scoreboard", None,
     "http://people.inf.elte.hu/bzsr/acm/ beside the problems of 2012 as 'eredmény' (result)", None),
    ("hungary-2013", "http://uhunt.felix-halim.net/vcontest/96abdb9798d5213e0916d688a46bd6fe", "scoreboard", None,
     "http://people.inf.elte.hu/bzsr/acm/ beside the problems of 2013 as 'eredmény' (result)", None),
    ("colombia-maraton-2006", "http://acis.org.co/index.php?id=824", "standings", None, "ACIS's page of earlier contests as 'Clasificación', 23 September 2006", None),
    ("colombia-maraton-2005", "http://acis.org.co/index.php?id=533", "standings", None, "ACIS's page of earlier contests as 'Clasificación general', 24 September 2005", None),
    ("hong-kong-chapter-2003", "http://www4.comp.polyu.edu.hk/~acm-hk/activity/pc/cpc2003/acmresult.doc", "standings", None, "the contest's page as 'contest results'", None),
    ("hong-kong-chapter-2005", "http://www.cs.hku.hk/~clyip/ACM/2005/PressRelease-20050714.html", "report", None, "the contest's page as 'contest results'", None),
    ("hong-kong-chapter-2023", "http://acmhk.cse.cuhk.edu.hk/contest/2023/Scoreboard-ACMHK2023.png", "scoreboard", None, "the contest's page as 'Final Standings'", None),
    ("bapc-prelims-2010", "http://www.inter-actief.utwente.nl/tkp/score/", "scoreboard", "Twente (TKP)", "2010.bapc.eu's news of the preliminaries", None),
    ("bapc-prelims-2010", "http://judge.a-eskwadraat.nl/public/", "scoreboard", "Utrecht (UKP)", "2010.bapc.eu's news of the preliminaries", None),
    ("bapc-prelims-2010", "http://ekpserver.gepwnage.nl/public/", "scoreboard", "Eindhoven (EKP)", "2010.bapc.eu's news of the preliminaries", None),
    ("bapc-prelims-2010", "http://ch.tudelft.nl/chipcie/score/", "scoreboard", "Delft (DKP)", "2010.bapc.eu's news of the preliminaries", None),
    ("bapc-prelims-2010", "http://www.deleidscheflesch.nl/lkp/public", "scoreboard", "Leiden (LKP)", "2010.bapc.eu's news of the preliminaries", None),
    ("bapc-prelims-2011", "http://eapc.gewis.nl/scoreboard/", "scoreboard", "Eindhoven", "bapc.eu's news of 2 October 2011", None),
    ("bapc-prelims-2011", "http://judge.a-eskwadraat.nl/public/", "scoreboard", "Utrecht", "bapc.eu's news of 2 October 2011", None),
    ("bapc-prelims-2011", "http://groningen.bapc.gewis.nl/", "scoreboard", "Groningen", "bapc.eu's news of 2 October 2011", None),
    ("bapc-prelims-2011", "http://www.deleidscheflesch.nl/lkp/public/", "scoreboard", "Leiden", "bapc.eu's news of 2 October 2011", None),
    ("nwerc-2026", "https://2026.nwerc.eu/nwerc2026-problems.zip", "problemset", None, "the contest's home page as 'Problem packages'", ["statement", "data", "solutions", "package"]),
    ("nwerc-2026", "https://2026.nwerc.eu/nwerc2026-practice.zip", "problemset", "practice session", "the contest's home page as 'Problem packages'",
     ["statement", "data", "solutions", "package"]),
    ("nkp-2002", "http://www.nkp2002.nl/opgaven.ps", "problemset", None, "the contest's page 'Opgaven NKP2002'", ["statement"]),
    ("gwalior-pune-2018", "http://icpc-iiitm.com/docs/Problem.pdf", "problemset", None, "the contest's site as the problem statements", ["statement"]),
    ("kanpur-2021", "http://kanpur.indiaicpc.in/problems2021.pdf", "problemset", None, "the contest's site as 'Kanpur-Mathura Regional Contest Problems'", ["statement"]),
    ("pakistan-2022", "https://giki.edu.pk/wp-content/uploads/2023/03/ICPC_Feb2023.docx-Edited-P6.pdf", "problemset", None,
     "GIK Institute's ICPC page as the on-site contest's problems", ["statement"]),
    ("west-neerc-2016", "http://www.fpmi.bsu.by/ImgFpmi/Cache/56713.pdf", "problemset", None, "the faculty's page as 'the problem set 2016'", ["statement"]),
    ("mausa-2011", "http://midatl.radford.edu/docs/pastProblems/11contest/MidAtlantic2011.pdf", "problemset", None, "the contest's 2011 report as 'Problem Set'", ["statement"]),
    ("hong-kong-chapter-2001", "http://www.comp.polyu.edu.hk/~acm-hk/activity/pc/problems/problem01.ps", "problemset", None, "the chapter's contest pages as 'contest '01'", ["statement"]),
    ("south-pacific-east-2017", "http://public.webdev.aut.ac.nz/ACM/ACM_ProblemSets/2017/sppdivisionals2017.zip", "problemset", None, "the region's page '2017 Problem Sets' as 'Data'", ["data"]),
    *[("hungary-2022", f"https://domjudge.cms.inf.elte.hu/public/problems/{n}/text", "problemset", f"problem {x}", "the contest's DOMjudge", ["statement"])
      for n, x in zip(range(39, 52), "ABCDEFGHIJKLM")],
]:
    add(LINKED, cid, url, roles, scope, L.format(src), contains)

T = "the day is in {} (2027-01-01)"
DATES = {**{f"taiwan-ncpc-{k}": (v, T.format("Ming Chuan University's contest blog, " + MCU.format(v[:4])), False) for k, v in {
    "preliminary-2015": "2015-10-04", "preliminary-2016": "2016-10-01", "preliminary-2017": "2017-10-14", "preliminary-2018": "2018-09-29",
    "preliminary-2019": "2019-09-28", "preliminary-2020": "2020-09-27", "preliminary-2021": "2021-10-02", "2015": "2015-10-17",
    "2016": "2016-10-15", "2017": "2017-10-21", "2018": "2018-10-06", "2019": "2019-10-19", "2020": "2020-10-09", "2021": "2021-10-16"}.items()},
    "taiwan-ncpc-2025": ("2025-10-12", T.format("the scoreboard, 'updated 12 October 2025', and the organisers' notice"), False),
    "nkp-1998": ("1998-10-17", T.format("a preview of 14 October 1998, https://www.utoday.nl/news/41421/nk_programmeren") + "; not confirmed", True),
    "scusa-1996": ("1996-11-02", T.format("a news item of Tuesday 5 November 1996, 'last Saturday', https://todayatsam.shsu.edu/T@S/1996/computerwin.html"), False)}


def main() -> int:
    series = load_series()
    where = {c["id"]: (k, c) for k, d in series.items() for c in d["contests"]}
    touched, n, days = set(), 0, 0
    for rows, tail in ((HUNT, "read 2027-01-01"), (LINKED, "not read yet (2027-01-01)")):
        for cid, url, roles, scope, note, contains in rows:
            k, c = where[cid]
            if any(s["url"] == url for s in c.get("sources") or []):
                continue
            s = {"url": url, "roles": list(roles)}
            if contains:
                s["contains"] = list(contains)
            if scope:
                s["scope"] = scope
            s["note"] = f"{note}; {tail}"
            c.setdefault("sources", []).append(s)
            touched.add(k)
            n += 1
    k, c = where["capital-1990"]
    s = next(s for s in c["sources"] if "ROA-Times" in s["url"])
    if "winners" not in s["roles"]:
        s["roles"], s["scope"] = ["winners", "report"], "top 2"
        add_line(c, f"{s['url']}: report -> winners (top 2): Virginia Tech won the regional of autumn 1990, the University of Virginia was second (2027-01-01)")
        touched.add(k)
    for cid, (day, why, unsure) in DATES.items():
        k, c = where[cid]
        if c.get("date"):
            if str(c["date"]) != day:
                print("DATE DIFFERS", cid, c["date"], day)
            continue
        out = {}
        for a, b in c.items():
            if a == "date":
                continue
            out[a] = b
            if a == ("name" if "name" in c else "season"):
                out["date"] = day
        if unsure:
            out["unconfirmed"] = sorted({*(c.get("unconfirmed") or []), "date"})
        c.clear()
        c.update(out)
        add_line(c, f"date {day}: {why}")
        touched.add(k)
        days += 1
    for k in sorted(touched):
        dump_series(k, series[k], Path(__file__).name)
    print(n, "sources,", days, "dates,", len(touched), "series files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
