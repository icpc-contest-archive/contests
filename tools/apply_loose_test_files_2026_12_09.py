#!/usr/bin/env python3
"""Loose test files on maratona.sbc.org.br are recorded by a note, not as sources (ruling of 2026-12-09).

data/loose-test-files-2026-12-09.json lists, per contest and linking page, the single test files the
organisers' site publishes outside any archive (inputs, expected outputs, a few judge solutions): 242
files of 12 contests. Fredrik's ruling ("Agreed" to option B): the documents become sources, the loose
test files do not; the contest carries one note saying how many there are and where, as for team
submissions (ruling 7 of decision 56). The note goes on the contest's source that is the nearest page
above the files (the year's page, or the first phase's page); `.dat` files in a site's results folder are
the judge's export and are left out of the count.
Idempotent. Usage: python3 tools/apply_loose_test_files_2026_12_09.py
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_loose_test_files_2026_12_09.py"
MARK = "loose test files"


def main() -> int:
    plan = json.loads((ROOT / "data" / "loose-test-files-2026-12-09.json").read_text())["groups"]
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    per = defaultdict(list)
    for g in plan:
        per[g["contest"]] += [u for u in g["files"] if not u.endswith(".dat")]
    repo = {g["contest"]: g["repo"] for g in plan}
    touched, n = set(), 0
    for cid, files in sorted(per.items()):
        if not files:
            continue
        c = byid[cid]
        if any(MARK in (s.get("note") or "") for s in cat.sources(c)):
            continue
        year = re.search(r"/hist/(\d{4})/", files[0]).group(1)
        base = f"https://maratona.sbc.org.br/hist/{year}/"
        common = os.path.commonprefix(files).rsplit("/", 1)[0] + "/"
        cands = [s for s in cat.sources(c) if s["url"].startswith(base) and set(s["roles"]) & {"web", "problemset", "teams"}
                 and (common.startswith(s["url"].rstrip("/") + "/") or s["url"] in (base, base + "index.html"))
                 and not re.search(r"\.(pdf|ps|zip)$", s["url"])]
        if not cands:
            # the year's page is not a source of the contest yet: it becomes one, and carries the note
            s0, _ = cat.add_source(c, base, "web", note="the year's page on the organisers' site (added 2026-12-09)")
            cands = [s0]
        s = max(cands, key=lambda x: (common.startswith(x["url"].rstrip("/") + "/"), len(x["url"])))
        ext = Counter(u.rsplit(".", 1)[1].lower() for u in files)
        kinds = ", ".join(f"{v} .{k}" for k, v in sorted(ext.items()))
        held = (f"the set's data is held in {repo[cid]}" if repo[cid] else "no problem repo holds the set's data yet")
        add = (f"the site also publishes {len(files)} {MARK} of this contest under {common} ({kinds}); they are not "
               f"sources one by one (ruling of 2026-12-09); {held}")
        s["note"] = ((s["note"] + "; ") if s.get("note") else "") + add
        touched.add(where[cid]); n += 1
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], TOOL)
    print(n, "contests got the note, in", len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
