#!/usr/bin/env python3
"""Captures the replay bake publishes because of what their source is, not where they are filed.

The bake leaves out captures by artifact (problemset, problem, editorial, judge-*). A capture filed
under such an artifact is still a results document, report or team list when a contest cites its
address with one of those roles (ruling of 2026-12-05: every held result is published). This writes
the paths of such captures to data/publish-by-role.json; replay/tools/bake.py reads it.
An online judge's page that a contest cites as its problem set (the contest's problem list) is published
too (ruling of 2026-12-06), marked `judge_list`; the bake puts those in shard 4. Problem pages are not.
So is a problem-set page that holds only the problem names (`contains: [names]`, such as an archive's
index page of a set: the same test as a judge's list, 2026-12-06), marked `names_list`. Contests outside
the main list (registry/non-mainline.yaml) count too, and a judge's list or a names list is matched by its
address, whichever contest's folder its copy is filed under (2026-12-06).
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


def all_contests():
    for doc in cat.load_series().values():
        yield from doc["contests"]
    yield from cat.load_non_mainline()


def main() -> int:
    arch = Path(sys.argv[sys.argv.index("--archive") + 1]) if "--archive" in sys.argv else ROOT.parent / "archive"
    roles = {}
    for c in all_contests():
            for s in c.get("sources") or []:
                if PUBLIC & set(s.get("roles") or []):
                    roles[(c["id"], norm_key(s["url"]))] = sorted(PUBLIC & set(s["roles"]))
                    for p in s.get("archived") or []:
                        roles[("path", p)] = sorted(PUBLIC & set(s["roles"]))
    # an online judge's page that a contest cites as its problem set (the contest's problem list; ruling of
    # 2026-12-06): published, the copies the source names where it names any; a problem's own page is not
    lists, names, named = set(), set(), set()
    for c in all_contests():
            for s in c.get("sources") or []:
                if "problemset" not in (s.get("roles") or []):
                    continue
                if s.get("judge"):
                    lists.add(norm_key(s["url"]))
                elif (s.get("contains") or []) == ["names"]:
                    names.add(norm_key(s["url"]))
                else:
                    continue
                named.update(s.get("archived") or [])
    out = []
    for cap in json.loads((arch / "index.json").read_text())["captures"]:
        if cap.get("content_caveat") or not any(fnmatch.fnmatch(cap.get("artifact") or "", p) for p in EXCLUDED):
            continue
        r = roles.get(("path", cap["path"])) or roles.get((cap["contest"], norm_key(cap.get("url") or "")))
        if r:
            out.append({"path": cap["path"], "artifact": cap["artifact"], "roles": r})
        elif (cap.get("artifact") or "").startswith("judge-") and norm_key(cap.get("url") or "") in lists:
            ours = [p for p in named if p.startswith(cap["path"].rsplit("/", 2)[0] + "/")]
            if not ours or cap["path"] in named:
                out.append({"path": cap["path"], "artifact": cap["artifact"], "roles": ["problemset"], "judge_list": True})
        elif cap.get("artifact") == "problemset" and norm_key(cap.get("url") or "") in names:
            out.append({"path": cap["path"], "artifact": cap["artifact"], "roles": ["problemset"], "names_list": True})
    (ROOT / "data" / "publish-by-role.json").write_text(json.dumps({"captures": out}, indent=1) + "\n")
    print(f"{len(out)} captures to publish whatever their folder: {sum(1 for x in out if not x.get('judge_list') and not x.get('names_list'))} results, "
          f"reports or team lists, {sum(1 for x in out if x.get('judge_list'))} judges' problem lists, "
          f"{sum(1 for x in out if x.get('names_list'))} problem-set pages that list names -> data/publish-by-role.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
