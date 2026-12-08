#!/usr/bin/env python3
"""Problem names for the two rounds of the 8th Ural Championship (2004), from Timus's pages for the rounds
(data/urals-2004-names-2026-12-09.yaml). Timus's page for round 2, cited on the event urals-2004, moves to
urals-round-2-2004; its page for round 1 becomes a source of urals-round-1-2004. A second run changes nothing.

    python3 tools/apply_urals_2004_names_2026_12_09.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from catalogue import dump_series, load_series  # noqa: E402
from merge_problemsets import dump_set  # noqa: E402

TOOL = "apply_urals_2004_names_2026_12_09.py"
TIMUS = "https://acm.timus.ru/problemset.aspx?space={}"


def pid(u: str) -> str:
    return "p-" + hashlib.sha1(u.lower().encode()).hexdigest()[:8]


def main() -> int:
    data = yaml.safe_load((ROOT / "data" / "urals-2004-names-2026-12-09.yaml").read_text())
    series = load_series()
    changed = False
    for n, space in ((1, 14), (2, 15)):
        cid = f"urals-round-{n}-2004"
        f = ROOT / "problemsets" / f"{cid}.yaml"
        doc = yaml.safe_load(f.read_text())
        if not doc.get("problems"):
            rows = data[cid]
            e = doc["contests"][0]
            e.pop("labels", None)
            e["letters"] = {r["label"]: pid(r["uuid"]) for r in rows}
            doc["problems"] = [{"id": pid(r["uuid"]), "uuid": r["uuid"], "name": r["name"], "short_name": r["short_name"]} for r in rows]
            doc["provenance"].append(f"letters and titles read from Timus's page for the round ({TIMUS.format(space)}, read 2026-12-09); new UUIDs")
            f.write_text(dump_set(doc))
        ev = next(c for c in series["urals"]["contests"] if c["id"] == "urals-2004")
        rc = next(c for c in series[f"urals-round-{n}"]["contests"] if c["id"] == cid)
        url = TIMUS.format(space)
        if not any(s["url"] == url for s in rc.get("sources") or []):
            src = next((s for s in ev["sources"] if s["url"] == url), None)
            if src:
                ev["sources"].remove(src)
            else:
                src = {"url": url, "roles": ["problemset"], "contains": ["names"], "judge": "timus",
                       "note": "Timus's page 'Ural Championship 2004 Round 1', read 2026-12-09"}
            rc.setdefault("sources", []).append(src)
            changed = True
    if changed:
        for s in ("urals", "urals-round-1", "urals-round-2"):
            dump_series(s, series[s], TOOL)
    print("changed" if changed else "nothing to do")
    return 0


if __name__ == "__main__":
    sys.exit(main())
