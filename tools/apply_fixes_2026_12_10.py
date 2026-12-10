#!/usr/bin/env python3
"""Fixes found by the decision-56 host passes, 2026-12-10 (Fredrik: "also do the six fixes"). Idempotent.

1. Loose test and solution files (data/loose-files-2026-12-10.json): one note per contest on the source of
   the page that lists them (the page is added as `web` when no source cites it); not sources.
2. jakarta-2014: the organisers' statements (competition.binus.ac.id/icpc2014/ps/icpc14jak-<letter>.pdf) give
   the letters A to K, in the order the set already lists the problems.
3. cerc-2014: https://cerc.tcs.uj.edu.pl/2014/report.html (the final report, 78 teams of 32 universities) is a
   source, report and rankings, as 2012 and 2013 cite theirs.
4. south-america-north and -south 2022 and 2023: the Latin American statements (scorelatam latam-YYYY/
   contest.pdf), which the other four regionals of the edition cite.
5. PacNW: 2008 `runs report.txt` is a report (log of runs), not web; 2004 `pc2_report_comp.txt` is the full
   PC² report (runs, clarifications, statistics; read 2026-12-10), not a scoreboard; the two 2022 boards
   get the division their page names.
6. indonesia-national-2016: held on 9 October 2016 by the organisers' report (competition.binus.ac.id/
   icpc2016/report_2016.pdf), not 1 August.
7. south-africa-1999: the organisers number Disk Sectors 4 and Wild-card matching 5 ("Problem 4/Orange
   Balloon: Disk Sectors", "Problem 5/Blue Balloon: Wild-card matching"); the set had them the other way.
Usage: python3 tools/apply_fixes_2026_12_10.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
import merge_problemsets as mp  # noqa: E402
TOOL = "apply_fixes_2026_12_10.py"
series = cat.load_series()
where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
byid = {c["id"]: c for d in series.values() for c in d["contests"]}
touched, n = set(), {}


def bump(k, cid):
    n[k] = n.get(k, 0) + 1
    touched.add(where[cid])


def prov(c, line):
    if line not in c.setdefault("provenance", []):
        c["provenance"].append(line)


# 1 loose files
for g in json.loads((ROOT / "data" / "loose-files-2026-12-10.json").read_text())["groups"]:
    c = byid[g["contest"]]
    types = ", ".join(f"{v} {k}" for k, v in sorted(g["types"].items()))
    note = (f"the page also links {g['count']} loose test or solution files ({types}) under {g['folder']}; they are not sources "
            "(decision 56, 2026-12-10)")
    s = cat.find_source(c, g["page"])
    if s is None:
        sys.exit(f"no source for the page above the loose files: {g['page']}")
    if "loose test or solution files" not in (s.get("note") or ""):
        s["note"] = ((s["note"] + "; ") if s.get("note") else "") + note
        bump("loose", g["contest"])

# 4 Latin American statements
for y in (2022, 2023):
    src = cat.find_source(byid[f"mexico-{y}"], f"https://scorelatam.naquadah.com.br/latam-{y}/contest.pdf")
    for r in ("south-america-north", "south-america-south"):
        c = byid[f"{r}-{y}"]
        if not cat.find_source(c, src["url"]):
            c["sources"].append({k: v for k, v in src.items() if k not in ("note",)})
            prov(c, f"{src['url']} is the problem set of every regional of the Latin American edition {y}; "
                    "the other four regionals already cited it (2026-12-10)")
            bump("latam", c["id"])

# 3 cerc-2014 report
c = byid["cerc-2014"]
u = "https://cerc.tcs.uj.edu.pl/2014/report.html"
if not cat.find_source(c, u):
    cat.add_source(c, u, "report", note="the final report: 78 teams of 32 universities; linked from the site's menu "
                   "(added 2026-12-10); not read yet")
    cat.find_source(c, u)["roles"] = ["report", "rankings"]
    bump("cerc-2014", "cerc-2014")

# 5 PacNW roles
for cid, url, role, scope, why in (
    ("pacnw-2008", "http://www.acmicpc-pacnw.org/ProblemSet/2008/runs%20report.txt", "report", None,
     "a log of runs (report), like the other four PC² reports of 2008"),
    ("pacnw-2004", "http://www.acmicpc-pacnw.org/Standings/2004/pc2_report_comp.txt", "report", None,
     "the complete PC² report of the Portland site (contest data, runs, submissions by language, problems "
     "solved, balloons): a report, with no scoreboard in it"),
    ("pacnw-2022", "http://www.acmicpc-pacnw.org/scoreboard/Spring2023/index1.html", "scoreboard", "Division 1",
     "headed \"Division 1 Standings\""),
    ("pacnw-2022", "http://www.acmicpc-pacnw.org/scoreboard/Spring2023/index2.html", "scoreboard", "Division 2",
     "headed \"Division 2 Standings\""),
):
    c = byid[cid]
    s = cat.find_source(c, url)
    if s["roles"] != [role] or (scope and s.get("scope") != scope):
        s["roles"] = [role]
        if scope:
            s["scope"] = scope
        prov(c, f"{url}: {why} (read 2026-12-10)")
        bump("pacnw", cid)

# 6 indonesia-national-2016
c = byid["indonesia-national-2016"]
if c.get("date") != "2016-10-09":
    c["date"] = "2016-10-09"
    prov(c, "date: 9 October 2016, from the organisers' report https://competition.binus.ac.id/icpc2016/report_2016.pdf "
            "(424 teams, the top 50 advance to the regional); the CMS gave 2016-08-01 (2026-12-10)")
    bump("date", c["id"])

for sid in sorted(touched):
    for c in series[sid]["contests"]:
        cat.normalise_contest(c)
    cat.dump_series(sid, series[sid], TOOL)

# 2 and 7: problem sets
sets = cat.load_sets()
d = sets["jakarta-2014"]
if d.get("letters") == "unknown":
    ent = next(e for e in d["contests"] if e["contest"] == "jakarta-2014")
    ent.pop("labels", None)
    ent["letters"] = {L: p["id"] for L, p in zip("ABCDEFGHIJK", d["problems"])}
    d.pop("letters")
    d.setdefault("provenance", []).append(
        "letters A to K from the organisers' statements competition.binus.ac.id/icpc2014/ps/icpc14jak-<letter>.pdf, "
        "each headed \"Problem <letter>\" with its title, in the order the set lists them (2026-12-10)")
    (ROOT / "problemsets" / "jakarta-2014.yaml").write_text(mp.dump_set(d))
    n["jakarta-2014"] = 1
d = sets["south-africa-1999"]
ent = next(e for e in d["contests"] if e["contest"] == "south-africa-1999")
names = {p["id"]: p["name"] for p in d["problems"]}
if names[ent["letters"]["4"]].lower().startswith("wild"):
    ent["letters"]["4"], ent["letters"]["5"] = ent["letters"]["5"], ent["letters"]["4"]
    d.setdefault("provenance", []).append(
        "problems 4 and 5 swapped: the organisers' 4.pdf is \"Problem 4/Orange Balloon: Disk Sectors\" and 5.pdf "
        "\"Problem 5/Blue Balloon: Wild-card matching\" (read 2026-12-10)")
    (ROOT / "problemsets" / "south-africa-1999.yaml").write_text(mp.dump_set(d))
    n["south-africa-1999"] = 1
print(n)
