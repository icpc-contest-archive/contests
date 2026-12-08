#!/usr/bin/env python3
"""CodeMarshal (algo.codemarshal.org, dead) becomes a closed judge, from the judge sweep (2026-12-09).

The Bangladeshi judge on which the Dhaka regional, its online preliminary and the national contests ran
from 2014 to 2022. The site is gone and its domain now serves unrelated pages. The Wayback Machine holds
the overview page of 399 of its contests; that page lists the problems (letter and title). Almost none
of its problem pages are held, so a problem's link is the contest's overview page with its snapshot.

1. Regionals whose set has the titles (tools/match_judge_groups.py: dhaka-2014, -2015, -2017 to -2022):
   each problem gets a CodeMarshal link, and the contest gets the overview page as a problem-list source.
   Mock contests that reuse a regional's set are not taken.
2. Catalogue contests with no problem list (dhaka-preliminary-2014, -2016 to -2020; bangladesh-national-2016
   and -2018): a set of the overview page's problems, letters and titles, and the page as a source.
3. dhaka-preliminary-2021 and -2022 (CMS 4833, 5643) leave the triage registry, where they were
   preliminaries: a round is a contest, and it enters the catalogue when we hold something of it
   (rulings of 2026-11-24 and 2026-12-08). Same treatment as 2.

Reads _hunt/judge-sweep-2026-12-08/codemarshal/{contests.json,list.txt}; writes
../archive/topup-codemarshal-2026-12-09.json (capture queue).
Usage: python3 tools/apply_codemarshal_2026_12_09.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT.parent / "archive"
HUNT = ROOT.parent / "_hunt" / "judge-sweep-2026-12-08" / "codemarshal"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_codemarshal_2026_12_09.py"
DAY = "2026-12-09"
JUDGE = '''- id: codemarshal
  name: CodeMarshal (Bangladesh)
  short: CodeMarshal
  url: https://algo.codemarshal.org/
  problem_url: https://algo.codemarshal.org/contests/{id}
  contest_url: https://algo.codemarshal.org/contests/{id}
  status: closed
  statements: true
  submissions: false
  notes: The Bangladeshi judge on which the Dhaka regional, its online preliminary and the national collegiate contests ran from 2014 to
    2022. The site is gone and the domain now serves unrelated pages. The Wayback Machine holds the overview page of 399 of its contests,
    which lists the problems by letter and title, but hardly any problem page; a problem's link is therefore its contest's overview page
    as the Machine holds it, and its id is contest/letter (judge sweep 2026-12-09).
'''
REGIONAL = {"acm-icpc-2014-dhaka-live": "dhaka-2014", "icpcdhaka2015": "dhaka-2015", "icpc-dhaka-17": "dhaka-2017",
            "icpc-dhaka-18": "dhaka-2018", "icpc-dhaka-19-onsite-main": "dhaka-2019", "icpc-dhaka-20": "dhaka-2020",
            "dhaka-21-main": "dhaka-2021", "dhaka-22": "dhaka-2022"}
NEWSET = {"icpc-2014-pre": "dhaka-preliminary-2014", "icpc-dhaka-2016-preli": "dhaka-preliminary-2016",
          "icpc-dhaka-preli-2017": "dhaka-preliminary-2017", "icpc-dhaka-preli-18": "dhaka-preliminary-2018",
          "icpc-dhaka-19-preli": "dhaka-preliminary-2019", "icpc-dhaka-20-preli": "dhaka-preliminary-2020",
          "icpc-dhaka-21-preli": "dhaka-preliminary-2021", "icpc-dhaka-22-preli": "dhaka-preliminary-2022",
          "ncpc-uap-2016": "bangladesh-national-2016", "ncpc18": "bangladesh-national-2018"}
FROM_REGISTRY = {"dhaka-preliminary-2021": (4833, 2021), "dhaka-preliminary-2022": (5643, 2022)}


def page(slug: str, info: dict) -> tuple[str, str]:
    u = re.sub(r":80(?=/)", "", info[slug]["url"]).replace("http://", "https://")
    return u.rstrip("/"), info[slug]["as_of"]


def main() -> int:
    info = json.loads((HUNT / "contests.json").read_text())
    pairs = {}
    for line in (HUNT / "list.txt").read_text().split():
        sid, rest = line.split("|")
        for kv in rest.split(","):
            k, v = kv.split("=")
            pairs.setdefault(k.split("/")[0], {})[k] = v
    jp = ROOT / "judges.yaml"
    if "- id: codemarshal\n" not in jp.read_text():
        jp.write_text(jp.read_text().rstrip("\n") + "\n" + JUDGE)
    ser = cat.load_series()
    where = {c["id"]: (sid, c) for sid, d in ser.items() for c in d["contests"]}
    sn = json.loads((ROOT / "data" / "cms-shortnames.json").read_text())
    reg_rows = {b.split("\n")[0]: b for b in re.split(r"(?m)(?=^- cms_id: \d+$)", (ROOT / "registry" / "cms-triage.yaml").read_text())}
    touched, queue, links, made = set(), [], 0, []

    def add_page_source(cid: str, slug: str) -> None:
        sid, c = where[cid]
        u, t = page(slug, info)
        s, _new = cat.add_source(c, u, "problemset", judge="codemarshal", contains=["names"], as_of=t,
                                 note=f"the contest's problem list on CodeMarshal, \"{info[slug]['name']}\" (judge sweep {DAY})")
        cat.sort_sources(c)
        touched.add(sid)
        queue.append({"contest": cid, "kind": "problemset", "roles": ["problemset"], "url": u, "raw_url": u, "pivot": t[:8]})

    def link(slug: str, letter: str) -> dict:
        u, t = page(slug, info)
        return {"judge": "codemarshal", "url": u, "id": f"{slug}/{letter}", "as_of": t}

    # 3. registry -> catalogue
    for cid, (cms, year) in FROM_REGISTRY.items():
        if cid in where:
            continue
        block = reg_rows.get(f"- cms_id: {cms}")
        assert block, cms
        name = re.search(r'name: "?(.*?)"?\n', block).group(1)
        date = re.search(r"date: '(.*?)'", block).group(1)
        c = {"id": cid, "season": year + 1, "name": name, "date": date, "cms_ids": [cms], "parent": f"dhaka-{year}",
             "sources": [{"url": f"https://icpc.global/regionals/finder/{sn[str(cms)]}/standings", "roles": ["standings"]}],
             "provenance": [f"name, date and the contest it advances to from the ICPC CMS record {cms}",
                            f"in the triage registry as a preliminary until {DAY} (rulings: a round is a contest, and it enters the "
                            "catalogue when we hold something of it; its problem list is on CodeMarshal)"]}
        ser["dhaka-preliminary"]["contests"].append(c)
        where[cid] = ("dhaka-preliminary", c)
        queue.append({"contest": cid, "kind": "standings", "roles": ["standings"], "url": c["sources"][0]["url"],
                      "raw_url": c["sources"][0]["url"], "pivot": date.replace("-", "")})
        reg_rows.pop(f"- cms_id: {cms}")
        made.append(cid)
        touched.add("dhaka-preliminary")
    if made:
        (ROOT / "registry" / "cms-triage.yaml").write_text("".join(reg_rows.values()))
        d = ser["dhaka-preliminary"]
        d["contests"].sort(key=lambda x: int(x["id"].rsplit("-", 1)[1]))
        for a, b in zip(d["contests"], d["contests"][1:]):
            a["next"] = b["id"]
    # 1. regionals
    for slug, cid in REGIONAL.items():
        sid = cat.set_id_of(where[cid][1])
        p = ROOT / "problemsets" / f"{sid}.yaml"
        doc = yaml.safe_load(p.read_text())
        for key, pid in pairs.get(slug, {}).items():
            pr = next(x for x in doc["problems"] if x["id"].startswith("p-" + pid))
            js = pr.setdefault("judges", [])
            if not any(j["judge"] == "codemarshal" for j in js):
                js.append(link(slug, key.split("/")[1])); links += 1
        p.write_text(dump_set(doc))
        add_page_source(cid, slug)
    # 2. new sets
    for slug, cid in NEWSET.items():
        sid_, c = where[cid]
        if c.get("problems", {}).get("set"):
            continue
        probs = info[slug]["problems"]
        problems, letters = [], {}
        for letter, title in sorted(probs.items()):
            pid = "p-" + hashlib.sha1(f"{cid}|{letter}|{title}".encode()).hexdigest()[:8]
            letters[letter] = pid
            problems.append({"id": pid, "name": title, "judges": [link(slug, letter)]}); links += 1
        doc = {"id": cid, "count": len(problems), "contests": [{"contest": cid, "letters": letters}], "problems": problems}
        (ROOT / "problemsets" / f"{cid}.yaml").write_text(dump_set(doc))
        c["problems"] = {"set": cid}
        add_page_source(cid, slug)
    for sid in sorted(touched):
        ser[sid]["contests"] = [cat.normalise_contest(c) for c in ser[sid]["contests"]]
        cat.dump_series(sid, ser[sid], TOOL)
    (ARCH / "topup-codemarshal-2026-12-09.json").write_text(json.dumps({"generated": DAY, "queue": queue}, indent=1) + "\n")
    print(f"contests from the registry: {made}; {links} problem links; {len(queue)} sources queued; series {sorted(touched)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
