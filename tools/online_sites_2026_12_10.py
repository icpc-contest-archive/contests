#!/usr/bin/env python3
"""Contests held online whose CMS sites are on record as physical sites (Fredrik, 2026-12-10: "if we have sources
confirming they were online we should update the catalogue").

A document we hold says each of these was held online; its sites (the CMS's groups, at the universities that
organised them) become `type: online`, keeping their place and name. Nothing is removed. One provenance line each.
  angola-2020  the problem set: "Virtual, December 30, 2020" on the cover and every page
  japan-2020   the regional page: run fully online (完全オンライン, kanzen onrain) on 16-17 March 2021
  seusa-2020   the front page: held on-line, each team member in their own space
  swerc-2020   the home page: an online contest organised by Institut Polytechnique de Paris, contestants at their
               own computers (eleven university sites in the CMS)
Idempotent.  Usage: python3 tools/online_sites_2026_12_10.py [--write]
"""
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402

TOOL = "online_sites_2026_12_10.py"
CONTESTS = ["angola-2020", "japan-2020", "seusa-2020", "swerc-2020"]
facts = {}
for f in sorted(glob.glob(str(ROOT / "data" / "describe" / "*" / "contest-facts.json"))):
    run = Path(f).parent.name
    d = json.loads(Path(f).read_text())
    for r in (d if isinstance(d, list) else next(iter(d.values()))):
        if r.get("fact") == "location":
            facts[r["contest"]] = (run, r)
series = load_series()
where = {c["id"]: (sid, c) for sid, doc in series.items() for c in doc["contests"]}
touched, n = set(), 0
for cid in CONTESTS:
    sid, c = where[cid]
    run, r = facts[cid]
    phys = [s for s in c.get("sites") or [] if not s.get("type") and s.get("location")]
    if not phys:
        continue
    for s in phys:
        s["type"] = "online"
    day = re.search(r"\d{4}-\d{2}-\d{2}", run).group(0)
    line = (f"held online ({r['value']}) read from {r.get('from') or 'a document we hold'} (description round {day}); "
            f"its {len(phys)} CMS site{'s' if len(phys) != 1 else ''} typed online 2026-12-10")
    c.setdefault("provenance", []).append(line)
    touched.add(sid)
    n += len(phys)
    print(cid, len(phys), "sites online")
if "--write" in sys.argv:
    for sid in sorted(touched):
        dump_series(sid, series[sid], TOOL)
print(n, "sites in", len(touched), "series files", "written" if "--write" in sys.argv else "(dry run)")
