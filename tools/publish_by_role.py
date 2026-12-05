#!/usr/bin/env python3
"""Captures the replay bake publishes because of what their source is, not where they are filed.

The bake leaves out captures by artifact (problemset, problem, editorial, judge-*). A capture filed
under such an artifact is still a results document, report or team list when a contest cites its
address with one of those roles (ruling of 2026-12-05: every held result is published). This writes
the paths of such captures to data/publish-by-role.json; replay/tools/bake.py reads it.
Usage: python3 tools/publish_by_role.py [--archive ../archive]
"""
import fnmatch
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from content_check_pack import norm_key  # noqa: E402

PUBLIC = {"scoreboard", "frozen_scoreboard", "standings", "rankings", "winners", "teams", "report"}
EXCLUDED = ("problemset", "problem", "editorial", "judge-*")


def main() -> int:
    arch = Path(sys.argv[sys.argv.index("--archive") + 1]) if "--archive" in sys.argv else ROOT.parent / "archive"
    roles = {}
    for doc in cat.load_series().values():
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                if PUBLIC & set(s.get("roles") or []):
                    roles[(c["id"], norm_key(s["url"]))] = sorted(PUBLIC & set(s["roles"]))
                    for p in s.get("archived") or []:
                        roles[("path", p)] = sorted(PUBLIC & set(s["roles"]))
    out = []
    for cap in json.loads((arch / "index.json").read_text())["captures"]:
        if cap.get("content_caveat") or not any(fnmatch.fnmatch(cap.get("artifact") or "", p) for p in EXCLUDED):
            continue
        r = roles.get(("path", cap["path"])) or roles.get((cap["contest"], norm_key(cap.get("url") or "")))
        if r:
            out.append({"path": cap["path"], "artifact": cap["artifact"], "roles": r})
    (ROOT / "data" / "publish-by-role.json").write_text(json.dumps({"captures": out}, indent=1) + "\n")
    print(f"{len(out)} captures filed under a left-out artifact are results, reports or team lists -> data/publish-by-role.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
