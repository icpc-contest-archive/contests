#!/usr/bin/env python3
"""Address states re-checked by hand (2026-12-08).

Five sources were marked `replaced` or `changed` although the address serves the document: fetched
on 2026-12-08, each page was the same as our copy (byte for byte for mausa-1999 and the two NERC
boards; for the two zibada World Finals boards the same standings data, in the page's script, as the
2023 Wayback copy). They are `live` again.

Usage: python3 tools/apply_recheck_states_2026_12_08.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalogue as cat  # noqa: E402

TOOL = "apply_recheck_states_2026_12_08.py"
DAY = "2026-12-08"
LIVE = {("mausa-1999", "https://www.eecis.udel.edu/~saunders/regional99/contest.html"),
        ("nerc-2020", "https://nerc.itmo.ru/archive/2020/standings.html"),
        ("nerc-2023", "https://nerc.itmo.ru/archive/2023/standings.html"),
        ("wf-2008", "https://zibada.guru/finals/2008/"),
        ("wf-2009", "https://zibada.guru/finals/2009/")}


def main() -> int:
    done = 0
    for sid, doc in cat.load_series().items():
        changed = False
        for c in doc["contests"]:
            for s in c.get("sources") or []:
                if (c["id"], s["url"]) in LIVE and (s.get("url_state") != "live" or s.get("url_checked") != DAY):
                    s["url_state"], s["url_checked"] = "live", DAY
                    changed, done = True, done + 1
        if changed:
            cat.dump_series(sid, doc, TOOL)
    print(f"{done} sources live again")
    return 0


if __name__ == "__main__":
    sys.exit(main())
