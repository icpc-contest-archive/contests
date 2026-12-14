#!/usr/bin/env python3
"""Loose single test or solution files (an input, an expected output, one judge's program) are not sources:
the rule of decision 56 since 2026-12-09 (apply_loose_test_files_2026_12_09.py; rule 6 of the census briefs).
The repo provenance pass of 2026-12-14 (plan zzzi) added 85 of them (cerc-2000's 'solved' page, the japan-2000
folder, scusa-2000's solutions page, South Pacific judges' programs, ...). They are taken off their contests
and moved to the plan's `left`; archives and documents are not touched. Idempotent.
Usage: python3 tools/drop_loose_files_2026_12_14.py"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "drop_loose_files_2026_12_14.py"
PLAN = ROOT / "data" / "published-documents-2026-12-08zzzi.json"
ARCH = re.compile(r"\.(zip|tar|tgz|gz|rar|7z|bz2|Z)$", re.I)


def loose(r):
    return (r.get("contains") and set(r["contains"]) <= {"data", "solutions"} and not ARCH.search(r["url"])
            and not r["url"].lower().endswith((".pdf", ".ps", ".doc", ".docx", ".html", ".htm", "/"))
            and re.search(r"/[^/?]+\.[A-Za-z0-9]{1,5}$", r["url"]))


def main() -> int:
    plan = json.loads(PLAN.read_text())
    out = [r for r in plan["added"] if loose(r)]
    if out:
        plan["added"] = [r for r in plan["added"] if not loose(r)]
        plan["left"] += [{"contest": r["contest"], "url": r["url"],
                          "why": "a loose single test or solution file, not a source (rule of 2026-12-09); taken off 2026-12-14"} for r in out]
        PLAN.write_text(json.dumps(plan, indent=1, ensure_ascii=False))
    gone = {(r["contest"], r["url"]) for r in json.loads(PLAN.read_text())["left"] if "loose single" in r["why"]}
    series = cat.load_series()
    touched, n = set(), 0
    for sid, d in series.items():
        for c in d["contests"]:
            keep = [s for s in c.get("sources") or [] if (c["id"], s["url"]) not in gone]
            if len(keep) != len(c.get("sources") or []):
                n += len(c["sources"]) - len(keep); c["sources"] = keep; touched.add(sid)
    for sid in sorted(touched):
        cat.dump_series(sid, series[sid], tool=TOOL)
    print(f"{len(out)} rows moved to left; {n} sources removed from {len(touched)} series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
