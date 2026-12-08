#!/usr/bin/env python3
"""The five unsure boards of the audit of 2026-12-08, read in a signed-in browser on 2026-12-09.

- asia-east-online-1-2023 (gym 104639, 2,306 rows): the rows that are not virtual (#) or practice (*) are
  school teams named as ICPC China registers them ("school - team - members"); virtual participants
  are ranked among them. No official list to compare. merged.
- south-russia-qualification-2018 (gym 101911, 3,042 rows): the qualification's own teams (Saratov SU,
  Innopolis U, Togliatti SU, ...) among virtual participants (#). No official list to compare. merged.
- taiwan-online-2025 (gym 106084, 2,915 rows): the official teams with the official scores (fruit_advantages
  11/995, LionKingGrandPa 10/635, revoNTUlet 9/402, ... as the CMS standings) among virtual participants.
  merged.
- vietnam-national-first-round-2014 (gym 100499, 899 rows): an open mirror: handles and teams from many
  countries; the few Vietnamese teams score differently from the CMS standings (PTIT.FLASH 5/483 on the
  gym, 4/568 official). replay, kept as the judge's problem list (the contest cites no other).
- vietnam-national-2021 (VNOJ icpc21_national/ranking/): empty, live and in the only copy (0 accepted);
  VNOJ's "Official Rankings" link leads to icpcvn.github.io/2021/national/scoreboard.html, which the
  contest already cites. Dropped (ruling of 2026-12-06 on empty sources).

Usage: python3 tools/apply_board_unsure_2026_12_09.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_board_unsure_2026_12_09.py"
MERGED = {
    ("asia-east-online-1-2023", "https://codeforces.com/gym/104639/standings"):
        "board audit 2026-12-09: school teams as registered (school - team - members) among virtual "
        "participants (#); no official list to compare",
    ("south-russia-qualification-2018", "https://codeforces.com/gym/101911/standings"):
        "board audit 2026-12-09: the qualification's teams among virtual participants (#); no official "
        "list to compare",
    ("taiwan-online-2025", "https://codeforces.com/gym/106084/standings"):
        "board audit 2026-12-09: the official teams with the official scores among virtual participants (#)",
}
REPLAY = ("vietnam-national-first-round-2014", "https://codeforces.com/gym/100499/standings/")
REPLAY_NOTE = ("board audit 2026-12-09: an open mirror (handles and teams from many countries), not the "
               "contest's results; kept as the judge's problem list")
DROP = ("vietnam-national-2021", "https://oj.vnoi.info/contest/icpc21_national/ranking/")
RESULT_ROLES = {"scoreboard", "standings", "rankings"}
AUDIT_RULING = {
    k: "2026-12-09: merged (read in a signed-in browser)" for k in MERGED
}
AUDIT_RULING[REPLAY] = "2026-12-09: replay (open mirror); kept as the judge's problem list"
AUDIT_RULING[DROP] = "2026-12-09: empty board; dropped (the official ranking it links to is cited)"


def note(s: dict, text: str) -> None:
    if text not in (s.get("note") or ""):
        s["note"] = f"{s['note']}; {text}" if s.get("note") else text


def main() -> int:
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    done = []
    for sid, doc in cat.load_series().items():
        changed = False
        for c in doc["contests"]:
            keep, here = [], False
            for s in c.get("sources") or []:
                k = (c["id"], s["url"])
                if k in MERGED:
                    s["field"] = "merged"
                    note(s, MERGED[k])
                    done.append(("merged",) + k)
                    changed = here = True
                elif k == REPLAY:
                    s["roles"] = sorted((set(s["roles"]) - RESULT_ROLES) | {"problemset"})
                    s["field"] = "replay"
                    note(s, REPLAY_NOTE)
                    done.append(("replay",) + k)
                    changed = here = True
                elif k == DROP:
                    if s["url"] not in removed.setdefault(c["id"], []):
                        removed[c["id"]].append(s["url"])
                    done.append(("dropped",) + k)
                    changed = here = True
                    continue
                keep.append(s)
            c["sources"] = keep
            if here:
                cat.sort_sources(c)
        if changed:
            cat.dump_series(sid, doc, TOOL)
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    ap = ROOT / "data" / "board-audit-2026-12-08.json"
    raw = ap.read_text()
    audit = json.loads(raw)
    for r in audit:
        k = (r.get("contest"), r.get("url"))
        if k in AUDIT_RULING:
            r["ruling"] = AUDIT_RULING[k]
    ap.write_text(json.dumps(audit, indent=1, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))
    for d in done:
        print(*d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
