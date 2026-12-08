#!/usr/bin/env python3
"""Rulings of 2026-12-09 on the two boards the audit of 2026-12-08 held back.

- aec-2023: contest.ucup.ac 1522's board is the Universal Cup's re-run (Stage 23, 17-18 February 2024),
  759 teams; whether the onsite teams are among them is not known (no official list). Not results. The
  contest already cites the same judge's contest page as its problem list, so the board is dropped like
  the 17 replays of 2026-12-08 (data/removed-sources.json), and the problem list says what its board is.
- gran-premio-mexico-2026: Codeforces gym 106495 is the first round (1ra Fecha) only; the official
  standings combine the rounds. Under the rounds ruling of 2026-12-09 it is the round's own board:
  kept as results, `field: official`, `scope: round 1`, and the gym's problem list `scope: round 1`.

Usage: python3 tools/apply_board_rulings_2026_12_09.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_board_rulings_2026_12_09.py"
AEC_BOARD = "https://contest.ucup.ac/contest/1522/standings?v=1"
AEC_LIST = "https://contest.ucup.ac/contest/1522?v=1"
AEC_NOTE = ("its board (standings?v=1) shows the re-run's 759 teams; whether the onsite teams are among "
            "them is not known, so it is not cited as results (ruling of 2026-12-09)")
GP_BOARD = "https://codeforces.com/gym/106495/standings"
GP_LIST = "https://codeforces.com/gym/106495"
GP_NOTE = ("the first round (1ra Fecha) only; the official standings combine the rounds (ruling of "
           "2026-12-09: the round's own board)")


def note(s: dict, text: str) -> None:
    if text not in (s.get("note") or ""):
        s["note"] = f"{s['note']}; {text}" if s.get("note") else text


def main() -> int:
    ser = cat.load_series()
    rp = ROOT / "data" / "removed-sources.json"
    removed = json.loads(rp.read_text())
    done = []
    aec = ser["aec"]
    for c in aec["contests"]:
        if c["id"] != "aec-2023":
            continue
        keep = []
        for s in c.get("sources") or []:
            if s["url"] == AEC_BOARD:
                if s["url"] not in removed.setdefault(c["id"], []):
                    removed[c["id"]].append(s["url"])
                done.append("aec-2023 board dropped")
                continue
            if s["url"] == AEC_LIST:
                note(s, AEC_NOTE)
            keep.append(s)
        c["sources"] = keep
    gp = ser["gran-premio-mexico"]
    for c in gp["contests"]:
        if c["id"] != "gran-premio-mexico-2026":
            continue
        for s in c.get("sources") or []:
            if s["url"] == GP_BOARD:
                s["field"] = "official"
                s["scope"] = "round 1"
                note(s, GP_NOTE)
                done.append("gran-premio-mexico-2026 board: round 1")
            elif s["url"] == GP_LIST:
                s["scope"] = "round 1"
                done.append("gran-premio-mexico-2026 list: round 1")
    cat.dump_series("aec", aec, TOOL)
    cat.dump_series("gran-premio-mexico", gp, TOOL)
    rp.write_text(json.dumps(removed, indent=1, ensure_ascii=False) + "\n")
    ap = ROOT / "data" / "board-audit-2026-12-08.json"
    audit = json.loads(ap.read_text())
    rows = audit if isinstance(audit, list) else next(v for v in audit.values() if isinstance(v, list))
    for r in rows:
        if r.get("contest") == "aec-2023" and r.get("url") == AEC_BOARD:
            r["ruling"] = "2026-12-09: not results (re-run, no official list); dropped, the contest page is the problem list"
        if r.get("contest") == "gran-premio-mexico-2026" and r.get("url") == GP_BOARD:
            r["ruling"] = "2026-12-09: the first round's own board: field official, scope round 1"
    raw = ap.read_text()
    ap.write_text(json.dumps(audit, indent=1, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))
    print(done)
    return 0


if __name__ == "__main__":
    sys.exit(main())
