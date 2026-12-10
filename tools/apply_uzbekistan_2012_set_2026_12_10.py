#!/usr/bin/env python3
"""uzbekistan-2012 used the NEERC Northern Subregional 2012 set (north-russia-2012), 2026-12-10.

The statement held for it in statement-only was byte for byte the Northern Subregional's problem set
(nerc.itmo.ru/archive/2012/northern/problems.pdf), and its list was the same twelve problems with the same
letters. The contest now uses north-russia-2012 with that letter map; uzbekistan-2012's problem ids and set id
become aliases so old pages redirect. A second run changes nothing.
"""
from __future__ import annotations
import re, sys
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from merge_problemsets import dump_set  # noqa: E402
old_f, new_f = ROOT / "problemsets" / "uzbekistan-2012.yaml", ROOT / "problemsets" / "north-russia-2012.yaml"
if not old_f.exists():
    sys.exit("already applied")
b, a = yaml.safe_load(old_f.read_text()), yaml.safe_load(new_f.read_text())
norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())  # noqa: E731
rows = {norm(p["name"]): p for p in a["problems"]}
idmap = {}
for p in b["problems"]:
    r = rows[norm(p["name"])]
    idmap[p["id"]] = r["id"]
    r["aliases"] = sorted(set(r.get("aliases") or []) | {p["id"], *(p.get("aliases") or [])})
    assert not p.get("judges") and not p.get("uuid"), p
letters = {k: idmap[v] for k, v in b["contests"][0]["letters"].items()}
assert letters == next(c for c in a["contests"] if c["contest"] == "north-russia-2012")["letters"]
a["contests"] = sorted(a["contests"] + [{"contest": "uzbekistan-2012", "letters": letters}], key=lambda c: c["contest"])
a["aliases"] = sorted(set(a.get("aliases") or []) | {"uzbekistan-2012"})
a.setdefault("provenance", []).append(
    "uzbekistan-2012 uses this set: the statement held for it was byte for byte the Northern Subregional's problem set and its "
    "list was the same twelve problems with the same letters; its set was merged in (2026-12-10, tools/apply_uzbekistan_2012_set_2026_12_10.py)")
new_f.write_text(dump_set(a))
old_f.unlink()
s = ROOT / "series" / "uzbekistan.yaml"
t = s.read_text()
assert t.count("    set: uzbekistan-2012\n") == 1
s.write_text(t.replace("    set: uzbekistan-2012\n", "    set: north-russia-2012\n"))
print("merged")
