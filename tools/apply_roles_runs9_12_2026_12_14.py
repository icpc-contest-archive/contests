#!/usr/bin/env python3
"""Apply the role corrections of the description rounds run9 to run12 (2026-12-12/14).

data/describe/<run>/second-reading.json has one row per source whose reader did not simply confirm the catalogue. The
rows with verdict `correct` say the source's roles are not what its copy is, and give the roles the copy shows. Every
one of these was written by one reader against the copy and checked by a second reader against the same copy (the
REVISE step of tools/describe_revise_agent.md), so the rows read with high confidence take the reader's roles here, with
one provenance line `<url> is now <roles> (was <roles>): <what the copy is> (...)`, as tools/apply_facts_run8_2026_12_12.py
did for run8.
A source that loses the problem role loses its problem letter (`problem:`) too, as tools/validate.py wants.

Held (listed in the report, not applied):
  - rows read with medium or low confidence;
  - rows whose reader left the source no role at all (a copy that is no document of the contest is handled with the
    wrong copies, not here);
  - rows whose source is gone or no longer has the roles the reader saw (the catalogue changed since the reading).
The other verdicts (wrong-contest, not-the-document, cannot-tell, confirm) are not applied here.

Report: data/roles-runs9-12-2026-12-14.json. Idempotent: a second run changes nothing.

Usage: python3 tools/apply_roles_runs9_12_2026_12_14.py [--write]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from apply_facts_run7_2026_12_11 import add_line  # noqa: E402
from catalogue import dump_series, load_series  # noqa: E402

TOOL = "apply_roles_runs9_12_2026_12_14.py"
RUNS = {"run9-2026-12-12": "2026-12-12", "run10-2026-12-12": "2026-12-12", "run11-2026-12-12": "2026-12-14",
        "run12-2026-12-12": "2026-12-14"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    rows = []
    for run in RUNS:
        for r in json.loads((ROOT / "data" / "describe" / run / "second-reading.json").read_text()):
            if r["verdict"] == "correct":
                rows.append({**r, "run": run})
    series = load_series()
    where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
    done, held, touched = [], [], set()
    for r in rows:
        cid, url, new = r["contest"], r["url"], [x for x in r["roles"] if x]
        base = {"contest": cid, "url": url, "run": r["run"], "read_as": r["catalogue_roles"], "roles": new,
                "confidence": r["confidence"], "why": r["evidence"]}
        if r["confidence"] != "high":
            held.append({**base, "held": f"read with {r['confidence']} confidence"}); continue
        if not new:
            held.append({**base, "held": "the reader left the source no role"}); continue
        if cid not in where:
            held.append({**base, "held": "no such contest any more"}); continue
        sid, c = where[cid]
        s = next((x for x in c.get("sources") or [] if x["url"] == url), None)
        if s is None:
            held.append({**base, "held": "no such source any more"}); continue
        if s["roles"] == new:
            continue
        if s["roles"] != r["catalogue_roles"]:
            held.append({**base, "held": f"roles now {s['roles']}, read as {r['catalogue_roles']}"}); continue
        was = list(s["roles"])
        s["roles"] = new
        if "problem" not in new and "problem" in s:
            del s["problem"]  # a problem letter belongs on a problem source only (tools/validate.py)
        what = r["evidence"].strip().rstrip(".")
        line = (f"{url} is now {'/'.join(new)} (was {'/'.join(was)}): {what} (description round {r['run']}, second "
                f"reading; applied 2026-12-14)")
        add_line(c, line)
        touched.add(sid)
        done.append({**base, "was": was, "line": line})
    print(f"{len(rows)} rows: {len(done)} roles corrected, {len(held)} held; {len(touched)} series files")
    if not a.write:
        for x in done:
            print(" ", x["contest"], x["url"][:70], x["was"], "->", x["roles"])
        for x in held:
            print("  HELD", x["contest"], x["url"][:70], x["held"])
        return 0
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
    out = ROOT / "data" / "roles-runs9-12-2026-12-14.json"
    out.write_text(json.dumps({"runs": list(RUNS), "applied": done, "held": held}, indent=1, ensure_ascii=False) + "\n")
    print(f"written: {len(touched)} series files, {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
