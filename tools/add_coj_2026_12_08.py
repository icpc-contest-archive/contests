#!/usr/bin/env python3
"""COJ, the Caribbean Online Judge (coj.uci.cu, dead), becomes a closed judge with its problem links
(judge sweep of 2026-12-08).

COJ's problem pages name the problem's author, not its source contest, so its Wayback snapshots were
matched by runs of neighbouring problem numbers (tools/match_judge_groups.py --runs): a set is matched
when at least 4 of its titles, covering at least 60% of it, sit within a stretch of numbers twice the
set's size. Each link names the snapshot that was read (`as_of`); the address is the page as the
Machine holds it, without port or session id. Reads _hunt/judge-sweep-2026-12-08/coj/{rows.json,list.txt}
(or the -partial files) and writes data/judge-links-2026-12-08/coj.json.
Run from the contests repo root (it can be run again); validate afterwards.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

HUNT = ROOT.parent / "_hunt" / "judge-sweep-2026-12-08" / "coj"
JUDGE = '''- id: coj
  name: COJ (Caribbean Online Judge, Universidad de las Ciencias Informáticas, Havana)
  short: COJ
  url: http://coj.uci.cu/
  problem_url: http://coj.uci.cu/24h/problem.xhtml?pid={id}
  contest_url: http://coj.uci.cu/contest/contestview.xhtml?cid={id}
  status: closed
  statements: true
  submissions: false
  notes: The judge of the ICPC Caribbean community, run by the University of Informatics Sciences (UCI) in Havana from 2010; it hosted the
    Caribbean national contests and many Latin American contests, and held copies of regional sets. The site is gone. The Wayback Machine
    holds 769 of its problem pages; they name the author, not the source contest, so the links here were matched by runs of neighbouring
    problem numbers (data/judge-links-2026-12-08/coj.json). The snapshots of its contest pages show no problem list.
'''


def main() -> int:
    rows_f = HUNT / "rows.json" if (HUNT / "rows.json").exists() else HUNT / "rows-partial.json"
    list_f = HUNT / "list.txt" if (HUNT / "list.txt").exists() else HUNT / "list-partial.txt"
    snaps = {}
    for u, t in json.loads((HUNT / "cdx-problem.json").read_text())[1:]:
        m = re.search(r"[?&](?:pid|abb)=(\d+)", u)
        if m:
            key = ("lang=en" in u, t)
            if m.group(1) not in snaps or key > snaps[m.group(1)][2]:
                snaps[m.group(1)] = (t, u, key)
    rows = {r["id"]: r for r in json.loads(rows_f.read_text())}
    links = []
    for line in list_f.read_text().split():
        sid, rest = line.split("|")
        for kv in rest.split(","):
            num, pid = kv.split("=")
            t, u, _ = snaps[num]
            u = re.sub(r";jsessionid=[0-9A-F]+", "", re.sub(r":80(?=/)", "", u))
            links.append({"set": sid, "problem": "p-" + pid, "id": num, "url": u, "as_of": t, "title": rows[num]["title"]})
    out = ROOT / "data" / "judge-links-2026-12-08" / "coj.json"
    out.write_text(json.dumps({"_about": "COJ problem pages (Wayback snapshots) matched to catalogue problems by title within runs of "
                                         "neighbouring problem numbers; written by tools/add_coj_2026_12_08.py", "links": links},
                              indent=1, ensure_ascii=False) + "\n")
    jp = ROOT / "judges.yaml"
    t = jp.read_text()
    if "- id: coj\n" not in t:
        jp.write_text(t.rstrip("\n") + "\n" + JUDGE)
    by_set: dict[str, list[dict]] = {}
    for link in links:
        by_set.setdefault(link["set"], []).append(link)
    n = 0
    for sid, ls in sorted(by_set.items()):
        p = ROOT / "problemsets" / f"{sid}.yaml"
        d = yaml.safe_load(p.read_text())
        probs = {pr["id"]: pr for pr in d.get("problems") or []}
        for link in ls:
            pr = next(v for k, v in probs.items() if k.startswith(link["problem"]))
            js = pr.setdefault("judges", [])
            if not any(j["judge"] == "coj" and j.get("id") == link["id"] for j in js):
                js.append({"judge": "coj", "url": link["url"], "id": link["id"], "as_of": link["as_of"]})
                n += 1
        p.write_text(dump_set(d))
    print(f"coj: {n} links added in {len(by_set)} sets (from {rows_f.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
