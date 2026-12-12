#!/usr/bin/env python3
"""tap-2020 used the Brazilian first phase's set of 2020 (Fredrik 2026-12-12: "Yes. That said, at this point we will
*delete* the repo, not archive it", on the ruling that a shared set has one repo). The repo tap-2020 held the same
statements (Portuguese, Spanish, English) and editorial, byte-identical to brazil-first-phase-2020's; the two contests
ran on 14 November 2020. tap-2020 joins the set brazil-first-phase-2020 with its letters A-O; problemsets/tap-2020.yaml
(15 labels, no problems) goes; the repo's one other file went to brazil-first-phase-2020's records/.
Idempotent. Usage: python3 tools/merge_tap_2020_2026_12_12.py"""
import copy, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402
TOOL = "merge_tap_2020_2026_12_12.py"
sets = cat.load_sets()
d = sets["brazil-first-phase-2020"]
if not any(e["contest"] == "tap-2020" for e in d["contests"]):
    d["contests"].append({"contest": "tap-2020", "letters": copy.deepcopy(d["contests"][0]["letters"])})
    d.setdefault("provenance", []).append("tap-2020 uses this set: its repo held the same statements and editorial, byte-identical "
                                          "(2026-12-12); the repo tap-2020 is retired")
    (ROOT / "problemsets" / "brazil-first-phase-2020.yaml").write_text(dump_set(d))
old = ROOT / "problemsets" / "tap-2020.yaml"
if old.exists():
    old.unlink()
series = cat.load_series()
c = next(c for c in series["tap"]["contests"] if c["id"] == "tap-2020")
if c["problems"]["set"] != "brazil-first-phase-2020":
    c["problems"]["set"] = "brazil-first-phase-2020"
    c.setdefault("provenance", []).append("problem set: the Brazilian first phase's of 2020 (same statements, same day); "
                                          "its own set and repo tap-2020 retired 2026-12-12")
    cat.dump_series("tap", series["tap"], TOOL)
print("done")
