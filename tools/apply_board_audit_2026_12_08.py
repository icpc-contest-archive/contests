#!/usr/bin/env python3
"""Results boards held on online judges and board sites, read against the official results (2026-12-08).

Fredrik, 2026-12-08 (option A): every results source on a judge or board site was read against the
official results and called official, mixed (the contest's teams among online ones), replay (online
participants, not the contest's field), another contest, or unsure. Only replays and boards of another
contest are changed here, and every board says which it is (`field:`):
- a replay loses its results role. Where the contest already cites the judge's own contest page as its
  problem list, the board adds nothing and is dropped; otherwise a board that shows the problems stays
  as the judge's problem list (role problemset).
- a board of another contest, or a page with no standings, is dropped.
- every board kept says whose teams it shows: `field: official`, `merged` (the contest's teams with
  their official results among a replay's participants; kept as results, ruling of 2026-12-08) or
  `replay` (kept as the problem list). Held back and unsure boards get no `field`.
Dropped sources are listed in data/removed-sources.json. Every verdict is kept in
data/board-audit-2026-12-08.json. Idempotent.

Usage: python3 tools/apply_board_audit_2026_12_08.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_board_audit_2026_12_08.py"
AUDIT = ROOT.parent / "_describe" / "boards-2026-12-08"
RESULT_ROLES = {"scoreboard", "frozen_scoreboard", "standings", "rankings", "winners", "teams"}
NOTE_RE = "board audit 2026-12-08: a replay held on the judge, not the contest's results; kept as the judge's problem list"

# Called by the readers, with these changes after checking:
#   aec-2023 (ucup 1522) is held back: the board may hold the onsite teams among the Universal Cup ones,
#   and there is no official list to tell; gran-premio-mexico-2026 is one date of the same contest, not
#   another contest, and is held back too; tunisia-2024 (a "My submissions" page of the 2022 gym, no
#   standings) is another contest's page.
HOLD = {"aec-2023", "gran-premio-mexico-2026"}
ALSO_OTHER = {("tunisia-2024", "https://codeforces.com/gym/105020/my")}
# Replays with no problem list of their own on the judge: the board stays as the problem list.
KEEP_AS_LIST = {("thailand-national-2025", "https://codeforces.com/gym/106069/standings"),
                ("vietnam-national-2018", "https://open.kattis.com/contests/b256wf/standings")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    res = []
    for b in range(1, 5):
        res += json.loads((AUDIT / f"batch{b}.result.json").read_text())
    res.sort(key=lambda r: r["n"])
    verdict = {}
    for r in res:
        v = r["verdict"]
        if (r["contest"], r["url"]) in ALSO_OTHER:
            v = "other-contest"
        if r["contest"] in HOLD and v in ("replay", "other-contest"):
            v = "unsure"
        verdict[(r["contest"], r["url"])] = v
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    dropped, relisted, fielded = [], [], []
    for sid, doc in cat.load_series().items():
        changed = False
        for c in doc["contests"]:
            keep = []
            for s in c.get("sources") or []:
                v = verdict.get((c["id"], s["url"]))
                f = {"official": "official", "mixed": "merged"}.get(v) if set(s["roles"]) & RESULT_ROLES else None
                if (c["id"], s["url"]) in KEEP_AS_LIST and "problemset" in s["roles"] and not set(s["roles"]) & RESULT_ROLES:
                    f = "replay"
                if f and s.get("field") != f:
                    s["field"] = f
                    fielded.append((c["id"], s["url"], f))
                    changed = True
                if v not in ("replay", "other-contest") or not set(s["roles"]) & RESULT_ROLES:
                    keep.append(s)
                    continue
                changed = True
                rest = [x for x in s["roles"] if x not in RESULT_ROLES]
                if v == "replay" and (c["id"], s["url"]) in KEEP_AS_LIST:
                    s["roles"] = sorted(set(rest) | {"problemset"})
                    s["field"] = "replay"
                    s["note"] = NOTE_RE
                    relisted.append((c["id"], s["url"]))
                    keep.append(s)
                elif rest:
                    s["roles"] = rest
                    keep.append(s)
                else:
                    dropped.append((c["id"], s["url"], v))
                    if s["url"] not in removed.setdefault(c["id"], []):
                        removed[c["id"]].append(s["url"])
            c["sources"] = keep
            if changed:
                cat.sort_sources(c)
        if changed and not args.dry_run:
            cat.dump_series(sid, doc, TOOL)
    for cid, u, v in dropped:
        print(f"dropped ({v}): {cid} {u}")
    for cid, u in relisted:
        print(f"now the judge's problem list: {cid} {u}")
    for f in ("official", "merged", "replay"):
        print(f"field: {f}: {sum(1 for x in fielded if x[2] == f)} boards")
    if args.dry_run:
        return 0
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    out = [{"contest": r["contest"], "url": r["url"], "verdict": verdict[(r["contest"], r["url"])],
            "reader_verdict": r["verdict"], "board_title": r.get("board_title"), "board_teams": r.get("board_teams"),
            "official_teams": r.get("official_teams"), "examples": r.get("examples"), "why": r.get("why")} for r in res]
    (ROOT / "data" / "board-audit-2026-12-08.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
