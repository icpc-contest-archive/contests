#!/usr/bin/env python3
"""The second capture run of 2027-01-01 (queues hunts-retry, hunts-browser, hunts-uhunt), read and filed, and the NWERC 2026
packages. Run after tools/apply_url_states.py with the day's reports.

- hong-kong-chapter-2023's scoreboard; the boards of Taiwan's final and preliminary of 2020 (Google Drive);
- https://acm.ngg.hu/v.html is a live page that showed the running contest: its one snapshot is of the contest of 2017. It sets up
  a uHunt virtual contest and names 11 UVa problems and the teams, so it gives hungary-2017 its problem list (all reused), no result;
- uHunt's pages of 2012 and 2013 stay empty in a browser too;
- Dropbox shows an error page for the seven files of Taiwan, in Fredrik's browser too, and the Wayback Machine refuses to list them: dead;
- nwerc-2026: fully packaged (Fredrik, 2026-12-31: packaged sets are always full); short name haveyoubeen from the package.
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
from apply_rulings_2026_12_12 import pid  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

NGG = "https://acm.ngg.hu/v.html"
NOT_READ = re.compile(r"; not read yet( \(2027-01-01\))?")
READ = {("hong-kong-chapter-2023", "ACMHK2023.png"): ": DOMjudge scoreboard, 24 teams, observers among them; read 2027-01-01",
        ("taiwan-ncpc-2020", "drive.google.com"): ": 'NCPC 109 年度 - SCOREBOARD', printed 9 October 2020; read 2027-01-01",
        ("taiwan-ncpc-preliminary-2020", "drive.google.com"): ": DOMjudge scoreboard, six pages; read 2027-01-01",
        ("nwerc-2026", "nwerc2026-problems.zip"): ": twelve packages, the statements and the solution slides; read 2027-01-01"}
UVA = [(610, "Street Directions", 551, "ecna-1998"), (1240, "ICPC Team Strategy", 3681, "jakarta-2008"), (10319, "Manhattan", 1260, "sweden-2000"),
       (10356, "Rough Roads", 1297, None), (11262, "Weird Fence", 2229, None), (11504, "Dominos", 2499, None), (11514, "Batman", 2509, None),
       (11605, "Lights inside a 3d Grid", 2652, None), (11987, "Almost Union-Find", 3138, None), (12244, "Growing Strings", 3396, "latam-2010"),
       (12673, "Football", 4411, None)]


def load_set(sid: str) -> dict:
    return yaml.safe_load((ROOT / "problemsets" / f"{sid}.yaml").read_text())


def hungary_2017() -> dict:
    rows = []
    for num, name, inner, origin in UVA:
        if origin:
            r = next(p for p in load_set(origin)["problems"] if any(j["judge"] == "uva" and str(j["id"]) == str(num) for j in p.get("judges") or []))
            row = {k: r[k] for k in ("id", "uuid", "name", "other_names", "short_name", "judges") if k in r}
            row["reused_from"] = {"set": origin}
        else:
            row = {"id": pid("hungary-2017", str(num), name), "name": name, "judges": [
                {"judge": "uva", "url": f"https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&page=show_problem&problem={inner}", "id": str(num),
                 "statement_url": f"https://onlinejudge.org/external/{num // 100}/p{num}.pdf"}], "reused_from": {"judge": "uva", "id": str(num)}}
        rows.append(row)
    return {"id": "hungary-2017", "count": len(rows), "letters": "unknown", "contests": [{"contest": "hungary-2017"}], "problems": rows,
            "provenance": [f"UVa problem numbers read from the contest's uHunt page {NGG}, snapshot of 2017-10-11; titles from UVa's problem list (2027-01-01)"],
            "reused": True}


def main() -> int:
    series = load_series()
    where = {c["id"]: (k, c) for k, d in series.items() for c in d["contests"]}
    before = {k: json.dumps(d, default=str) for k, d in series.items()}
    for (cid, part), text in READ.items():
        s = next(s for s in where[cid][1]["sources"] if part in s["url"])
        if text not in s["note"]:
            s["note"] = NOT_READ.sub("", s["note"]) + text
    for cid, (_, c) in where.items():
        for s in c.get("sources") or []:
            if s["url"].startswith("https://2026.nwerc.eu/nwerc2026-pr") and s["url"].endswith(".zip"):
                s["held_in"] = "icpc-problem-archive/nwerc-2026"
            if "www.dropbox.com/s/" in s["url"] and cid.startswith("taiwan-ncpc"):
                if "error page" not in s["note"]:
                    s["note"] = NOT_READ.sub("", s["note"]).replace("; Dropbox did not serve the file to our browser on 2027-01-01", "") + "; Dropbox shows an error page (2027-01-01)"
                s.update(url_state="dead", url_checked="2027-01-01")
            if s["url"].startswith("https://drive.google.com/") and cid.startswith("taiwan-ncpc") and s.get("url_state") == "replaced":
                s["url_state"] = "live"   # the address is a viewer; the file behind it is the board
            if s["url"].startswith("https://domjudge.cms.inf.elte.hu/") and s.get("url_state") == "dead":
                s["url_state"] = "unknown"   # 502 twice on one day
            if s["url"].startswith(("http://midatl.radford.edu/", "http://www.fpmi.bsu.by/")) and s.get("url_checked") == "2027-01-01" and s.get("url_state") == "dead":
                s["url_state"] = "unknown"   # timeouts
    c = where["hungary-2016"][1]
    if any(s["url"] == NGG for s in c["sources"]):
        c["sources"] = [s for s in c["sources"] if s["url"] != NGG]
        add_line(c, f"source {NGG} removed 2027-01-01: linked as the results of 2016, but its only snapshot, 2017-10-11, is set up for the contest of 2017")
    c = where["hungary-2017"][1]
    if not any(s["url"] == NGG for s in c["sources"]):
        c["sources"].append({"url": NGG, "roles": ["problemset"], "contains": ["names"], "as_of": "20171011213229", "url_state": "dead", "url_checked": "2027-01-01",
                             "note": "'Hungarian ACM 2017. - Contest', a uHunt virtual contest: 11 UVa problem numbers, 39 accounts, team names of ELTE; "
                                     "a script drew the board, so the copy has no result (2027-01-01)"})
    c["problems"] = {"set": "hungary-2017"}
    f = ROOT / "problemsets" / "hungary-2017.yaml"
    if not f.exists():
        f.write_text(dump_set(hungary_2017()))
    f = ROOT / "problemsets" / "nwerc-2026.yaml"
    d = load_set("nwerc-2026")
    if d["package"] != "full":
        d.update(data="full", solutions="full", package="full")
        for p in d["problems"]:
            if p["short_name"] == "haveyoubeentobadenwurttemberg":
                p["short_name"] = "haveyoubeen"
        d.setdefault("provenance", []).append("packages from the organisers, held as icpc-problem-archive/nwerc-2026 (2027-01-01)")
        f.write_text(dump_set(d))
    rf = ROOT / "data" / "removed-sources.json"
    r = json.loads(rf.read_text())
    if NGG not in r.setdefault("hungary-2016", []):
        r["hungary-2016"].append(NGG)
        rf.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
    touched = [k for k, d in series.items() if json.dumps(d, default=str) != before[k]]
    for k in touched:
        dump_series(k, series[k], Path(__file__).name)
    print(len(touched), "series files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
