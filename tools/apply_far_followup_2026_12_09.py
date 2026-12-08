#!/usr/bin/env python3
"""After the capture of the far-from-time snapshots (2026-12-09).

1. Wayback copies replaced by complete snapshots (archive, 2026-12-04): the source's as_of still named
   the snapshot that the Wayback Machine holds cut at 1 or 5 MiB. as_of moves to the snapshot actually held,
   which is put first in `archived`.
2. scusa-2001: the snapshot of the bare /problems/ URL answers 404; the same snapshot of
   /problems/index.html is held and is the same file as our copy.
3. seerc-2022: acm.ro/results.htm is held only cut at 1 MiB at its time; the complete document (links made
   relative) is held from its new home, https://seerc.icpc.global/2022/results.htm.

Usage: python3 tools/apply_far_followup_2026_12_09.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT.parent / "archive"
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_far_followup_2026_12_09.py"
SCUSA = ("scusa-2001", "https://acm2001.scusa.lsu.edu/problems/",
         "scusa/scusa-2001/problemset/20240221-wayback-168a8cdc/index.html",
         "the Wayback snapshot of 20240221143451 is held from /problems/index.html (the bare URL answers 404)")
SEERC = ("seerc-2022", "http://acm.ro/results.htm",
         "seerc/seerc-2022/standings/20230204-wayback-7f5a3905/results.htm",
         "the Wayback Machine holds the snapshot of the time only up to 1 MiB; the complete document is held "
         "from its new home, https://seerc.icpc.global/2022/results.htm (seen 2026-12-09)")


def add_note(s: dict, note: str) -> None:
    if note not in (s.get("note") or ""):
        s["note"] = f"{s['note']}; {note}" if s.get("note") else note


def replaced() -> dict:
    out = {}
    for line in Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/replaced.txt").read_text().split():
        p = ARCHIVE / line
        m = json.loads(p.read_text())
        r = m.get("replaced") or {}
        if r.get("wayback_timestamp") and m.get("wayback_timestamp"):
            out[str(p.parent.relative_to(ARCHIVE))] = (r["wayback_timestamp"], m["wayback_timestamp"],
                                                      "5 MiB" if r.get("size") == 5242880 else "1 MiB")
    return out


def main() -> int:
    rep = replaced()
    n = {"as_of": 0, "scusa": 0, "seerc": 0}
    for sid, doc in cat.load_series().items():
        changed = False
        for c in (doc.get("contests") or []) + (doc.get("non_mainline_contests") or []):
            for s in c.get("sources") or []:
                arch = s.get("archived") or []
                for p in arch:
                    old_new = rep.get(p.rsplit("/", 1)[0])
                    if old_new and s.get("as_of") == old_new[0]:
                        s["as_of"] = old_new[1]
                        s["archived"] = [p] + [q for q in arch if q != p]
                        add_note(s, f"as_of moved 2026-12-09 from {old_new[0]} (held only cut at {old_new[2]}) "
                                    f"to the complete snapshot")
                        n["as_of"] += 1
                        changed = True
                        break
                for key, (cid, url, path, note) in (("scusa", SCUSA), ("seerc", SEERC)):
                    if c["id"] == cid and s["url"] == url and path not in arch:
                        s["archived"] = [path] + list(s.get("archived") or [])
                        add_note(s, note)
                        n[key] += 1
                        changed = True
        if changed:
            cat.dump_series(sid, doc, TOOL)
    print(n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
