#!/usr/bin/env python3
"""Rulings of 2026-12-10 (Fredrik): the Caribbean Local Contests are mainline; two more Gran Premio rounds.

1. caribbean-local-2011 ... -2019, a new series. Each Local Contest qualified teams to that year's Caribbean
   National Contests (e.g. the University of Puerto Rico's notice for 2016: the local contest is to "qualify at
   least 2 teams to CNC"), and the ICPC CMS files it as a subcontest of the National Contests. The nine CMS
   records leave the triage registry (they were there as non-mainline). Name, date, parent and addresses from
   the CMS records (data/cms-caribbean-local-2026-12-10.json; 2013's record is not in our dump of regionals-2014,
   so it has the triage registry's name and date only).
2. caribbean-local-2015 gets its set: nine problems from QOJ's copy (contest 4803, Spanish titles); the English
   titles, which the letters follow, from the solutions post at halexv.blogspot.com, which becomes an editorial
   source of the contest.
3. Gran Premio de México y Centroamérica:
   - 2015 round 3 (26 September 2015) was the Caribbean Local Contests: member of caribbean-local-2015;
   - 2015 round 4 (17 October 2015) was the Caribbean National Contests: member of caribbean-national-2015;
   - 2016 round 4 (1 October 2016) was the Caribbean Local Contests of 2016 (no problem list known);
   - 2016 round 1 (9 April 2016) was the UTP Open: a set of its own from QOJ's "The 2016 UTP Open" (contest 4729).

A second run changes nothing.

    python3 tools/apply_caribbean_local_2026_12_10.py
"""
from __future__ import annotations

import json
import re
import sys
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_gran_premio_lists_2026_12_09 import pid, plain, short  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_caribbean_local_2026_12_10.py"
PS = ROOT / "problemsets"
RULING = "ruling of 2026-12-10: the Caribbean Local Contests are mainline"
GP_RULING = "ruling of 2026-12-09: a round that is another contest's set joins that set"
UPR = "https://ccom.uprrp.edu/~rmegret/pages/icpc/ICPC-Intro-web.pdf"
BLOG = "https://halexv.blogspot.com/2015/10/the-2015-acm-icpc-caribbean-local.html"
ENGLISH_2015 = ["Naebbirac Phrases", "Careful with Poison", "Counting Figures", "Dr. B - Tree II", "Even Number of Divisors",
                "Fast Traveler Game", "Fear of the Dark", "How Many Numbers", "List of Natural Numbers"]
YEARS = {2011: 892, 2012: 1435, 2013: 1866, 2014: 2535, 2015: 2804, 2016: 3022, 2017: 3462, 2018: 3621, 2019: 4246}


def triage_remove(ids: set[int]) -> int:
    f = ROOT / "registry" / "cms-triage.yaml"
    t = f.read_text()
    n = 0
    for i in ids:
        t2 = re.sub(rf"(?m)^- cms_id: {i}\n(?:  .*\n)+", "", t)
        n += t2 != t
        t = t2
    f.write_text(t)
    return n


def qoj_set(cid: str, contest: dict, names: list[str] | None, why: str) -> None:
    plist, letmap = [], {}
    for k, p in enumerate(contest["problems"]):
        L, n = p["cells"][0], p["href"].rsplit("/", 1)[1]
        title = names[k] if names else plain(p["name"])
        u = str(uuid.uuid4())
        row = {"id": pid(u), "uuid": u, "name": title, "short_name": short(title)}
        if names:
            row["other_names"] = [plain(p["name"])]
        row["judges"] = [{"judge": "qoj", "url": f"https://qoj.ac/problem/{n}", "id": n}]
        plist.append(row)
        letmap[L] = row["id"]
    assert len({p["short_name"] for p in plist}) == len(plist)
    (PS / f"{cid}.yaml").write_text(dump_set({
        "id": cid, "count": len(plist), "statement": "none", "data": "none", "solutions": "none", "package": "none",
        "contests": [{"contest": cid, "letters": letmap}], "problems": plist, "provenance": [why]}))


def main() -> int:
    cms = {int(k): v for k, v in json.loads((ROOT / "data" / "cms-caribbean-local-2026-12-10.json").read_text()).items()}
    triage = {e["cms_id"]: e for e in yaml.safe_load((ROOT / "registry" / "cms-triage.yaml").read_text())["excluded"]}
    qoj = {int(c["id"]): c for c in json.loads((ROOT / "data" / "qoj-gran-premio-2-2026-12-10.json").read_text())["contests"]}
    series = load_series()
    touched = set()

    # 1. the series
    if "caribbean-local" not in series:
        contests = []
        for y, i in YEARS.items():
            r = cms.get(i) or {}
            t = triage.get(i, {})
            cid = f"caribbean-local-{y}"
            c = {"id": cid, "season": y + 1, "name": r.get("contestName") or t["name"], "date": r.get("contestDate") or t["date"],
                 "cms_ids": [i], "parent": f"caribbean-national-{y}"}
            if y < 2019:
                c["next"] = f"caribbean-local-{y + 1}"
            src = []
            if r.get("url"):
                src.append({"url": r["url"], "roles": ["web"], "note": f"the address the ICPC CMS record {i} gives for the contest"})
            if r.get("externalStandingsUrl") and r["externalStandingsUrl"] != r.get("url"):
                src.append({"url": r["externalStandingsUrl"], "roles": ["scoreboard"],
                            "note": f"the external standings the ICPC CMS record {i} names"})
            if r.get("externalProblemsUrl") and r["externalProblemsUrl"] not in (r.get("url"), r.get("externalStandingsUrl")):
                src.append({"url": r["externalProblemsUrl"], "roles": ["problemset"], "contains": ["names"],
                            "note": f"the problem list the ICPC CMS record {i} names"})
            if y == 2016:
                src.append({"url": UPR, "roles": ["report"],
                            "note": "the University of Puerto Rico's ICPC introduction (2016): the Caribbean Local Contest of 1 October "
                                    "2016 at UPR-RP is to qualify at least 2 teams to the Caribbean National Contest of 15 October 2016"})
            if y == 2015:
                src.append({"url": BLOG, "roles": ["editorial"],
                            "note": "a contestant's solutions of the nine problems, with the English titles (HAlexV blog, 2015)"})
            c["sources"] = src
            prov = [f"name, date and addresses from the ICPC CMS record {i}, a subcontest of the National Contests' record"
                    if r else f"name and date from the ICPC CMS record {i} as the triage registry had it",
                    f"in the triage registry as non-mainline from 2026-09-07 until 2026-12-10 ({RULING}: a Local Contest "
                    "qualified teams to the year's Caribbean National Contests)"]
            if r.get("teams"):
                c["notes"] = f"{r['teams']} teams in the ICPC CMS record"
            c["provenance"] = prov
            contests.append(c)
        series["caribbean-local"] = {"series": {"id": "caribbean-local", "name": "ICPC Caribbean Local Contests", "tier": "subregional",
                                                "region": "Latin America", "naming": "season-start"}, "contests": contests}
        touched.add("caribbean-local")
        print("triage entries removed:", triage_remove(set(YEARS.values())))

    # 2. caribbean-local-2015's set
    c15 = next(c for c in series["caribbean-local"]["contests"] if c["id"] == "caribbean-local-2015")
    if not (c15.get("problems") or {}).get("set"):
        q = qoj[4803]
        assert len(q["problems"]) == len(ENGLISH_2015)
        qoj_set("caribbean-local-2015", q, ENGLISH_2015,
                "problems and letters from QOJ's contest 4803 ('The 2015 ACM–ICPC Caribbean Local Contests', Spanish titles, read "
                f"2026-12-09); English titles, which the letters follow, from {BLOG}; the QOJ titles are other names; new UUIDs")
        c15["sources"].append({"url": "https://qoj.ac/contest/4803", "roles": ["problemset"], "contains": ["names"], "judge": "qoj",
                               "note": "QOJ's contest 'The 2015 ACM–ICPC Caribbean Local Contests' (Spanish titles), read 2026-12-09"})
        c15["problems"] = {"set": "caribbean-local-2015"}
        touched.add("caribbean-local")

    # 3. Gran Premio rounds
    def gp(ser, y):
        return next(c for c in series[ser]["contests"] if c["id"] == f"{ser}-{y}")

    def join(c, sid, ser, note):
        if (c.get("problems") or {}).get("set"):
            return
        f = PS / f"{sid}.yaml"
        doc = yaml.safe_load(f.read_text())
        doc["contests"].append({"contest": c["id"], "letters": dict(doc["contests"][0]["letters"])})
        doc["provenance"].append(f"member {c['id']} added: the Gran Premio's round on that day was this contest ({GP_RULING})")
        f.write_text(dump_set(doc))
        c["problems"] = {"set": sid}
        c["provenance"] = [p.replace("; that contest's problems are not in the catalogue", "") for p in c["provenance"]]
        c["provenance"].append(note)
        touched.add(ser)

    join(gp("gran-premio-mexico-round-3", 2015), "caribbean-local-2015", "gran-premio-mexico-round-3",
         f"the Caribbean Local Contests of 26 September 2015 (caribbean-local-2015), whose set it uses ({GP_RULING})")
    join(gp("gran-premio-mexico-round-4", 2015), "caribbean-national-2015", "gran-premio-mexico-round-4",
         f"the Caribbean National Contests of 17 October 2015 (caribbean-national-2015), whose set it uses ({GP_RULING})")
    r4 = gp("gran-premio-mexico-round-4", 2016)
    line = "the Caribbean Local Contests of 1 October 2016 are caribbean-local-2016; its problems are not known yet"
    if line not in r4["provenance"]:
        r4["provenance"] = [p.replace("; that contest's problems are not in the catalogue", "") for p in r4["provenance"]] + [line]
        touched.add("gran-premio-mexico-round-4")
    r1 = gp("gran-premio-mexico-round-1", 2016)
    if not (r1.get("problems") or {}).get("set"):
        cid = r1["id"]
        qoj_set(cid, qoj[4729], None,
                "problems, letters and titles from QOJ's contest 4729 ('The 2016 UTP Open'), read 2026-12-09; the series' page gives "
                "the round as the UTP Open, RPC activity 3; titles as QOJ prints them, short names made from them; new UUIDs "
                "(ruling of 2026-12-09: rounds with different problems are separate contests)")
        r1.setdefault("sources", []).append({"url": "https://qoj.ac/contest/4729", "roles": ["problemset"], "contains": ["names"],
                                             "judge": "qoj", "note": "QOJ's contest 'The 2016 UTP Open', read 2026-12-09"})
        r1["problems"] = {"set": cid}
        r1["provenance"] = [p.replace("; that contest's problems are not in the catalogue", "") for p in r1["provenance"]]
        r1["provenance"].append(f"problem set {cid}: its problems as QOJ's contest 4729 ('The 2016 UTP Open') lists them (2026-12-09)")
        touched.add("gran-premio-mexico-round-1")

    for s in sorted(touched):
        dump_series(s, series[s], TOOL)
    print("series changed:", sorted(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main())
