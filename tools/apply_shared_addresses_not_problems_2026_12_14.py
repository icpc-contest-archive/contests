#!/usr/bin/env python3
"""An address several problems of a set share is the set's, not one problem's (2026-12-14).

tools/problem_sources_from_judge_copies.py gave the role `problem`, and the first problem's letter, to
  - the contest's page on CodeMarshal, which every problem of the set names as its page (it holds the
    problem names; commit 90ac7178 took the role off 13 such pages from the description rounds), and
  - the statement file of a whole set (a Codeforces gym's PDF), refiled as the set's on 2026-11-27.
The tool no longer does. This takes the role and the letter off the sources that still carry them:
a source that is a `problemset` source too, at an address two or more problems of the set name.

Safe to run again.  Usage: python3 tools/apply_shared_addresses_not_problems_2026_12_14.py [--write]
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_shared_addresses_not_problems_2026_12_14.py"


def main() -> int:
    write = "--write" in sys.argv
    ser = cat.load_series()
    where = {c["id"]: (sid, c) for sid, d in ser.items() for c in d["contests"]}
    touched, n = set(), 0
    for f in sorted((ROOT / "problemsets").glob("*.yaml")):
        doc = yaml.safe_load(f.read_text())
        links = [j for p in doc.get("problems") or [] for j in p.get("judges") or []]
        pages = Counter(j["url"] for j in links if j.get("url") and not j.get("statement_url"))
        files = Counter(j["statement_url"] for j in links if j.get("statement_url"))
        shared = [(u, "the contest's page") for u, k in pages.items() if k > 1] + [(u, "the set's statement file") for u, k in files.items() if k > 1]
        for addr, what in shared:
            for m in doc.get("contests") or []:
                if m["contest"] not in where:
                    continue
                sid, c = where[m["contest"]]
                s = cat.find_source(c, addr)
                if s is None or "problem" not in s["roles"] or "problemset" not in s["roles"]:
                    continue
                s["roles"] = [r for r in s["roles"] if r != "problem"]
                letter = s.pop("problem", None)
                print(f"{m['contest']}: {what}, role problem" + (f" and letter {letter}" if letter else "") + f" taken off  {addr}")
                touched.add(sid)
                n += 1
    if write:
        for sid in sorted(touched):
            cat.dump_series(sid, ser[sid], TOOL)
    print(f"{n} sources in {len(touched)} series" + (" (written)" if write else " (dry run; --write to apply)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
