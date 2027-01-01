#!/usr/bin/env python3
"""Results and problem sets found by reading the websites we already hold, for contests without a result, with winners or
rankings only, or without a statement (Fredrik, 2027-01-01: "Yes").

Every address here is a page or file of a held website crawl. Six scoreboards of the 2014 BAPC preliminaries stood under
bapc-2014 and move to bapc-prelims-2014. Eight problem sets are new, each held as a repo in icpc-problem-archive.
A second run changes nothing.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_rulings_2026_12_12 import make_set  # noqa: E402
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

NOTE = "found in the held website copy of {} (2027-01-01): {}"
M = "https://maratona.sbc.org.br/hist/2005/primeira-fase/"
G = "https://giki.edu.pk/wp-content/uploads/"
B14 = ("nijmegen", "amsterdam", "enschede", "leiden", "delft", "eindhoven")

# contest: [(url, roles, scope, as_of, crawl, what, contains)]
S = {
    "nkp-1996": [("http://gewis.win.tue.nl/gewis/commissies/nkp/nkp/eindstand.html", ["scoreboard"], None, "19970101145328", "nkp-1996",
                  "'Eindscore' (final score): 22 teams with problems solved, time and which problems", None)],
    "nkp-1997": [("http://www.wing.rug.nl/~nkp/results/problem_results.NKP.html", ["scoreboard"], None, "19980207075204", "nkp-1997",
                  "'Gedetailleerde resultaten', last updated 18 October 1997: each team's time and tries per problem", None),
                 ("http://www.wing.rug.nl/~nkp/results/teamresults.html", ["standings"], None, "20050307055915", "nkp-1997",
                  "'Team resultaten', last updated 18 October 1997, the contest day: solved and time", None)],
    "nkp-2001": [("https://2001.bapc.eu/files/score-final.html", ["scoreboard"], None, None, "nkp-2001",
                  "'NKP 2001 Scorelijst - final', last updated 6 October 2001, the contest day", None)],
    "nkp-2002": [("http://www.nkp2002.nl/scoreboard.html", ["scoreboard"], None, "20050912171010", "nkp-2002",
                  "the contest site's scoreboard, problems A to H; the page prints 'Last update on Fri Oct 3 2003'", None)],
    "nkp-2004": [("http://2004.nkp.nl/score/board.html", ["scoreboard"], None, "20051211225523", "nkp-2004",
                  "'FINAL SCORE', 23 oktober 2004, Universiteit Utrecht", None)],
    "poland-2007": [("http://amppz.cs.put.poznan.pl/2007/results.php", ["scoreboard"], None, "20110116220952", "poland-2008",
                     "'Ranking (lokalny)' of 2007: solved, time and the problems with failed tries; Warsaw's teams 1st, 2nd, 5th and 8th, as on "
                     "the MIMUW page of the 12th championship", None)],
    "poland-2008": [("http://amppz.cs.put.poznan.pl/results.php", ["standings"], None, "20081112093741", "poland-2008",
                     "'Ranking lokalnych': solved, time and team members; the snapshot is of four days after the contest", None)],
    "japan-2000": [("http://icpc.score.is.tsukuba.ac.jp/tsukuba-standing.html", ["standings"], None, "20040405234450", "japan-2000",
                    "20 teams with solved and penalty, last updated 12 November 2000, the contest day", None)],
    "singapore-2000": [("http://www.ntu.edu.sg/acm/results2000.htm", ["standings"], None, "20020612130623", "singapore-2000",
                        "'FINAL RESULTS': university, team, solved and penalty points", None)],
    "south-africa-2000": [("http://www.cs.up.ac.za/~watson/acm/report_2000.html", ["standings", "report"], "top 6", "20030221130602",
                           "south-africa-2000", "the organisers' report; 50 teams took part, it lists the first six with solved and time", None)],
    "bolivia-national-2009": [("http://www.icpc-bolivia.edu.bo/resultados/fase_1_Bolivia_2009/clasificados_final_2009.html", ["teams"],
                               "teams advancing to the final", "20131225221045", "bolivia-national-2009",
                               "the teams that qualified from the first phase, per department", None)],
    "brazil-first-phase-2005": [
        (M + f, [r], Path(f).stem.lower(), None, "brazil-first-phase-2005", w, None) for f, r, w in
        [(f, "scoreboard", "one site's final scoreboard") for f in (
            "anhembimorumbi.html", "coc.html", "furg.html", "puccamp.html", "ufma.html", "ufmg.html", "ufms.html", "ufrgs.html", "ufrj.html",
            "unama.htm", "unb.htm", "unifor.html", "unioeste.html", "unitri.htm", "univali.html", "univap.htm", "Universo.html")]
        + [("ufs.html", "standings", "one site's standings")]],
    "pakistan-2021": [
        (G + "2022/03/The-2021-Asia-Topi-Scoreboard.pdf", ["scoreboard"], None, "20240623073743", "pakistan-2022",
         "the DOMjudge scoreboard printed on 22 March 2022; it still says 'preliminary results - not final'", None),
        (G + "2022/03/ICPC_Day_2.pdf", ["problemset"], None, "20240705131156", "pakistan-2022",
         "headed 'The 2021 ICPC Asia Topi Regional On-site Contest'; ten problems", ["statement"]),
        (G + "2022/03/Event-Report.pdf", ["report"], None, "20240705115533", "pakistan-2022", "the organisers' event report", None),
        (G + "2022/04/Input.zip", ["problemset"], None, "20240723082716", "pakistan-2022", "one input file for each of the ten problems", ["data"]),
        (G + "2022/04/Output.zip", ["problemset"], None, "20240723011732", "pakistan-2022", "the ten output files", ["data"])],
    "bapc-prelims-2010": [("https://chipcie.wisv.ch/archive/2010/dkp/scoreboard.png", ["scoreboard"], "Delft (DKP)", None, "bapc-prelims-2010",
                           "a picture of the scoreboard", None)],
    "bapc-prelims-2011": [("http://bapc.eu/tkp.txt", ["standings"], "Enschede (TKP)", "20111129023941", "bapc-prelims-2011",
                           "seven teams with solved and time; linked from the news of 2 October 2011 as the Enschede standings", None)],
    "bapc-prelims-2016": [("https://2016.bapc.eu/media/filer_public_thumbnails/filer_public/2016/09/30/scorebord_ukp.png__1335x375_q85_crop_upscale.jpg",
                           ["scoreboard"], "Utrecht (UKP)", None, "bapc-prelims-2016", "a picture of the scoreboard", None)],
    "bolivia-national-2011": [("http://www.icpc-bolivia.edu.bo/datasets/ICPC-Bolivia-dataset-2011.zip", ["problemset"], None, "20120130071405",
                               "bolivia-national-2011", "'Nacional de Programación Bolivia', 24 September 2011: the seven problems with data, and the warm-up",
                               ["statement", "data"])],
    "pakistan-preliminary-2021": [
        (G + "2022/01/Scoreboard-DOMjudge-1.pdf", ["frozen_scoreboard"], None, "20240705121800", "pakistan-2022",
         "'The public scoreboard was frozen with 60 minutes remaining', preliminary results", None),
        (G + "2022/01/ICPC_25Jan2022_Online_D2.pdf", ["problemset"], None, "20240705115420", "pakistan-2022",
         "the seven problems of the contest of 26 January 2022; the scoreboard has the same seven", ["statement"]),
        (G + "2022/01/ICPC_25_Jan_Day_1_Trial.pdf", ["problemset"], "practice session", "20240705131828", "pakistan-2022",
         "'Trial Round January 25, 2022'", ["statement"]),
        (G + "2022/02/Event-Report.pdf", ["report"], None, "20220329161136", "pakistan-2022",
         "the organisers' event report; its first three places are of the trial session", None)],
    "pakistan-preliminary-2022": [
        (G + "2022/12/Fnail_day_problem.pdf", ["problemset"], None, "20240708091932", "pakistan-2022",
         "headed 'The 2022 ICPC Asia Topi Online Preliminary Programming Contest'; seven problems", ["statement"]),
        (G + "2022/12/ICPC_Asia_Topi_2022_Mock_online-1.pdf", ["problemset"], "practice session", "20240812094715", "pakistan-2022",
         "the mock round's eight problems", ["statement"]),
        (G + "2022/12/Scoreboard_Online.pdf", ["frozen_scoreboard"], "practice session", "20240708191526", "pakistan-2022",
         "'ICPC Asia Topi 2022 Online Preliminary Round', frozen with 15 minutes remaining; its eight problems (FAD, HC, HQ, LC, PSL, RC ...) "
         "are those of the mock round, not of the final day", None)],
    "pakistan-2019": [("http://www.acmgiki.com/ICPC_Day2.pdf", ["problemset"], None, "20210624083614", "pakistan-2020",
                       "'ACM-ICPC Programming Competition 2019, Day 2', foot 'ACM-ICPC Regional 2019'; six problems", ["statement"])],
    "jakarta-2026": [(f"https://competition.binus.ac.id/icpc2026/final/{x}.pdf", ["problemset"], f"problem {x}", None, "jakarta-2026",
                      "the contest system's statement", ["statement"]) for x in "ABCDEFGHIJKLMN"],
    "japan-domestic-2011": [
        ("http://icpc2011.ait.kyushu-u.ac.jp/icpc2011/contest/all_en.html", ["problemset"], None, "20121023213310", "japan-domestic-2011",
         "'2011/6/24 Fukuoka': all seven problems in English", ["statement"]),
        ("http://icpc2011.ait.kyushu-u.ac.jp/icpc2011/contest/all_ja.html", ["problemset"], None, "20110807014700", "japan-domestic-2011",
         "all seven problems in Japanese", ["statement"])],
}
# an existing source that names the first teams of several universities
ROLE = {
    ("turkey-2021", "https://inzva.com/reports/2021/online-programming-contest-for-universities-2021-report"):
        (["winners", "report"], "top 3", "the report names the first three teams"),
    ("amritapuri-2020", "https://codeforces.com/blog/entry/93878"):
        (["winners", "report"], "the five teams named as winners, provisional", "the organisers' post names five winning teams, 'subject to plag checks'"),
}
DATA = {"pakistan-2021", "bolivia-national-2011"}  # sets with the judges' data as well
SETS = {
    "bolivia-national-2011": ("problemSet.pdf in http://www.icpc-bolivia.edu.bo/datasets/ICPC-Bolivia-dataset-2011.zip", "ABCDEFG", [
        "Estafa", "Sin Amigos", "Fuzzy", "Escalera", "IAST", "Vacaciones", "Pintando"]),
    "nwerc-2026": ("https://2026.nwerc.eu/nwerc2026-problemset.pdf", "ABCDEFGHIJKL", [
        "Autobahn", ("Branch Manager", "branchmanager2"), ("Casting Spells", "castingspells2"), "DB Adventures", "Explosive Experiment",
        "Fighting Food Waste", "German Bureaucracy", ("Have You Been To Baden-Württemberg?", "haveyoubeentobadenwurttemberg"),
        "Involuted Interference", "Journeying Contestant Problem", "Karlsruhe Commute", "Long Shot"]),
    "jakarta-2026": ("https://competition.binus.ac.id/icpc2026/final/A.pdf to N.pdf", "ABCDEFGHIJKLMN", [
        "Sunstone", "How to Make Otoge Kyoku!", "Sisyphean Tropentris", "Neurotypical", "Necklace of Harmonia", "Danse Macabre",
        "Grid Game V: Vengeance", "Crossing the Rubicon", "Warna-Warni", "Art Restoration", "Breadth is Depth, Depth is Breadth",
        "Surely Colourable", "Capturing Lightning in a Bottle", "Equiangular Hexacontaheptagon"]),
    "pakistan-2019": ("http://www.acmgiki.com/ICPC_Day2.pdf", None, [
        "Chessboard painting", "The super healing of Markhors", "Property tycoon", "The secrets of starfish", "Programming Talent",
        "The Venomous Snakes of Aussie Deserts"]),
    "pakistan-2021": (G + "2022/03/ICPC_Day_2.pdf", None, [
        "Alien obstacle", "Happy Customers", "Hopping Bunnies", "Faulty AutoWaiter Drone", "Order of nature", "Tree path sum", "Car rental",
        "Phrases", "Exam seating plan", "Research"]),
    "pakistan-preliminary-2021": (G + "2022/01/ICPC_25Jan2022_Online_D2.pdf", None, [
        "Know your brackets", ("Tourist Guide", "touristguide3"), "Pass the Quiz", "Local bodies election", "Woodman", "Egg Laying Hens",
        ("Anagram", "anagram4")]),
    "pakistan-preliminary-2022": (G + "2022/12/Fnail_day_problem.pdf", None, [
        "Tricky Path", ("The closely linked mammals – Dolphins and Humans", "thecloselylinkedmammalsdolphinsandhumans"),
        "Emergency travelling plan", "Adjacent tiles", "2D Water Reservoir", "Spray in Agriculture", "The art of war"]),
    "japan-domestic-2011": ("http://icpc2011.ait.kyushu-u.ac.jp/icpc2011/contest/all_en.html", "ABCDEFG", [
        "Chebyshev's Theorem", "The Balance of the World", "Identically Colored Panels Connection", "And Then, How Many Are There?",
        "Planning Rolling Blackouts", "Watchdog Corporation", "A Broken Door"]),
}


def short(name: str) -> str:
    return "".join(ch for ch in name.lower() if ch.isascii() and ch.isalnum())


def set_rows(sid: str):
    url, labels, names = SETS[sid]
    labels = labels or [str(i + 1) for i in range(len(names))]
    return url, [(x, n if isinstance(n, str) else n[0], short(n) if isinstance(n, str) else n[1]) for x, n in zip(labels, names)]


def main() -> int:
    series = load_series()
    where = {c["id"]: (k, c) for k, d in series.items() for c in d["contests"]}
    touched, n = set(), 0
    # the boards of the 2014 preliminaries
    a, b = where["bapc-2014"][1], where["bapc-prelims-2014"][1]
    for city in B14:
        url = f"https://2014.bapc.eu/scoreboards/{city}"
        x = next((s for s in a["sources"] if s["url"] == url), None)
        if x:
            a["sources"].remove(x)
            x["scope"] = f"the preliminary at {city.capitalize()}"
            b["sources"].append({k: x[k] for k in ["url", "roles", "scope", *[k for k in x if k not in ("url", "roles", "scope")]]})
            n += 1
            touched |= {"bapc", "bapc-prelims"}
    if "bapc" in touched:
        t = "the six preliminaries' scoreboards on 2014.bapc.eu stood under {} and are filed under bapc-prelims-2014 (2027-01-01)"
        add_line(a, t.format("this contest"))
        add_line(b, t.format("bapc-2014"))
    for cid, rows in S.items():
        k, c = where[cid]
        have = {s["url"] for s in c.get("sources") or []}
        for url, roles, scope, as_of, crawl, what, contains in rows:
            if url in have:
                continue
            s = {"url": url, "roles": list(roles)}
            if contains:
                s["contains"] = list(contains)
            if scope:
                s["scope"] = scope
            if as_of:
                s["as_of"] = as_of
            s["note"] = NOTE.format(crawl, what)
            c.setdefault("sources", []).append(s)
            touched.add(k)
            n += 1
    for (cid, url), (roles, scope, why) in ROLE.items():
        k, c = where[cid]
        s = next(s for s in c["sources"] if s["url"] == url)
        if s["roles"] != roles:
            s["roles"], s["scope"] = roles, scope
            add_line(c, f"{url}: report -> winners ({scope}): {why} (2027-01-01)")
            touched.add(k)
            n += 1
    made = 0
    for sid in SETS:
        f = ROOT / "problemsets" / f"{sid}.yaml"
        if f.exists():
            continue
        url, rows = set_rows(sid)
        d = make_set(sid, sid, [(x, nm) for x, nm, _ in rows], [
            f"labels and titles read from {url}, held in the website copy (2027-01-01)",
            f"{'statement and data' if sid in DATA else 'statement'} held as icpc-problem-archive/{sid} (2027-01-01)"], repo=f"icpc-problem-archive/{sid}", **({"data": "full"} if sid in DATA else {}))
        for p, (_, _, sh) in zip(d["problems"], rows):
            p["short_name"] = sh
        f.write_text(dump_set(d))
        k, c = where[sid]
        c["problems"] = {"set": sid}
        for s in c["sources"]:
            if s["url"] == "https://2026.nwerc.eu/nwerc2026-problemset.pdf":
                s["contains"] = ["statement"]
                s["note"] = s["note"].replace("; not read yet", "; read 2027-01-01")
        touched.add(k)
        made += 1
    for k in sorted(touched):
        dump_series(k, series[k], Path(__file__).name)
    print(n, "sources,", made, "sets,", len(touched), "series files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
