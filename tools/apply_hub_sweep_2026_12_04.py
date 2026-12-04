#!/usr/bin/env python3
"""Second pass of decision 24 (2026-12-04): pages that only link to results, and the documents they link.

Reads data/hub-pages-2026-12-04.json:
  added    a results or editorial document linked from a source page of the contest (or of a later
           edition of its series) that no contest cited: it becomes a source, marked "not read yet"
  reroled  a page filed as results or editorial that shows none itself: it gets the role it has
Idempotent. Usage: python3 tools/apply_hub_sweep_2026_12_04.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

URLS = {"far-east-russia-2025": "rank_table", "romania-2025": "/results.html", "cerc-2010": "/solutions.html",
        "japan-2019": "commentaries-and-data-from-judges", "caribbean-2023": "podios-de-los-concursos"}


def main() -> int:
    doc = json.loads((ROOT / "data" / "hub-pages-2026-12-04.json").read_text())
    series = cat.load_series()
    where = {c["id"]: sid for sid, d in series.items() for c in d["contests"]}
    byid = {c["id"]: c for d in series.values() for c in d["contests"]}
    touched, n_add, n_role = set(), 0, 0
    for r in doc["added"]:
        c = byid[r["contest"]]
        if cat.find_source(c, r["url"]):
            continue
        note = (f"linked from {r['from']}" if r.get("from") else "linked from a page of the series' site") + \
               (f" as '{r['label']}'" if r.get("label") else "") + "; not read yet (added 2026-12-04)"
        cat.add_source(c, r["url"], r["added"], scope=r.get("scope"), note=note)
        touched.add(where[c["id"]]); n_add += 1
    for r in doc["reroled"]:
        c = byid[r["contest"]]
        for s in cat.sources(c):
            if URLS[r["contest"]] in s["url"] and r["was"] in s["roles"] and "shell" not in s.get("note", ""):
                if "rank_table_content" in s["url"]:   # the frame's content: the scoreboard itself
                    continue
                s["roles"] = sorted({x for x in s["roles"] if x != r["was"]} | {r["now"]}, key=lambda x: cat.RANK[x])
                if r["now"] == "rankings" and not s.get("scope"):
                    s["scope"] = "top 3 of each edition"
                c.setdefault("provenance", []).append(
                    f"{s['url']} was {r['was']}, now {r['now']}: {r['why']} (hub sweep 2026-12-04, decision 24)")
                touched.add(where[c["id"]]); n_role += 1
    for sid in sorted(touched):
        for c in series[sid]["contests"]:
            cat.normalise_contest(c)
        cat.dump_series(sid, series[sid], "apply_hub_sweep_2026_12_04.py")
    print(n_add, "sources added,", n_role, "pages given the role they have,", len(touched), "series files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
