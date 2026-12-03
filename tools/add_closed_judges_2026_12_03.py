#!/usr/bin/env python3
"""Three dead judges become closed judges, with their problem links (decision 47, applied 2026-12-03).

HIT's judge (acm.hit.edu.cn/hoj), BZOJ (lydsy.com) and Fuzhou University's judge (acm.fzu.edu.cn) are
gone; the Wayback Machine holds problem pages of each. data/closed-judge-links-2026-12-03.json lists
the pages whose source line names a catalogue contest and year and whose title is in that contest's
set. Each becomes a judge link on the problem, in every set that lists the problem, with the snapshot
that was read as `as_of`. CSU's and HRBUST's pages gave no match and are not registered.
Run once from the contests repo root (it can be run again); validate afterwards.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402

JUDGES = '''- id: hit
  name: HIT Online Judge
  short: HIT
  url: http://acm.hit.edu.cn/hoj/
  problem_url: http://acm.hit.edu.cn/hoj/problem/view?id={id}
  status: closed
  statements: true
  submissions: false
  notes: The judge of the Harbin Institute of Technology. The site is gone; problem pages survive in Wayback snapshots. Each page has a Source line
    naming the contest and year ("ACM ICPC Central European Regional 1999"); the links here are the pages whose source and title match a problem
    of that contest (data/closed-judge-links-2026-12-03.json).
- id: bzoj
  name: BZOJ (lydsy.com)
  short: BZOJ
  url: https://www.lydsy.com/JudgeOnline/
  problem_url: https://www.lydsy.com/JudgeOnline/problem.php?id={id}
  status: closed
  statements: true
  submissions: false
  notes: A Chinese judge, mostly of olympiad problems, with statements in Chinese; a problem's origin is a tag before its title ("[Neerc2016]").
    The site is gone and many of its late snapshots hold only a notice; the links here are the snapshots that show the problem.
- id: fzu
  name: Fuzhou University Online Judge
  short: FZU
  url: http://acm.fzu.edu.cn/
  problem_url: http://acm.fzu.edu.cn/problem.php?pid={id}
  status: closed
  statements: true
  submissions: false
  notes: The site is gone; problem pages survive in Wayback snapshots, each with a Source line.
'''


def main() -> int:
    data = json.loads((ROOT / "data" / "closed-judge-links-2026-12-03.json").read_text())
    jp = ROOT / "judges.yaml"
    t = jp.read_text()
    if "- id: hit\n" not in t:
        jp.write_text(t.rstrip("\n") + "\n" + JUDGES)
    by_pid: dict[str, list[dict]] = {}
    for link in data["links"]:
        by_pid.setdefault(link["problem"], []).append(link)
    n_links = n_sets = 0
    for p in sorted((ROOT / "problemsets").glob("*.yaml")):
        d = yaml.safe_load(p.read_text())
        changed = False
        for pr in d.get("problems") or []:
            for link in by_pid.get(pr["id"], []):
                js = pr.setdefault("judges", [])
                if any(j["judge"] == link["judge"] and j.get("id") == link["id"] for j in js):
                    continue
                js.append({"judge": link["judge"], "url": link["url"], "id": link["id"], "as_of": link["as_of"]})
                changed = True
                n_links += 1
        if changed:
            p.write_text(dump_set(d))
            n_sets += 1
    print(f"{n_links} judge links added in {n_sets} sets ({len(data['links'])} matches)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
