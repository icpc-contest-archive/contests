#!/usr/bin/env python3
"""Two Algotester scoreboards filed under the Ukrainian national contests are SEERC's: icpc2024.algotester.com
ViewScoreboard/8?group=32 is headed "SEERC 2024" with "Site: Lviv" (SEERC 2024's Lviv site), and icpc2025.algotester.com
ViewScoreboard/30022 is headed "SEERC 2025". They move to seerc-2024 and seerc-2025 (found by the census remainder,
2026-12-12). The held copies show the page without its table (the rows load by script). Idempotent.
Usage: python3 tools/move_seerc_boards_2026_12_12.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402
TOOL = "move_seerc_boards_2026_12_12.py"
MOVES = [("ukraine-2024", "seerc-2024", "https://icpc2024.algotester.com/uk/Contest/ViewScoreboard/8?group=32&showUnofficial=False", "Lviv site"),
         ("ukraine-2025", "seerc-2025", "https://icpc2025.algotester.com/uk/Contest/ViewScoreboard/30022", "the Algotester board")]
series = cat.load_series()
where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
byc = {c["id"]: c for d in series.values() for c in d["contests"]}
touched = set()
rp = ROOT / "data" / "removed-sources.json"
rs = json.loads(rp.read_text())
for frm, to, u, scope in MOVES:
    s = cat.find_source(byc[frm], u)
    if not s:
        continue
    byc[frm]["sources"].remove(s)
    byc[frm].setdefault("provenance", []).append(f"source moved: {u} is a SEERC scoreboard and went to {to} (2026-12-12)")
    s["roles"] = ["scoreboard"]; s["scope"] = scope
    s["note"] = ((s.get("note") or "") + "; " if s.get("note") else "") + \
        f"filed under {frm} until 2026-12-12; the held copies show the page without its table (the rows load by script)"
    byc[to]["sources"].append(s)
    cat.normalise_contest(byc[to])
    touched.update({frm, to})
    if u not in rs.setdefault(frm, []):
        rs[frm].append(u)
rp.write_text(json.dumps(rs, indent=1, ensure_ascii=False) + "\n")
for sid in sorted({where[x] for x in touched}):
    cat.dump_series(sid, series[sid], TOOL)
print(sorted(touched))
