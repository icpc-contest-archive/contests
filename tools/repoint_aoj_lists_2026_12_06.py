#!/usr/bin/env python3
"""Aizu Online Judge: a contest's problem list is addressed by year, not by a number in the path.

judges.yaml gave AOJ's contest address as .../challenges/sources/ICPC/Regional/{id}. That is the form of
a PROBLEM address there; with AOJ's internal number of a contest in it (49, 50, ...) the judge answers
RESOURCE_NOT_EXIST_ERROR, in a browser too (rendered capture of 2026-12-06). The list of a year's regional
is at .../challenges/sources/ICPC/Regional?year=<year> (Fredrik opened year=1998 on 2026-12-06: it lists
the problems of 1998).

Every source on the old form moves to the year form (the year is the one the judge hunt recorded in the
note, "challenge year NNNN"); its link verdict is dropped, since it was of the wrong address; the old
address goes to data/removed-sources.json so that its copies never bring it back. judges.yaml gets the
year form. Writes ../archive/topup-replays-2026-12-06b.json for a rendered capture. Idempotent.

Usage: python3 tools/repoint_aoj_lists_2026_12_06.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "repoint_aoj_lists_2026_12_06.py"
OLD = "https://onlinejudge.u-aizu.ac.jp/challenges/sources/ICPC/Regional/"
NEW = "https://onlinejudge.u-aizu.ac.jp/challenges/sources/ICPC/Regional?year="


def main() -> int:
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    queue, n = [], 0
    for sid, doc in cat.load_series().items():
        changed = False
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                u = s["url"]
                if u.startswith(NEW):
                    queue.append({"contest": c["id"], "kind": "judge-aoj", "roles": list(s["roles"]), "url": u, "raw_url": u,
                                  "pivot": str(c.get("date") or "").replace("-", "")})
                if not (u.startswith(OLD) and "problemset" in s["roles"]):
                    continue
                m = re.search(r"challenge year (\d{4})", s.get("note") or "")
                if not m:
                    print(f"  left alone, no year in its note: {c['id']} {u}")
                    continue
                s["url"] = NEW + m.group(1)
                s.pop("url_state", None)
                s.pop("url_checked", None)
                s["note"] = (s["note"].rstrip() + f" Address corrected 2026-12-06: was {u}, the form of a problem address, "
                             "at which AOJ answers that nothing exists.")
                if u not in removed.setdefault(c["id"], []):
                    removed[c["id"]].append(u)
                queue.append({"contest": c["id"], "kind": "judge-aoj", "roles": list(s["roles"]), "url": s["url"], "raw_url": s["url"],
                              "pivot": str(c.get("date") or "").replace("-", "")})
                n += 1
                changed = True
        if changed:
            cat.dump_series(sid, doc, TOOL)
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    jp = ROOT / "judges.yaml"
    t = jp.read_text()
    old = "contest_url: " + OLD + "{id}"
    if old in t:
        jp.write_text(t.replace(old, "contest_url: " + NEW + "{id}"))
        print("judges.yaml: AOJ contest address is by year")
    (ROOT.parent / "archive" / "topup-replays-2026-12-06b.json").write_text(
        json.dumps({"generated": "2026-12-06", "queue": queue}, indent=1, ensure_ascii=False) + "\n")
    print(f"{n} sources moved to the year form; {len(queue)} addresses queued for a rendered capture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
