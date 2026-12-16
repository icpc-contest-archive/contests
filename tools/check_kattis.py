#!/usr/bin/env python3
"""Compare the catalogue's uuids and short names with a Kattis export. Local only: the export is never committed.

  python3 tools/check_kattis.py <export.jsonl>      (problem_name, title, source, problem_uuid per line)

Reports, for every problem (unused and practice ones too):
  name differs   the problem is on Kattis under another short name (names with a prefix, `oldkattis.x`, do not count)
  name taken     the short name belongs to a different problem on Kattis
  uuid differs   the problem's Kattis link leads to a problem with another uuid
Exit status 1 when there is anything to report.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import load_sets  # noqa: E402


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    kattis = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8") if line.strip()]
    by_uuid = {k["problem_uuid"]: k["problem_name"] for k in kattis}
    by_name = {k["problem_name"]: k["problem_uuid"] for k in kattis}
    found: dict[str, set] = {"name differs": set(), "name taken": set(), "uuid differs": set()}
    for sid, doc in sorted(load_sets().items()):
        for p in [p for sec in ("problems", "unused", "practice") for p in doc.get(sec) or []]:
            uuid, short = p.get("uuid"), p.get("short_name")
            theirs = by_uuid.get(uuid)
            if theirs and "." in theirs:  # `oldkattis.x`, `contest.x`: not a name of the problem itself
                theirs = None
            if theirs and short and short != theirs:
                found["name differs"].add((sid, p["id"], short, theirs))
            elif not theirs and short in by_name:
                found["name taken"].add((sid, p["id"], short, by_name[short]))
            for j in p.get("judges") or []:
                if j["judge"] == "kattis" and "open.kattis.com" in j["url"] and by_name.get(j.get("id"), uuid) != uuid:
                    found["uuid differs"].add((sid, p["id"], uuid or "none", by_name[j["id"]]))
    for kind, rows in found.items():
        for r in sorted(rows):
            print(f"{kind}: {' '.join(r)}")
        print(f"{len({r[1] for r in rows})} problems: {kind}", file=sys.stderr)
    return 1 if any(found.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
