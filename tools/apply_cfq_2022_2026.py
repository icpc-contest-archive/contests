#!/usr/bin/env python3
"""Fredrik's ruling of 2026-12-08: the ICPC Caribbean Finals (Qualifier) of 2022 to 2026 are mainline.

Each qualifies teams to the season's Caribbean Finals, which qualifies to the World Finals, like the 2020
and 2021 editions already in the catalogue. The five CMS ids (5535, 7556, 8950, 9402, 9828) leave the
triage registry, where they were `non-mainline` since the rulings of 2026-09-07, and become
caribbean-national-2022 to -2026 under caribbean-2022 to -2026. Each gets: the CMS record's name, date
and standings address; the MatCom Online Grader scoreboard and problem list of its "Real Contest"; and
a problem set of the 13 problems that contest lists, with MatCom links.

Writes ../archive/topup-cfq-2026-12-08.json (capture queue).
Usage: python3 tools/apply_cfq_2022_2026.py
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
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from mine_judge_links import SET_HEADER, Dumper, order_problem  # noqa: E402

TOOL = "apply_cfq_2022_2026.py"
DAY = "2026-12-08"
ROWS = ROOT.parent / "_hunt" / "judge-sweep-2026-12-08" / "matcom" / "matcom-problems.json"
CFQ = {2022: (5535, "2023-02-18", "6264"), 2023: (7556, "2023-09-23", "6269"), 2024: (8950, "2024-10-05", "6273"),
       2025: (9402, "2025-10-04", "6276"), 2026: (9828, "2026-10-03", "6280")}
WHY = ("in the triage registry as non-mainline from 2026-09-07 until 2026-12-08 (ruling: it qualifies to the season's "
       "Caribbean Finals, which qualifies to the World Finals)")


def slugs() -> dict[str, str]:
    """MatCom's own name part of each problem address, from the harvested problem-list pages."""
    out = {}
    for f in ROWS.parent.glob("problems*.html"):
        out.update(re.findall(r'href="/problem/(\d+)/([^"/]+)/"', f.read_text("utf-8", "replace")))
    return out


def main() -> int:
    rows = json.loads(ROWS.read_text())
    names = slugs()
    sn = json.loads((ROOT / "data" / "cms-shortnames.json").read_text())
    ser = cat.load_series()
    doc = ser["caribbean-national"]
    have = {c["id"] for c in doc["contests"]}
    queue, made = [], []
    for year, (cms, date, mog) in CFQ.items():
        cid = f"caribbean-national-{year}"
        if cid in have:
            continue
        probs = sorted((r for r in rows if r["contest_id"] == mog), key=lambda r: r["letter"])
        assert len(probs) == 13 and probs[0]["contest"].startswith(f"The {year} ICPC Caribbean Finals (Qualifier)"), (year, len(probs))
        sources = [
            {"url": f"https://matcomgrader.com/contest/standing/{mog}", "roles": ["scoreboard"],
             "note": f"MatCom Online Grader: \"{probs[0]['contest']}\" (judge sweep {DAY})"},
            {"url": f"https://icpc.global/regionals/finder/{sn[str(cms)]}/standings", "roles": ["standings"]},
            {"url": f"https://matcomgrader.com/contest/problems/{mog}", "roles": ["problemset"], "judge": "matcom",
             "contains": ["names"], "note": f"the contest's problem list on MatCom Online Grader (judge sweep {DAY})"},
        ]
        doc["contests"].append({
            "id": cid, "season": year + 1, "name": f"{year} ICPC Caribbean Finals (Qualifier)", "date": date,
            "cms_ids": [cms], "parent": f"caribbean-{year}", "sources": sources, "problems": {"set": cid},
            "provenance": [f"name, date and standings address from the ICPC CMS record {cms}, \"The {year} ICPC Caribbean Finals (Qualifier)\"",
                           f"scoreboard and problems from MatCom Online Grader contest {mog}, \"{probs[0]['contest']}\"", WHY]})
        problems, letters = [], {}
        for r in probs:
            pid = "p-" + hashlib.sha1(f"{cid}|{r['letter']}|{r['title']}".encode()).hexdigest()[:8]
            letters[r["letter"]] = pid
            problems.append(order_problem({"id": pid, "name": r["title"], "judges": [
                {"judge": "matcom", "url": f"https://matcomgrader.com/problem/{r['id']}/{names[r['id']]}/", "id": r["id"]}]}))
        sdoc = {"id": cid, "count": 13, "contests": [{"contest": cid, "letters": letters}], "problems": problems}
        (ROOT / "problemsets" / f"{cid}.yaml").write_text(SET_HEADER + yaml.dump(sdoc, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100))
        for s in sources:
            queue.append({"contest": cid, "kind": s["roles"][0], "roles": s["roles"], "url": s["url"], "raw_url": s["url"], "pivot": date.replace("-", "")})
        made.append((cid, cms))
    doc["contests"].sort(key=lambda x: int(x["id"].rsplit("-", 1)[1]))
    for a, b in zip(doc["contests"], doc["contests"][1:]):
        a["next"] = b["id"]
    doc["contests"] = [cat.normalise_contest(c) for c in doc["contests"]]
    cat.dump_series("caribbean-national", doc, TOOL)
    p = ROOT / "registry" / "cms-triage.yaml"
    drop = {f"- cms_id: {cms}\n" for _, cms in made}
    blocks = re.split(r"(?m)(?=^- cms_id: \d+$)", p.read_text())
    p.write_text("".join(b for b in blocks if not any(b.startswith(d) for d in drop)))
    (ARCH / "topup-cfq-2026-12-08.json").write_text(json.dumps({"generated": DAY, "queue": queue}, indent=1) + "\n")
    print(f"added {[c for c, _ in made]}; {len(queue)} sources queued")
    return 0


if __name__ == "__main__":
    sys.exit(main())
